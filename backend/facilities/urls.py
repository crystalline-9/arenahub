from django.urls import path
from .views import FacilityListView, FacilityDetailView

app_name = "facilities"

urlpatterns = [
    path("", FacilityListView.as_view(), name="list"),
    path("<int:pk>/", FacilityDetailView.as_view(), name="detail"),
]