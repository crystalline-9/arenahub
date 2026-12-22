from django.contrib import admin

from .models import Sport, Facility, TimeSlot


@admin.register(Sport)
class SportAdmin(admin.ModelAdmin):
    list_display = ("id", "name")
    search_fields = ("name",)
    ordering = ("name",)


@admin.register(Facility)
class FacilityAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "name",
        "sport",
        "hourly_rate",
        "capacity",
        "is_active",
    )
    list_filter = ("sport", "is_active")
    search_fields = ("name", "description")
    list_select_related = ("sport",)
    ordering = ("name",)
    list_per_page = 25


@admin.register(TimeSlot)
class TimeSlotAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "facility",
        "start_time",
        "end_time",
        "is_active",
    )
    list_filter = ("is_active", "facility")
    search_fields = ("facility__name",)
    list_select_related = ("facility",)
    ordering = ("start_time",)
    date_hierarchy = "start_time"
    list_per_page = 25
