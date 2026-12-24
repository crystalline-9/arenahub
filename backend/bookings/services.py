from datetime import timedelta

from django.db import IntegrityError, transaction
from django.utils import timezone

from facilities.models import TimeSlot

from .models import Booking


class BookingError(Exception):
    """Raised when a booking operation violates a business rule."""


def create_booking(*, user, time_slot_id):
    """Create a confirmed reservation for an available time slot."""

    if not user.is_authenticated or not user.is_active:
        raise BookingError(
            "You must be logged in to create a reservation."
        )

    try:
        with transaction.atomic():
            try:
                time_slot = (
                    TimeSlot.objects
                    .select_for_update()
                    .select_related("facility")
                    .get(pk=time_slot_id)
                )
            except TimeSlot.DoesNotExist:
                raise BookingError(
                    "The requested time slot does not exist."
                )

            if not time_slot.facility.is_active:
                raise BookingError(
                    "This facility is no longer available."
                )

            if not time_slot.is_active:
                raise BookingError(
                    "This time slot is no longer available."
                )

            if time_slot.start_time <= timezone.now():
                raise BookingError(
                    "You cannot reserve a time slot that has already started."
                )

            if time_slot.end_time - time_slot.start_time != timedelta(hours=1):
                raise BookingError(
                    "This time slot has an invalid duration."
                )

            if Booking.objects.filter(
                time_slot=time_slot,
                status=Booking.Status.CONFIRMED,
            ).exists():
                raise BookingError(
                    "This time slot is already reserved."
                )

            booking = Booking.objects.create(
                user=user,
                time_slot=time_slot,
                status=Booking.Status.CONFIRMED,
                total_price=time_slot.facility.hourly_rate,
            )

            return booking

    except IntegrityError as exc:
        raise BookingError(
            "The reservation could not be completed. "
            "Please check availability and try again."
        ) from exc

def cancel_booking(*, user, booking_id):
    """Cancel an upcoming reservation owned by the requesting user."""

    if not user.is_authenticated or not user.is_active:
        raise BookingError(
            "You must be logged in to cancel a reservation."
        )

    with transaction.atomic():
        try:
            booking = (
                Booking.objects
                .select_for_update()
                .select_related("time_slot")
                .get(pk=booking_id, user=user)
            )
        except Booking.DoesNotExist:
            raise BookingError(
                "The requested reservation does not exist."
            )

        if booking.status == Booking.Status.CANCELLED:
            raise BookingError(
                "This reservation has already been cancelled."
            )

        now = timezone.now()

        if booking.time_slot.start_time <= now:
            raise BookingError(
                "You cannot cancel a reservation that has already started."
            )

        booking.status = Booking.Status.CANCELLED
        booking.cancelled_at = now

        booking.save(
            update_fields=["status", "cancelled_at"]
        )

        return booking