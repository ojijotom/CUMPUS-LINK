
from django.contrib import admin

from .models import ServiceProfile


@admin.register(ServiceProfile)
class ServiceProfileAdmin(admin.ModelAdmin):

    list_display = (
        "listing",
        "provider",
        "experience_years",
        "availability",
        "created_at",
    )

    list_filter = (
        "availability",
        "created_at",
    )

    search_fields = (
        "listing__title",
        "provider__username",
        "skills",
    )

    readonly_fields = (
        "created_at",
        "updated_at",
    )
