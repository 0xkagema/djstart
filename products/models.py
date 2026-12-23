from django.db import models
from config.mixins import TimestampedModel


class Category(TimestampedModel):
    organization = models.ForeignKey(
        "organizations.Organization", on_delete=models.CASCADE
    )
    name = models.CharField(max_length=150)
    parent = models.ForeignKey("self", null=True, blank=True, on_delete=models.SET_NULL)


    def __str__(self):
        return self.name


class Product(TimestampedModel):
    organization = models.ForeignKey(
        "organizations.Organization", on_delete=models.CASCADE
    )
    category = models.ForeignKey(
        Category, null=True, blank=True, on_delete=models.SET_NULL
    )
    name = models.CharField(max_length=255)
    sku = models.CharField(max_length=100)
    barcode = models.CharField(max_length=100, blank=True)
    description = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)


    def __str__(self):
        return self.name
