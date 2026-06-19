from django.db import models
from django.contrib.auth.models import User


class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    phone_number = models.IntegerField()

    def __str__(self):
        return self.user.username


class Address(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    address_line1 = models.CharField(max_length=30)
    address_line2 = models.CharField(max_length=30, null=True, blank=True)
    pin_code = models.IntegerField()
    city = models.CharField(max_length=20)
    state = models.CharField(max_length=15)

    def __str__(self):
        return f"address of - {self.user.username}"
