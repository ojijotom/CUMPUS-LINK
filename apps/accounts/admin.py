from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User


@admin.register(User)
class CampusLinkUserAdmin(UserAdmin):

    fieldsets = UserAdmin.fieldsets + (
        ("CampusLink Information", {
            "fields": ("role", "phone_number"),
        }),
    )

    add_fieldsets = UserAdmin.add_fieldsets + (
        ("CampusLink Information", {
            "fields": ("role", "phone_number"),
        }),
    )

    list_display = (
        "username",
        "email",
        "role",
        "phone_number",
        "is_staff",
        "is_active",
    )

    list_filter = UserAdmin.list_filter + ("role",)


from .models import VendorApplication


@admin.register(VendorApplication)
class VendorApplicationAdmin(admin.ModelAdmin):

    list_display = (
        "user",
        "application_type",
        "status",
        "submitted_at",
    )

    list_filter = (
        "application_type",
        "status",
    )

    search_fields = (
        "user__username",
        "user__email",
        "organization_name",
    )

    readonly_fields = (
        "submitted_at",
        "reviewed_at",
        "reviewed_by",
    )
