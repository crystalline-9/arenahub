from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_http_methods
from django.utils import timezone

from facilities.models import TimeSlot

from .services import BookingError, create_booking
from .models import Booking


@login_required
@require_http_methods(["GET", "POST"])
def booking_create(request, time_slot_id):
    time_slot = get_object_or_404(
        TimeSlot.objects.select_related("facility__sport"),
        pk=time_slot_id,
        is_active=True,
        facility__is_active=True,
    )

    error = None

    is_available = (
        time_slot.start_time > timezone.now()
        and not Booking.objects.filter(
            time_slot=time_slot,
            status=Booking.Status.CONFIRMED,
        ).exists()
    )

    if not is_available:
        error = "This time slot is no longer available."

    if request.method == "POST":
        try:
            booking = create_booking(
                user=request.user,
                time_slot_id=time_slot.pk,
            )
        except BookingError as exc:
            error = str(exc)
            is_available = False
        else:
            return redirect(
                "facilities:detail",
                pk=booking.time_slot.facility_id,
            )

    return render(
        request,
        "bookings/booking_confirm.html",
        {
            "time_slot": time_slot,
            "facility": time_slot.facility,
            "error": error,
            "is_available": is_available,
        },
    )