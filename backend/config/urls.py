from django.conf import settings
from django.contrib import admin
from django.urls import include, path
from django.views.decorators.csrf import ensure_csrf_cookie
from django.views.generic import TemplateView
from facilities.views import DesignSystemView, HomeView

urlpatterns = [
    path("", HomeView.as_view(), name="home"),
    path(
        "explore/",
        ensure_csrf_cookie(TemplateView.as_view(template_name="explore.html")),
        name="explore",
    ),
    path("admin/", admin.site.urls),
    path("facilities/", include("facilities.urls")),
    path("accounts/", include("accounts.urls")),
    path("bookings/", include("bookings.urls")),
    path("api/", include("config.api_urls")),
]

# Development-only design system preview
if settings.DEBUG:
    urlpatterns += [
        path(
            "design-system/",
            DesignSystemView.as_view(),
            name="design_system",
        ),
    ]
