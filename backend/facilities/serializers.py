from rest_framework import serializers

from .images import resolve_facility_image
from .models import Facility, Sport, TimeSlot


class SportSerializer(serializers.ModelSerializer):
    class Meta:
        model = Sport
        fields = ["id", "name", "description"]


class FacilitySerializer(serializers.ModelSerializer):
    sport = SportSerializer(read_only=True)
    image = serializers.SerializerMethodField()

    def get_image(self, obj):
        return resolve_facility_image(obj)

    class Meta:
        model = Facility
        fields = [
            "id",
            "name",
            "description",
            "sport",
            "hourly_rate",
            "capacity",
            "image",
        ]


class TimeSlotSerializer(serializers.ModelSerializer):
    class Meta:
        model = TimeSlot
        fields = [
            "id",
            "facility",
            "start_time",
            "end_time",
        ]
