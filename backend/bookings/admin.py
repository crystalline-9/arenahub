from django.contrib import admin

from .models import Booking


@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "user",
        "time_slot",
        "status",
        "total_price",
        "created_at",
        "cancelled_at",
    )

    list_filter = ("status",)

    search_fields = (
        "user__username",
        "time_slot__facility__name",
    )

    list_select_related = (
        "user",
        "time_slot__facility",
    )

    readonly_fields = (
        "user",
        "time_slot",
        "status",
        "total_price",
        "created_at",
        "cancelled_at",
    )

    ordering = ("-created_at",)
    date_hierarchy = "created_at"
    list_per_page = 25

    def has_add_permission(self, request):
        return False

    def has_delete_permission(self, request, obj=None):
        return False

    def has_change_permission(self, request, obj=None):
        return False