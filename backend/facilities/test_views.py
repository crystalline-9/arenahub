from datetime import timedelta
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from bookings.models import Booking
from facilities.models import Facility, Sport, TimeSlot


class PublicFacilityViewTests(TestCase):

    @classmethod
    def setUpTestData(cls):
        cls.hockey = Sport.objects.create(name="Hockey")
        cls.basketball = Sport.objects.create(name="Basketball")

        cls.arena = Facility.objects.create(
            name="Test Ice Arena",
            sport=cls.hockey,
            description="A test hockey facility.",
            hourly_rate=Decimal("150.00"),
            capacity=200,
            is_active=True,
        )

        cls.court = Facility.objects.create(
            name="Test Basketball Court",
            sport=cls.basketball,
            description="A test basketball facility.",
            hourly_rate=Decimal("75.00"),
            capacity=30,
            is_active=True,
        )

        cls.inactive_facility = Facility.objects.create(
            name="Retired Ice Arena",
            sport=cls.hockey,
            hourly_rate=Decimal("100.00"),
            capacity=100,
            is_active=False,
        )

        cls.user = get_user_model().objects.create_user(
            username="test_player",
        )

        future = timezone.now() + timedelta(days=2)
        past = timezone.now() - timedelta(days=2)

        cls.available_slot = TimeSlot.objects.create(
            facility=cls.arena,
            start_time=future,
            end_time=future + timedelta(hours=1),
            is_active=True,
        )

        cls.expired_slot = TimeSlot.objects.create(
            facility=cls.arena,
            start_time=past,
            end_time=past + timedelta(hours=1),
            is_active=True,
        )

        cls.inactive_slot = TimeSlot.objects.create(
            facility=cls.arena,
            start_time=future + timedelta(hours=1),
            end_time=future + timedelta(hours=2),
            is_active=False,
        )

        cls.confirmed_slot = TimeSlot.objects.create(
            facility=cls.arena,
            start_time=future + timedelta(hours=2),
            end_time=future + timedelta(hours=3),
            is_active=True,
        )

        cls.cancelled_slot = TimeSlot.objects.create(
            facility=cls.arena,
            start_time=future + timedelta(hours=3),
            end_time=future + timedelta(hours=4),
            is_active=True,
        )

        cls.other_facility_slot = TimeSlot.objects.create(
            facility=cls.court,
            start_time=future,
            end_time=future + timedelta(hours=1),
            is_active=True,
        )

        Booking.objects.create(
            user=cls.user,
            time_slot=cls.confirmed_slot,
            status=Booking.Status.CONFIRMED,
            total_price=Decimal("150.00"),
        )

        Booking.objects.create(
            user=cls.user,
            time_slot=cls.cancelled_slot,
            status=Booking.Status.CANCELLED,
            total_price=Decimal("150.00"),
            cancelled_at=timezone.now(),
        )

    def test_homepage_returns_success(self):
        response = self.client.get(reverse("home"))

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "home.html")

    def test_homepage_excludes_inactive_facilities(self):
        response = self.client.get(reverse("home"))

        facilities = response.context["featured_facilities"]

        self.assertIn(self.arena, facilities)
        self.assertIn(self.court, facilities)
        self.assertNotIn(self.inactive_facility, facilities)

    def test_facility_directory_returns_success(self):
        response = self.client.get(reverse("facilities:list"))

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(
            response,
            "facilities/facility_list.html",
        )

    def test_directory_excludes_inactive_facilities(self):
        response = self.client.get(reverse("facilities:list"))

        facilities = response.context["facilities"]

        self.assertIn(self.arena, facilities)
        self.assertIn(self.court, facilities)
        self.assertNotIn(self.inactive_facility, facilities)

    def test_directory_filters_by_sport(self):
        response = self.client.get(
            reverse("facilities:list"),
            {"sport": "Hockey"},
        )

        facilities = response.context["facilities"]

        self.assertEqual(response.status_code, 200)
        self.assertEqual(list(facilities), [self.arena])

    def test_directory_invalid_sport_returns_empty_results(self):
        response = self.client.get(
            reverse("facilities:list"),
            {"sport": "Invalid Sport"},
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(list(response.context["facilities"]), [])

    def test_active_facility_detail_returns_success(self):
        response = self.client.get(
            reverse("facilities:detail", args=[self.arena.pk])
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context["facility"], self.arena)
        self.assertTemplateUsed(
            response,
            "facilities/facility_detail.html",
        )

    def test_inactive_facility_detail_returns_404(self):
        response = self.client.get(
            reverse(
                "facilities:detail",
                args=[self.inactive_facility.pk],
            )
        )

        self.assertEqual(response.status_code, 404)

    def test_nonexistent_facility_detail_returns_404(self):
        response = self.client.get(
            reverse("facilities:detail", args=[999999])
        )

        self.assertEqual(response.status_code, 404)

    def test_homepage_limits_featured_facilities_to_three(self):
        for number in range(3):
            Facility.objects.create(
                name=f"Additional Arena {number}",
                sport=self.hockey,
                hourly_rate=Decimal("100.00"),
                capacity=100,
                is_active=True,
            )

        response = self.client.get(reverse("home"))

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            len(response.context["featured_facilities"]),
            3,
        )

    def test_availability_includes_available_slot(self):
        response = self.client.get(
            reverse("facilities:detail", args=[self.arena.pk])
        )

        self.assertIn(
            self.available_slot,
            response.context["available_slots"],
        )

    def test_availability_excludes_expired_slot(self):
        response = self.client.get(
            reverse("facilities:detail", args=[self.arena.pk])
        )

        self.assertNotIn(
            self.expired_slot,
            response.context["available_slots"],
        )

    def test_availability_excludes_inactive_slot(self):
        response = self.client.get(
            reverse("facilities:detail", args=[self.arena.pk])
        )

        self.assertNotIn(
            self.inactive_slot,
            response.context["available_slots"],
        )

    def test_availability_excludes_confirmed_booking(self):
        response = self.client.get(
            reverse("facilities:detail", args=[self.arena.pk])
        )

        self.assertNotIn(
            self.confirmed_slot,
            response.context["available_slots"],
        )

    def test_availability_includes_cancelled_booking_slot(self):
        response = self.client.get(
            reverse("facilities:detail", args=[self.arena.pk])
        )

        self.assertIn(
            self.cancelled_slot,
            response.context["available_slots"],
        )

    def test_availability_is_limited_to_requested_facility(self):
        response = self.client.get(
            reverse("facilities:detail", args=[self.arena.pk])
        )

        self.assertNotIn(
            self.other_facility_slot,
            response.context["available_slots"],
        )
        