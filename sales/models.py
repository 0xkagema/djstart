from django.db import models
from config.mixins import TimestampedModel

class Sale(TimestampedModel):
    shop = models.ForeignKey(
        "shops.Shop",
        on_delete=models.PROTECT
    )

    receipt_number = models.CharField(max_length=100)

    subtotal = models.DecimalField(
        max_digits=12, decimal_places=2
    )

    tax_amount = models.DecimalField(
        max_digits=12, decimal_places=2
    )

    total = models.DecimalField(
        max_digits=12, decimal_places=2
    )

    


class SaleItem(models.Model):
    sale = models.ForeignKey(
        Sale,
        related_name="items",
        on_delete=models.PROTECT
    )

    product = models.ForeignKey(
        "products.Product",
        null=True,
        on_delete=models.SET_NULL
    )

    product_name = models.CharField(max_length=255)
    sku = models.CharField(max_length=100, blank=True)

    quantity = models.DecimalField(
        max_digits=12, decimal_places=3
    )

    unit_price = models.DecimalField(
        max_digits=12, decimal_places=2
    )

    tax_amount = models.DecimalField(
        max_digits=12, decimal_places=2
    )

    line_total = models.DecimalField(
        max_digits=12, decimal_places=2
    )
