from django.db import models
from django.contrib.auth.models import User


# User Profile
class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    phone = models.CharField(max_length=10)

    def __str__(self):
        return self.user.get_full_name() or self.user.username


# Crop Prediction
class PredictionCrop(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)

    N = models.FloatField()
    P = models.FloatField()
    K = models.FloatField()

    Temperature = models.FloatField()
    Humidity = models.FloatField()
    PH = models.FloatField()
    Rainfall = models.FloatField()

    Predicted_crop = models.CharField(max_length=24)

    created_by = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_by']

    def __str__(self):
        return f"{self.user.username} -> {self.Predicted_crop}"


# Price Prediction
class PredictionPrice(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    crop = models.CharField(max_length=24)

    Year_1 = models.IntegerField()
    Year_2 = models.IntegerField()
    Year_3 = models.IntegerField()
    Year_4 = models.IntegerField()
    Year_5 = models.IntegerField()
    Year_6 = models.IntegerField()

    predicted_price = models.IntegerField()

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.user.username} -> {self.predicted_price}"
