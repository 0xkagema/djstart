import uuid
from django.conf import settings
from django.db import models
from django.contrib.auth import get_user_model
from config.mixins import TimestampedModel


class Organization(TimestampedModel):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    owner = models.ForeignKey(
        get_user_model(), on_delete=models.CASCADE, related_name="organizations"
    )
    name = models.CharField(max_length=255)
    slug = models.SlugField(unique=True)

    address = models.TextField(blank=True)
    phone_number = models.CharField(max_length=20, blank=True)
    email = models.EmailField(blank=True)
    website = models.URLField(blank=True)
    logo = models.ImageField(upload_to="organization_logos/", blank=True, null=True)
    is_active = models.BooleanField(default=True)

    extra_fields = models.JSONField(blank=True, null=True)

    def __str__(self):
        return self.name


class Membership(TimestampedModel):

    class Status(models.TextChoices):
        ACTIVE = "active"
        SUSPENDED = "suspended"

    user = models.ForeignKey(
        "accs.User", on_delete=models.CASCADE, related_name="memberships"
    )

    organization = models.ForeignKey(
        Organization, on_delete=models.CASCADE, related_name="memberships"
    )

    role = models.ForeignKey("organizations.Role", on_delete=models.PROTECT)

    status = models.CharField(
        max_length=20, choices=Status.choices, default=Status.ACTIVE
    )

    has_all_shops_access = models.BooleanField(default=False)

    joined_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["user", "organization"], name="unique_organization_membership"
            )
        ]

    def __str__(self):
        return f"{self.user.email} - {self.organization.name} ({self.role.name})"


class Permission(models.Model):
    codename = models.CharField(max_length=100, unique=True)

    name = models.CharField(max_length=150)
    description = models.TextField(blank=True)



    def __str__(self):
        return self.name


class Role(models.Model):
    organization = models.ForeignKey(
        Organization, on_delete=models.CASCADE, related_name="roles"
    )

    name = models.CharField(max_length=100)
    description = models.TextField(blank=True)

    permissions = models.ManyToManyField(Permission, blank=True, related_name="roles")

    is_system = models.BooleanField(default=False)
    is_owner = models.BooleanField(default=False)


    def __str__(self):
        return f"{self.name} ({self.organization.name})"


class MembershipShop(TimestampedModel):
    membership = models.ForeignKey(Membership, on_delete=models.CASCADE)

    shop = models.ForeignKey("shops.Shop", on_delete=models.CASCADE)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["membership", "shop"], name="unique_membership_shop"
            )
        ]


class Invitation(TimestampedModel):

    class Status(models.TextChoices):
        PENDING = "pending"
        ACCEPTED = "accepted"
        EXPIRED = "expired"
        REVOKED = "revoked"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)

    organization = models.ForeignKey(
        Organization, on_delete=models.CASCADE, related_name="invitations"
    )

    email = models.EmailField()

    role = models.ForeignKey(Role, on_delete=models.PROTECT)

    invited_by = models.ForeignKey("Membership", on_delete=models.PROTECT)

    token_hash = models.CharField(max_length=64, unique=True)

    status = models.CharField(
        max_length=20, choices=Status.choices, default=Status.PENDING
    )

    expires_at = models.DateTimeField()

    accepted_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL
    )

    accepted_at = models.DateTimeField(null=True, blank=True)
