from datetime import timedelta

from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator
from django.db import models


class Sport(models.Model):
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name



class Facility(models.Model):
    sport = models.ForeignKey(
        Sport,
        on_delete=models.PROTECT,
        related_name="facilities",
    )
    name = models.CharField(max_length=150)
    description = models.TextField()
    hourly_rate = models.DecimalField(
        max_digits=8,
        decimal_places=2,
        validators=[MinValueValidator(0)],
    )
    capacity = models.PositiveIntegerField(
        validators=[MinValueValidator(1)],
    )
    image = models.URLField(blank=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["name"]
        constraints = [
            models.CheckConstraint(
                condition=models.Q(hourly_rate__gte=0),
                name="facility_hourly_rate_nonnegative",
            ),
            models.CheckConstraint(
                condition=models.Q(capacity__gte=1),
                name="facility_capacity_positive",
            ),
        ]

    def __str__(self):
        return self.name



class TimeSlot(models.Model):
    facility = models.ForeignKey(
        Facility,
        on_delete=models.PROTECT,
        related_name="time_slots",
    )
    start_time = models.DateTimeField()
    end_time = models.DateTimeField()
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["start_time"]
        constraints = [
            models.CheckConstraint(
                condition=models.Q(
                    end_time__gt=models.F("start_time")
                ),
                name="timeslot_end_after_start",
            ),
            models.UniqueConstraint(
                fields=["facility", "start_time"],
                name="unique_facility_start_time",
            ),
        ]

    def clean(self):
        super().clean()

        if self.start_time and self.end_time:
            if self.end_time - self.start_time != timedelta(hours=1):
                raise ValidationError({
                    "end_time": "Time slots must be exactly one hour long."
                })

            overlapping_slots = TimeSlot.objects.filter(
                facility_id=self.facility_id,
                start_time__lt=self.end_time,
                end_time__gt=self.start_time,
            ).exclude(pk=self.pk)

            if overlapping_slots.exists():
                raise ValidationError(
                    "This time slot overlaps an existing time slot."
                )

    def __str__(self):
        return (
            f"{self.facility.name}: "
            f"{self.start_time:%Y-%m-%d %H:%M}"
        )



