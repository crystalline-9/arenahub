from datetime import timedelta

from django.contrib.auth import get_user_model
from django.utils import timezone

from rest_framework import status
from rest_framework.test import APITestCase

from bookings.models import Booking

from .models import Facility, Sport, TimeSlot


class FacilityAPITests(APITestCase):

    @classmethod
    def setUpTestData(cls):
        cls.hockey = Sport.objects.create(name="Hockey")
        cls.soccer = Sport.objects.create(name="Soccer")

        cls.arena = Facility.objects.create(
            name="Test Arena",
            sport=cls.hockey,
            hourly_rate=150,
            capacity=100,
        )

        cls.field = Facility.objects.create(
            name="Test Field",
            sport=cls.soccer,
            hourly_rate=100,
            capacity=50,
        )

        cls.inactive = Facility.objects.create(
            name="Inactive Arena",
            sport=cls.hockey,
            hourly_rate=100,
            capacity=50,
            is_active=False,
        )

        cls.user = get_user_model().objects.create_user(
            username="api_test_player",
        )

        now = timezone.now()
        future = now + timedelta(days=2)

        cls.available = TimeSlot.objects.create(
            facility=cls.arena,
            start_time=future,
            end_time=future + timedelta(hours=1),
        )

        cls.expired = TimeSlot.objects.create(
            facility=cls.arena,
            start_time=now - timedelta(hours=2),
            end_time=now - timedelta(hours=1),
        )

        cls.reserved = TimeSlot.objects.create(
            facility=cls.arena,
            start_time=future + timedelta(hours=1),
            end_time=future + timedelta(hours=2),
        )

        cls.disabled = TimeSlot.objects.create(
            facility=cls.arena,
            start_time=future + timedelta(hours=2),
            end_time=future + timedelta(hours=3),
            is_active=False,
        )

        cls.cancelled = TimeSlot.objects.create(
            facility=cls.arena,
            start_time=future + timedelta(hours=3),
            end_time=future + timedelta(hours=4),
        )

        Booking.objects.create(
            user=cls.user,
            time_slot=cls.reserved,
            total_price=150,
        )

        Booking.objects.create(
            user=cls.user,
            time_slot=cls.cancelled,
            total_price=150,
            status=Booking.Status.CANCELLED,
            cancelled_at=now,
        )

    def test_public_facility_list(self):
        response = self.client.get("/api/facilities/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["count"], 2)

    def test_inactive_facility_excluded(self):
        response = self.client.get("/api/facilities/")
        ids = [item["id"] for item in response.data["results"]]
        self.assertNotIn(self.inactive.pk, ids)

    def test_sport_filter(self):
        response = self.client.get(
            "/api/facilities/", {"sport": "hockey"}
        )
        self.assertEqual(response.data["count"], 1)
        self.assertEqual(
            response.data["results"][0]["id"], self.arena.pk
        )

    def test_unknown_sport_filter(self):
        response = self.client.get(
            "/api/facilities/", {"sport": "Unknown"}
        )
        self.assertEqual(response.data["count"], 0)

    def test_facility_detail(self):
        response = self.client.get(
            f"/api/facilities/{self.arena.pk}/"
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["name"], self.arena.name)
        self.assertEqual(response.data["sport"]["name"], "Hockey")

    def test_inactive_facility_detail(self):
        response = self.client.get(
            f"/api/facilities/{self.inactive.pk}/"
        )
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_missing_facility_detail(self):
        response = self.client.get("/api/facilities/999999/")
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_facility_modification_not_allowed(self):
        response = self.client.post("/api/facilities/", {})
        self.assertEqual(
            response.status_code,
            status.HTTP_405_METHOD_NOT_ALLOWED,
        )

    def test_availability_rules(self):
        response = self.client.get(
            f"/api/facilities/{self.arena.pk}/availability/"
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)

        ids = {item["id"] for item in response.data["results"]}

        self.assertEqual(
            ids, {self.available.pk, self.cancelled.pk}
        )

    def test_inactive_facility_availability(self):
        response = self.client.get(
            f"/api/facilities/{self.inactive.pk}/availability/"
        )
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_availability_does_not_expose_customer_data(self):
        response = self.client.get(
            f"/api/facilities/{self.arena.pk}/availability/"
        )

        for item in response.data["results"]:
            self.assertEqual(
                set(item.keys()),
                {"id", "facility", "start_time", "end_time"},
            )

    def test_facility_pagination(self):
        for number in range(12):
            Facility.objects.create(
                name=f"Extra Facility {number:02d}",
                sport=self.hockey,
                hourly_rate=50,
                capacity=20,
            )

        response = self.client.get("/api/facilities/")

        self.assertEqual(response.data["count"], 14)
        self.assertEqual(len(response.data["results"]), 10)
        self.assertIsNotNone(response.data["next"])

        second_page = self.client.get(
            "/api/facilities/", {"page": 2}
        )

        self.assertEqual(len(second_page.data["results"]), 4)
        self.assertIsNone(second_page.data["next"])
