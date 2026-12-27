
from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.forms import SetPasswordForm
from django.contrib.auth.models import User
from .models import UserProfile


# Registration Form

from django import forms
from django.contrib.auth.models import User

class RegisterForm(forms.Form):

    username = forms.CharField(max_length=150)
    first_name = forms.CharField(max_length=50)
    last_name = forms.CharField(max_length=50)
    email = forms.EmailField()
    phone = forms.CharField(max_length=10)

    password1 = forms.CharField(
        widget=forms.PasswordInput()
    )

    password2 = forms.CharField(
        widget=forms.PasswordInput()
    )

    def clean_username(self):
        username = self.cleaned_data['username']

        if User.objects.filter(username=username).exists():
            raise forms.ValidationError(
                "Username already exists."
            )

        return username

    def clean(self):

        cleaned_data = super().clean()

        password1 = cleaned_data.get('password1')
        password2 = cleaned_data.get('password2')

        if password1 and password2 and password1 != password2:
            raise forms.ValidationError(
                "Passwords do not match."
            )

        return cleaned_data


    class Meta:
        model = User
        fields = [
            'username',
            'first_name',
            'last_name',
            'email',
            'phone',
            'password1',
            'password2'
        ]


# Crop Recommendation
class CropRecommendationForm(forms.Form):

    N = forms.FloatField(label="Nitrogen (N)")
    P = forms.FloatField(label="Phosphorus (P)")
    K = forms.FloatField(label="Potassium (K)")

    Temperature = forms.FloatField()
    Humidity = forms.FloatField()
    PH = forms.FloatField(label="Soil pH")
    Rainfall = forms.FloatField()


# Crop Price Prediction
class CropPriceForm(forms.Form):

    crop = forms.CharField(max_length=24)

    Year_1 = forms.FloatField()
    Year_2 = forms.FloatField()
    Year_3 = forms.FloatField()
    Year_4 = forms.FloatField()
    Year_5 = forms.FloatField()
    Year_6 = forms.FloatField()


class ProfileForm(forms.ModelForm):
    phone = forms.CharField(max_length=10, label="Phone number")

    class Meta:
        model = User
        fields = ["first_name", "last_name", "email"]

    def __init__(self, *args, profile=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.profile = profile
        self.fields["phone"].initial = profile.phone if profile else ""

    def save(self, commit=True):
        user = super().save(commit=commit)
        if commit and self.profile:
            self.profile.phone = self.cleaned_data["phone"]
            self.profile.save(update_fields=["phone"])
        return user


class ForgotPasswordEmailForm(forms.Form):
    email = forms.EmailField(label="Registered email address")


class PasswordOTPForm(forms.Form):
    code = forms.CharField(
        label="6-digit verification code",
        min_length=6,
        max_length=6,
        widget=forms.TextInput(attrs={"inputmode": "numeric", "autocomplete": "one-time-code"}),
    )

    def clean_code(self):
        code = self.cleaned_data["code"]
        if not code.isdigit():
            raise forms.ValidationError("Enter the 6-digit code from your email.")
        return code


