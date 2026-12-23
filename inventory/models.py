from django.db import models
from config.mixins import TimestampedModel


class ShopProduct(TimestampedModel):
    shop = models.ForeignKey("shops.Shop", on_delete=models.CASCADE)
    product = models.ForeignKey("products.Product", on_delete=models.CASCADE)

    selling_price = models.DecimalField(max_digits=12, decimal_places=2)

    cost_price = models.DecimalField(
        max_digits=12, decimal_places=2, null=True, blank=True
    )

    is_available = models.BooleanField(default=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["shop", "product"], name="unique_shop_product"
            )
        ]
    def __str__(self):
        return f"{self.product.name} - {self.shop.name}"


class StockMovement(TimestampedModel):
    class MovementType(models.TextChoices):
        PURCHASE = "purchase"
        SALE = "sale"
        ADJUSTMENT = "adjustment"
        TRANSFER_IN = "transfer_in"
        TRANSFER_OUT = "transfer_out"
        RETURN = "return"
        DAMAGE = "damage"

    shop_product = models.ForeignKey(ShopProduct, on_delete=models.PROTECT)

    movement_type = models.CharField(max_length=30, choices=MovementType.choices)

    quantity = models.DecimalField(max_digits=12, decimal_places=3)

    reference = models.CharField(max_length=100, blank=True)

    created_by = models.ForeignKey("accs.User", on_delete=models.PROTECT)


    def __str__(self):
        return f"{self.movement_type} - {self.quantity} - {self.shop_product.product.name}"
