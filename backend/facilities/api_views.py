from django.shortcuts import get_object_or_404
from django.utils import timezone

from rest_framework import generics
from rest_framework.permissions import AllowAny

from bookings.models import Booking

from .models import Facility, TimeSlot
from .serializers import FacilitySerializer, TimeSlotSerializer


class FacilityListAPIView(generics.ListAPIView):
    serializer_class = FacilitySerializer
    permission_classes = [AllowAny]

    def get_queryset(self):
        queryset = (
            Facility.objects
            .filter(is_active=True)
            .select_related("sport")
            .order_by("name")
        )

        sport = self.request.query_params.get("sport")

        if sport:
            queryset = queryset.filter(sport__name__iexact=sport)

        return queryset


class FacilityDetailAPIView(generics.RetrieveAPIView):
    serializer_class = FacilitySerializer
    permission_classes = [AllowAny]

    def get_queryset(self):
        return (
            Facility.objects
            .filter(is_active=True)
            .select_related("sport")
        )


class FacilityAvailabilityAPIView(generics.ListAPIView):
    serializer_class = TimeSlotSerializer
    permission_classes = [AllowAny]

    def get_queryset(self):
        facility = get_object_or_404(
            Facility,
            pk=self.kwargs["pk"],
            is_active=True,
        )

        return (
            TimeSlot.objects
            .filter(
                facility=facility,
                is_active=True,
                start_time__gt=timezone.now(),
            )
            .exclude(
                bookings__status=Booking.Status.CONFIRMED,
            )
            .order_by("start_time")
        )
