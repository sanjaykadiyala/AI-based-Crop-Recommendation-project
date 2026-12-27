#from django.shortcuts import render

# Create your views here.

import joblib
import logging
import pandas as pd
import secrets
import time
from smtplib import SMTPException

from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.conf import settings
from pathlib import Path

from .forms import CropRecommendationForm, CropPriceForm
from .models import PredictionCrop, PredictionPrice

from django.contrib.auth import login, logout
from django.contrib.auth.forms import AuthenticationForm, PasswordChangeForm, SetPasswordForm
from django.contrib.auth import update_session_auth_hash
from django.contrib import messages
from django.core.mail import send_mail
from django.contrib.auth.hashers import make_password, check_password
from django.contrib.auth.models import User
from django.shortcuts import redirect
from .forms import RegisterForm, ProfileForm, ForgotPasswordEmailForm, PasswordOTPForm
from .models import UserProfile


MODEL_DIR = Path(settings.BASE_DIR) / "ml_models"
logger = logging.getLogger("django")
_crop_model = None
_price_model = None


def _load_model(filename):
    model_path = MODEL_DIR / filename
    if not model_path.is_file():
        raise FileNotFoundError(
            f"Required prediction model not found: {model_path}. "
            "Place the trained model file in the ml_models directory."
        )
    return joblib.load(model_path)


# 1. Crop Recommendation
@login_required
def crop_prediction(request):
    global _crop_model

    prediction = None

    if request.method == "POST":

        form = CropRecommendationForm(request.POST)

        if form.is_valid():

            values = form.cleaned_data

            input_data = pd.DataFrame([{
                'N': values['N'],
                'P': values['P'],
                'K': values['K'],
                'temperature': values['Temperature'],
                'humidity': values['Humidity'],
                'ph': values['PH'],
                'rainfall': values['Rainfall']
            }])

            if _crop_model is None:
                _crop_model = _load_model("crop_recommendation_model.pkl")
            prediction = _crop_model.predict(input_data)[0]

            # Save prediction in database
            PredictionCrop.objects.create(
                user=request.user,
                N=values['N'],
                P=values['P'],
                K=values['K'],
                Temperature=values['Temperature'],
                Humidity=values['Humidity'],
                PH=values['PH'],
                Rainfall=values['Rainfall'],
                Predicted_crop=prediction
            )

    else:
        form = CropRecommendationForm()

    return render(request, 'crop_recommender/crop_prediction.html', {
        'form': form,
        'prediction': prediction
    })


# 2. Crop Price Prediction
@login_required
def price_prediction(request):
    global _price_model

    prediction = None

    if request.method == "POST":

        form = CropPriceForm(request.POST)

        if form.is_valid():

            values = form.cleaned_data

            input_data = pd.DataFrame([{
                'crop': values['crop'].lower().strip(),
                'year_1': values['Year_1'],
                'year_2': values['Year_2'],
                'year_3': values['Year_3'],
                'year_4': values['Year_4'],
                'year_5': values['Year_5'],
                'year_6': values['Year_6']
            }])

            if _price_model is None:
                _price_model = _load_model("crop_price_prediction_model.pkl")
            prediction = float(_price_model.predict(input_data)[0])

            # Save prediction in database
            PredictionPrice.objects.create(
                user=request.user,
                crop=values['crop'],
                Year_1=values['Year_1'],
                Year_2=values['Year_2'],
                Year_3=values['Year_3'],
                Year_4=values['Year_4'],
                Year_5=values['Year_5'],
                Year_6=values['Year_6'],
                predicted_price=round(prediction)
            )

    else:
        form = CropPriceForm()

    return render(request, 'crop_recommender/price_prediction.html', {
        'form': form,
        'prediction': prediction
    })

# User Registration

