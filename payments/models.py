from django.db import models
from config.mixins import TimestampedModel


class PaymentGateway(TimestampedModel):
    class Provider(models.TextChoices):
        MPESA = "mpesa"
        PAYPAL = "paypal"
        STRIPE = "stripe"
        BANK = "bank"

    organization = models.ForeignKey(
        "organizations.Organization", on_delete=models.CASCADE
    )

    shop = models.ForeignKey(
        "shops.Shop", null=True, blank=True, on_delete=models.CASCADE
    )

    provider = models.CharField(max_length=30, choices=Provider.choices)

    display_name = models.CharField(max_length=100)

    vault_secret_path = models.CharField(max_length=255)

    is_active = models.BooleanField(default=True)
