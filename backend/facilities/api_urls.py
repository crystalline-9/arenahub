from django.urls import path

from .api_views import (
    FacilityListAPIView,
    FacilityDetailAPIView,
    FacilityAvailabilityAPIView,
)

app_name = "facilities"

urlpatterns = [
    path(
        "",
        FacilityListAPIView.as_view(),
        name="list",
    ),
    path(
        "<int:pk>/",
        FacilityDetailAPIView.as_view(),
        name="detail",
    ),
    path(
        "<int:pk>/availability/",
        FacilityAvailabilityAPIView.as_view(),
        name="availability",
    ),
]
