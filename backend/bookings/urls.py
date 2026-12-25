from django.urls import path

from .views import booking_create


app_name = "bookings"

urlpatterns = [
    path(
        "reserve/<int:time_slot_id>/",
        booking_create,
        name="create",
    ),
]