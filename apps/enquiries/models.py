
from django.conf import settings
from django.db import models


class Enquiry(models.Model):

    class Status(models.TextChoices):
        NEW = "NEW", "New"
        RESPONDED = "RESPONDED", "Responded"
        CLOSED = "CLOSED", "Closed"

    listing = models.ForeignKey(
        "marketplace.Listing",
        on_delete=models.CASCADE,
        related_name="enquiries"
    )

    sender = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="sent_enquiries"
    )

    message = models.TextField()

    seller_reply = models.TextField(
        blank=True
    )

    status = models.CharField(
        max_length=12,
        choices=Status.choices,
        default=Status.NEW
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    updated_at = models.DateTimeField(
        auto_now=True
    )

    replied_at = models.DateTimeField(
        null=True,
        blank=True
    )

    class Meta:
        ordering = ["-created_at"]
        verbose_name_plural = "Enquiries"

    def __str__(self):
        return f"Enquiry: {self.listing.title} by {self.sender}"
