
from django.contrib import admin
from django.contrib.auth.models import User

from .models import (
    UserProfile,
    PredictionCrop,
    PredictionPrice
)


# Farmer Profile
@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):

    list_display = (
        'user',
        'phone'
    )

    search_fields = (
        'user__username',
        'user__email',
        'phone'
    )


# Crop Prediction History
@admin.register(PredictionCrop)
class PredictionCropAdmin(admin.ModelAdmin):

    list_display = (
        'user',
        'N',
        'P',
        'K',
        'Predicted_crop',
        'created_by'
    )

    search_fields = (
        'user__username',
        'Predicted_crop'
    )

    list_filter = (
        'Predicted_crop',
        'created_by'
    )


# Crop Price Prediction History
@admin.register(PredictionPrice)
class PredictionPriceAdmin(admin.ModelAdmin):

    list_display = (
        'user',
        'crop',
        'predicted_price',
        'created_at'
    )

    search_fields = (
        'user__username',
        'crop'
    )

    list_filter = (
        'crop',
        'created_at'
    )
