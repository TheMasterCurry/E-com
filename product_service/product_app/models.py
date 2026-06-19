from django.db import models


class Product(models.Model):
    name = models.CharField(max_length=50)
    description = models.TextField()
    cost = models.DecimalField(max_digits=10, decimal_places=2)
    category = models.CharField(max_length=20)
    quantity = models.IntegerField()
    image = models.CharField(max_length=1000)
