from django.urls import path

from .api_views import (
    BookingListCreateAPIView,
    BookingCancelAPIView,
)

app_name = "bookings"

urlpatterns = [
    path(
        "",
        BookingListCreateAPIView.as_view(),
        name="list",
    ),
    path(
        "<int:pk>/cancel/",
        BookingCancelAPIView.as_view(),
        name="cancel",
    ),
]
