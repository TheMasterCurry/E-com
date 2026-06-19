from django.db import models


class Payment(models.Model):
    user_id = models.IntegerField()
    order_no = models.IntegerField()
    mode_of_payment = models.CharField(max_length=20)
    payment_status = models.CharField(max_length=20, default="Pending")
    amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
