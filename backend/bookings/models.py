from django.conf import settings
from django.core.validators import MinValueValidator
from django.db import models

from facilities.models import TimeSlot


class Booking(models.Model):
    class Status(models.TextChoices):
        CONFIRMED = "confirmed", "Confirmed"
        CANCELLED = "cancelled", "Cancelled"

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="bookings",
    )
    time_slot = models.ForeignKey(
        TimeSlot,
        on_delete=models.PROTECT,
        related_name="bookings",
    )
    status = models.CharField(
        max_length=10,
        choices=Status.choices,
        default=Status.CONFIRMED,
    )
    total_price = models.DecimalField(
        max_digits=8,
        decimal_places=2,
        validators=[MinValueValidator(0)],
    )
    created_at = models.DateTimeField(auto_now_add=True)
    cancelled_at = models.DateTimeField(
        null=True,
        blank=True,
    )

    class Meta:
        ordering = ["-created_at"]
        constraints = [
            models.UniqueConstraint(
                fields=["time_slot"],
                condition=models.Q(status="confirmed"),
                name="unique_confirmed_booking_per_slot",
            ),
            models.CheckConstraint(
                condition=models.Q(total_price__gte=0),
                name="booking_total_price_nonnegative",
            ),
            models.CheckConstraint(
                condition=(
                    models.Q(
                        status="confirmed",
                        cancelled_at__isnull=True,
                    )
                    | models.Q(
                        status="cancelled",
                        cancelled_at__isnull=False,
                    )
                ),
                name="booking_valid_status_and_cancellation",
            ),
        ]

    def __str__(self):
        return f"Booking #{self.pk} - {self.status}"