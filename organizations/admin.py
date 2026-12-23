from django.contrib import admin
from .models import Invitation, Membership, MembershipShop, Organization, Permission, Role


@admin.register(Role)
class RoleAdmin(admin.ModelAdmin):
    list_display = ("name", "organization", "is_system", "is_owner")
    list_filter = ("organization", "is_system", "is_owner")
    search_fields = ("name", "organization__name")
    ordering = ("organization", "name")


@admin.register(Permission)
class PermissionAdmin(admin.ModelAdmin):
    list_display = ("codename", "name", "description")
    search_fields = ("codename", "name")
    ordering = ("codename",)


@admin.register(Organization)
class OrganizationAdmin(admin.ModelAdmin):
    list_display = ("name", "slug", "owner", "is_active", "created_at", "updated_at")
    list_filter = ("is_active",)
    search_fields = ("name", "slug", "owner__email")
    ordering = ("name",)


@admin.register(Membership)
class MembershipAdmin(admin.ModelAdmin):
    list_display = (
        "user",
        "organization",
        "role",
        "status",
        "has_all_shops_access",
        "joined_at",
    )
    list_filter = ("status", "role")
    search_fields = ("user__email", "organization__name", "role__name")
    ordering = ("organization", "user__email")


@admin.register(MembershipShop)
class MembershipShopAdmin(admin.ModelAdmin):
    list_display = ("membership", "shop")
    search_fields = (
        "membership__user__email",
        "membership__organization__name",
        "shop__name",
    )
    ordering = ("membership", "shop")


@admin.register(Invitation)
class InvitationAdmin(admin.ModelAdmin):
    list_display = ("email", "organization", "role", "status", "expires_at")
    list_filter = ("status", "organization")
    search_fields = ("email", "organization__name")
    ordering = ("-created_at",)
