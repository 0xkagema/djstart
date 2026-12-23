from django.contrib import admin
from .models import Shop

@admin.register(Shop)
class ShopAdmin(admin.ModelAdmin):
    list_display = ("name", "org", "is_active", "created_at", "updated_at")
    list_filter = ("is_active", "org")
    search_fields = ("name", "org__name", "address", "phone_number", "email")
    ordering = ("name",)