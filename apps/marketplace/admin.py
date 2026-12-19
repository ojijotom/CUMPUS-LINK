
from django.contrib import admin
from .models import Category, Listing


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):

    list_display = ("name", "is_active", "created_at")
    list_filter = ("is_active",)
    search_fields = ("name",)
    prepopulated_fields = {"slug": ("name",)}


@admin.register(Listing)
class ListingAdmin(admin.ModelAdmin):

    list_display = (
        "title",
        "listing_type",
        "vendor",
        "category",
        "price",
        "status",
        "created_at",
    )

    list_filter = (
        "listing_type",
        "status",
        "category",
    )

    search_fields = (
        "title",
        "description",
        "vendor__username",
    )

    readonly_fields = ("created_at", "updated_at")
