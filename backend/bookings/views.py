from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_http_methods, require_POST
from django.utils import timezone
from django.contrib import messages

from facilities.models import TimeSlot

from .services import BookingError, create_booking, cancel_booking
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
            messages.success(
                request,
                "Your reservation has been confirmed.",
            )
            return redirect("bookings:list")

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

@login_required
def booking_list(request):
    now = timezone.now()

    bookings = (
        Booking.objects
        .filter(user=request.user)
        .select_related("time_slot__facility__sport")
    )

    upcoming_bookings = bookings.filter(
        status=Booking.Status.CONFIRMED,
        time_slot__end_time__gt=now,
    ).order_by("time_slot__start_time")

    completed_bookings = bookings.filter(
        status=Booking.Status.CONFIRMED,
        time_slot__end_time__lte=now,
    ).order_by("-time_slot__start_time")

    cancelled_bookings = bookings.filter(
        status=Booking.Status.CANCELLED,
    ).order_by("-cancelled_at")

    return render(
        request,
        "bookings/booking_list.html",
        {
            "upcoming_bookings": upcoming_bookings,
            "completed_bookings": completed_bookings,
            "cancelled_bookings": cancelled_bookings,
            "upcoming_count": upcoming_bookings.count(),
            "completed_count": completed_bookings.count(),
            "cancelled_count": cancelled_bookings.count(),
            "now": now,
        },
    )

@login_required
@require_POST
def booking_cancel(request, booking_id):
    booking = get_object_or_404(
        Booking,
        pk=booking_id,
        user=request.user,
    )

    try:
        cancel_booking(
            user=request.user,
            booking_id=booking.pk,
        )
    except BookingError as exc:
        messages.error(request, str(exc))
    else:
        messages.success(
            request,
            "Your reservation has been cancelled.",
        )

    return redirect("bookings:list")