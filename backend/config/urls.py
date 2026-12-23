from django.conf import settings
from django.contrib import admin
from django.urls import path
from facilities.views import DesignSystemView

urlpatterns = [
    path('admin/', admin.site.urls),
]

# Development-only design system preview
if settings.DEBUG:
    urlpatterns += [
        path(
            'design-system/',
            DesignSystemView.as_view(),
            name='design_system',
        ),
    ]
