from django.urls import path

from .views import booking_create, booking_list, booking_cancel


app_name = "bookings"

urlpatterns = [
    path(
        "",
        booking_list,
        name="list",
    ),
    path(
        "reserve/<int:time_slot_id>/",
        booking_create,
        name="create",
    ),
    path(
        "<int:booking_id>/cancel/",
        booking_cancel,
        name="cancel",
    ),
]