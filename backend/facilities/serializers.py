from rest_framework import serializers

from .models import Facility, Sport, TimeSlot


class SportSerializer(serializers.ModelSerializer):
    class Meta:
        model = Sport
        fields = ["id", "name", "description"]


class FacilitySerializer(serializers.ModelSerializer):
    sport = SportSerializer(read_only=True)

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
