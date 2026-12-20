
from django.contrib import admin, messages
from django.contrib.auth.admin import UserAdmin
from django.db import transaction
from django.utils import timezone

from .models import User, VendorApplication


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


@admin.register(VendorApplication)
class VendorApplicationAdmin(admin.ModelAdmin):

    list_display = (
        "user",
        "application_type",
        "status",
        "submitted_at",
        "reviewed_at",
    )

    list_filter = (
        "application_type",
        "status",
        "submitted_at",
    )

    search_fields = (
        "user__username",
        "user__email",
        "organization_name",
    )

    readonly_fields = (
        "status",
        "submitted_at",
        "reviewed_at",
        "reviewed_by",
    )

    actions = (
        "approve_applications",
        "reject_applications",
    )

    @admin.action(description="Approve selected vendor applications")
    def approve_applications(self, request, queryset):

        approved_count = 0

        with transaction.atomic():

            pending_applications = queryset.filter(
                status=VendorApplication.Status.PENDING
            ).select_related("user")

            for application in pending_applications:

                if (
                    application.application_type
                    == VendorApplication.ApplicationType.STUDENT
                ):
                    application.user.role = User.Role.STUDENT_VENDOR

                elif (
                    application.application_type
                    == VendorApplication.ApplicationType.BUSINESS
                ):
                    application.user.role = User.Role.BUSINESS_VENDOR

                application.user.save(update_fields=["role"])

                application.status = VendorApplication.Status.APPROVED
                application.reviewed_at = timezone.now()
                application.reviewed_by = request.user

                application.save(
                    update_fields=[
                        "status",
                        "reviewed_at",
                        "reviewed_by",
                    ]
                )

                approved_count += 1

        self.message_user(
            request,
            f"{approved_count} vendor application(s) approved successfully.",
            messages.SUCCESS,
        )

    @admin.action(description="Reject selected vendor applications")
    def reject_applications(self, request, queryset):

        rejected_count = 0

        with transaction.atomic():

            pending_applications = queryset.filter(
                status=VendorApplication.Status.PENDING
            )

            for application in pending_applications:

                application.status = VendorApplication.Status.REJECTED
                application.reviewed_at = timezone.now()
                application.reviewed_by = request.user

                application.save(
                    update_fields=[
                        "status",
                        "reviewed_at",
                        "reviewed_by",
                    ]
                )

                rejected_count += 1

        self.message_user(
            request,
            f"{rejected_count} vendor application(s) rejected.",
            messages.WARNING,
        )
