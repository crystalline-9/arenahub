from django.urls import path

from .views import booking_create, booking_list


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
]