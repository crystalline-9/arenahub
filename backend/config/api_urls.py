from django.urls import include, path

app_name = "api"

urlpatterns = [
    path("facilities/", include("facilities.api_urls")),
]
