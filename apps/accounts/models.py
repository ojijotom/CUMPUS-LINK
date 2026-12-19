from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):

    class Role(models.TextChoices):
        CUSTOMER = "CUSTOMER", "Customer"
        STUDENT_VENDOR = "STUDENT_VENDOR", "Student Vendor"
        BUSINESS_VENDOR = "BUSINESS_VENDOR", "Business Vendor"

    role = models.CharField(
        max_length=20,
        choices=Role.choices,
        default=Role.CUSTOMER
    )

    phone_number = models.CharField(
        max_length=20,
        blank=True
    )

    def __str__(self):
        return self.username

    
class VendorApplication(models.Model):

    class ApplicationType(models.TextChoices):
        STUDENT = "STUDENT", "Student Vendor"
        BUSINESS = "BUSINESS", "Business Vendor"

    class Status(models.TextChoices):
        PENDING = "PENDING", "Pending"
        APPROVED = "APPROVED", "Approved"
        REJECTED = "REJECTED", "Rejected"

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="vendor_applications"
    )

    application_type = models.CharField(
        max_length=20,
        choices=ApplicationType.choices
    )

    organization_name = models.CharField(
        max_length=150,
        blank=True
    )

    description = models.TextField()

    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.PENDING
    )

    submitted_at = models.DateTimeField(auto_now_add=True)

    reviewed_at = models.DateTimeField(
        null=True,
        blank=True
    )

    reviewed_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="reviewed_vendor_applications"
    )

    def __str__(self):
        return f"{self.user.username} - {self.application_type}"