def register(request):

    if request.method == 'POST':

        form = RegisterForm(request.POST)

        if form.is_valid():

            user = User.objects.create_user(
                username=form.cleaned_data['username'],
                first_name=form.cleaned_data['first_name'],
                last_name=form.cleaned_data['last_name'],
                email=form.cleaned_data['email'],
                password=form.cleaned_data['password1']
            )

            UserProfile.objects.create(
                user=user,
                phone=form.cleaned_data['phone']
            )

            login(request, user)

            return redirect('dashboard')

    else:
        form = RegisterForm()

    return render(request, 'crop_recommender/register.html', {
        'form': form
    })


# User Login
def user_login(request):

    if request.user.is_authenticated:
        return redirect('dashboard')

    if request.method == 'POST':

        form = AuthenticationForm(
            request,
            data=request.POST
        )

        if form.is_valid():

            user = form.get_user()

            login(request, user)

            return redirect('dashboard')

    else:
        form = AuthenticationForm()

    return render(request, 'crop_recommender/login.html', {
        'form': form
    })


# User Logout
@login_required
def user_logout(request):

    if request.method == 'POST':

        logout(request)

        return redirect('login')

    return redirect('dashboard')


# Farmer Dashboard
@login_required
def dashboard(request):

    crop_history = PredictionCrop.objects.filter(
        user=request.user
    )

    price_history = PredictionPrice.objects.filter(
        user=request.user
    )

    return render(request, 'crop_recommender/dashboard.html', {
        'crop_history': crop_history,
        'price_history': price_history
    })


@login_required
def profile(request):
    profile_data, _ = UserProfile.objects.get_or_create(
        user=request.user, defaults={"phone": ""}
    )
    is_password_form = request.method == "POST" and request.POST.get("form_type") == "password"

    if request.method == "POST" and is_password_form:
        details_form = ProfileForm(instance=request.user, profile=profile_data)
        password_form = PasswordChangeForm(request.user, request.POST)
        if password_form.is_valid():
            user = password_form.save()
            update_session_auth_hash(request, user)
            messages.success(request, "Your password has been updated.")
            return redirect("profile")
    elif request.method == "POST":
        details_form = ProfileForm(request.POST, instance=request.user, profile=profile_data)
        password_form = PasswordChangeForm(request.user)
        if details_form.is_valid():
            details_form.save()
            messages.success(request, "Your profile details have been saved.")
            return redirect("profile")
    else:
        details_form = ProfileForm(instance=request.user, profile=profile_data)
        password_form = PasswordChangeForm(request.user)

    return render(request, "crop_recommender/profile.html", {
        "details_form": details_form,
        "password_form": password_form,
    })


def _send_password_reset_code(request, user):
    code = f"{secrets.randbelow(1_000_000):06d}"
    try:
        send_mail(
            "Your Fieldwise password reset code",
            f"Your verification code is {code}. It expires in 10 minutes. If you did not request this, you can ignore this email.",
            settings.DEFAULT_FROM_EMAIL,
            [user.email],
            fail_silently=False,
        )
    except (OSError, SMTPException, ValueError) as exc:
        logger.exception("Password reset email delivery failed.")
        detail = f" ({exc})" if settings.DEBUG else ""
        messages.error(request, "We couldn't send the verification code. Check the email settings and try again." + detail)
        return False

    request.session["password_reset_challenge"] = {
        "user_id": user.pk,
        "email": user.email,
        "code_hash": make_password(code),
        "sent_at": int(time.time()),
        "attempts": 0,
    }
    messages.success(request, "A verification code was sent to your registered email address.")
    return True


