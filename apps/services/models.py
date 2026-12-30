
from django.conf import settings
from django.core.validators import MinValueValidator
from django.db import models

from apps.marketplace.models import Listing


class ServiceProfile(models.Model):

    class Availability(models.TextChoices):
        AVAILABLE = "AVAILABLE", "Available"
        BUSY = "BUSY", "Currently Busy"
        UNAVAILABLE = "UNAVAILABLE", "Unavailable"

    listing = models.OneToOneField(
        Listing,
        on_delete=models.CASCADE,
        related_name="service_profile",
        limit_choices_to={"listing_type": "SERVICE"}
    )

    provider = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="service_profiles"
    )

    skills = models.TextField(
        help_text="List the skills relevant to this service."
    )

    experience_years = models.PositiveSmallIntegerField(
        default=0,
        validators=[MinValueValidator(0)]
    )

    availability = models.CharField(
        max_length=15,
        choices=Availability.choices,
        default=Availability.AVAILABLE
    )

    additional_information = models.TextField(blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Service Profile"
        verbose_name_plural = "Service Profiles"

    def __str__(self):
        return f"{self.listing.title} - {self.provider.username}"
