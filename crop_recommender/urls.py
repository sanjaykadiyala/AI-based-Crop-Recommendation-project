
from django.urls import path
from . import views

urlpatterns = [

    # Authentication
    path('', views.user_login, name='home'),
    path('login/', views.user_login, name='login'),
    path('register/', views.register, name='register'),
    path('forgot-password/', views.forgot_password, name='forgot_password'),
    path('logout/', views.user_logout, name='logout'),

    # Farmer Dashboard
    path('dashboard/', views.dashboard, name='dashboard'),
    path('profile/', views.profile, name='profile'),

    # AI Predictions
    path(
        'crop-prediction/',
        views.crop_prediction,
        name='crop_prediction'
    ),

    path(
        'price-prediction/',
        views.price_prediction,
        name='price_prediction'
    ),

]