def forgot_password(request):
    if request.method == "GET" and request.GET.get("start") == "1":
        request.session.pop("password_reset_challenge", None)

    challenge = request.session.get("password_reset_challenge", {})
    if challenge.get("sent_at") and int(time.time()) - challenge["sent_at"] > 600:
        request.session.pop("password_reset_challenge", None)
        challenge = {}
        messages.error(request, "That verification code expired. Start again to get a new code.")

    step = "password" if challenge.get("verified") else "otp" if challenge.get("sent_at") else "email"
    email_form = ForgotPasswordEmailForm()
    otp_form = PasswordOTPForm()
    password_form = None

    # The username on the sign-in page skips the email form when the account
    # exists and has a registered email address.
    if request.method == "GET" and request.GET.get("username"):
        username = request.GET["username"].strip()
        user = User.objects.filter(username__iexact=username).exclude(email="").first()
        if user:
            step = "otp" if _send_password_reset_code(request, user) else "delivery_error"
        else:
            step = "email"
            messages.info(request, "We couldn't find an account with that username. Enter the email registered to your account.")

    if request.method == "POST":
        action = request.POST.get("action", "")
        challenge = request.session.get("password_reset_challenge", {})

        if action == "send_code":
            email_form = ForgotPasswordEmailForm(request.POST)
            if email_form.is_valid():
                email = email_form.cleaned_data["email"].strip()
                user = User.objects.filter(email__iexact=email).first()
                if user:
                    step = "otp" if _send_password_reset_code(request, user) else "email_error"
                else:
                    email_form.add_error("email", "We couldn't find an account with that email address.")
                    step = "email"

        elif action == "resend_code" and challenge.get("user_id"):
            user = User.objects.filter(pk=challenge["user_id"]).exclude(email="").first()
            if user:
                step = "otp" if _send_password_reset_code(request, user) else "delivery_error"
            else:
                request.session.pop("password_reset_challenge", None)
                step = "email"
                messages.error(request, "We couldn't find an email for that account. Enter your registered email to continue.")

        elif action == "verify_code" and challenge.get("sent_at"):
            otp_form = PasswordOTPForm(request.POST)
            if int(time.time()) - challenge["sent_at"] > 600:
                request.session.pop("password_reset_challenge", None)
                step = "email"
                messages.error(request, "That verification code expired. Request a new one.")
            elif challenge.get("attempts", 0) >= 5:
                request.session.pop("password_reset_challenge", None)
                step = "email"
                messages.error(request, "Too many incorrect attempts. Request a new code.")
            elif otp_form.is_valid():
                if check_password(otp_form.cleaned_data["code"], challenge["code_hash"]):
                    challenge["verified"] = True
                    request.session["password_reset_challenge"] = challenge
                    step = "password"
                else:
                    challenge["attempts"] = challenge.get("attempts", 0) + 1
                    request.session["password_reset_challenge"] = challenge
                    otp_form.add_error("code", "That code is incorrect. Please try again.")
                    step = "otp"
            else:
                step = "otp"

        elif action == "set_password" and challenge.get("verified"):
            if int(time.time()) - challenge.get("sent_at", 0) > 600:
                request.session.pop("password_reset_challenge", None)
                step = "email"
                messages.error(request, "That verification code expired. Request a new one.")
            else:
                user = User.objects.filter(pk=challenge.get("user_id")).first()
                if user:
                    password_form = SetPasswordForm(user, request.POST)
                    if password_form.is_valid():
                        password_form.save()
                        request.session.pop("password_reset_challenge", None)
                        messages.success(request, "Your password has been reset. Sign in with your new password.")
                        return redirect("login")
                    step = "password"
                else:
                    request.session.pop("password_reset_challenge", None)
                    step = "email"

    if step == "password" and password_form is None:
        challenge = request.session.get("password_reset_challenge", {})
        user = User.objects.filter(pk=challenge.get("user_id")).first()
        if user:
            password_form = SetPasswordForm(user)
        else:
            request.session.pop("password_reset_challenge", None)
            step = "email"

    return render(request, "crop_recommender/forgot_password.html", {
        "step": step,
        "email_form": email_form,
        "otp_form": otp_form,
        "password_form": password_form,
        "reset_email": request.session.get("password_reset_challenge", {}).get("email", ""),
    })
