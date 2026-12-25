from rest_framework import serializers

from .models import Booking


class BookingSerializer(serializers.ModelSerializer):
    facility_name = serializers.CharField(
        source="time_slot.facility.name",
        read_only=True,
    )
    start_time = serializers.DateTimeField(
        source="time_slot.start_time",
        read_only=True,
    )
    end_time = serializers.DateTimeField(
        source="time_slot.end_time",
        read_only=True,
    )

    class Meta:
        model = Booking
        fields = [
            "id",
            "time_slot",
            "facility_name",
            "start_time",
            "end_time",
            "status",
            "total_price",
            "created_at",
            "cancelled_at",
        ]
        read_only_fields = fields


class BookingCreateSerializer(serializers.Serializer):
    time_slot = serializers.IntegerField(min_value=1)
