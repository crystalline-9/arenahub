from django.urls import path
from .views import FacilityListView

app_name = "facilities"

urlpatterns = [
    path("", FacilityListView.as_view(), name="list"),
]