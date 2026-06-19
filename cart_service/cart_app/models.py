from django.db import models


class Cart(models.Model):
    user_id = models.IntegerField(null=False, blank=False)
    product_id = models.IntegerField(default=0)
    quantity = models.IntegerField(default=0)
