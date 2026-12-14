from django.db import models
from config.mixins import TimestampedModel
import uuid
from organizations.models import Organization


class Shop(TimestampedModel):

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    org = models.ForeignKey(
        Organization, on_delete=models.CASCADE, related_name="shops"
    )
    name = models.CharField(max_length=255)  # branch name
    address = models.CharField(max_length=255, blank=True, null=True)
    phone_number = models.CharField(max_length=20, blank=True, null=True)
    email = models.EmailField(blank=True, null=True)
    website = models.URLField(blank=True, null=True)
    is_active = models.BooleanField(default=True)
    logo = models.ImageField(upload_to="shop_logos/", blank=True, null=True)

    extra_fields = models.JSONField(blank=True, null=True)

    class Meta:
        verbose_name = "Shop"
        verbose_name_plural = "Shops"

    def __str__(self):
        return f"{self.name} ({self.org.name})"
