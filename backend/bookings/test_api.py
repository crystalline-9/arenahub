from datetime import timedelta

from django.contrib.auth import get_user_model
from django.utils import timezone

from rest_framework import status
from rest_framework.test import APIClient, APITestCase

from facilities.models import Facility, Sport, TimeSlot

from .models import Booking


class BookingAPITests(APITestCase):

    @classmethod
    def setUpTestData(cls):
        User = get_user_model()

        cls.user = User.objects.create_user(
            username="api_player",
        )

        cls.other_user = User.objects.create_user(
            username="other_api_player",
        )

        cls.sport = Sport.objects.create(name="Hockey")

        cls.facility = Facility.objects.create(
            name="API Test Arena",
            sport=cls.sport,
            hourly_rate=150,
            capacity=100,
        )

        future = timezone.now() + timedelta(days=2)

        cls.slot = TimeSlot.objects.create(
            facility=cls.facility,
            start_time=future,
            end_time=future + timedelta(hours=1),
        )

        cls.url = "/api/bookings/"

    def authenticate(self):
        self.client.force_authenticate(user=self.user)

    def make_booking(self, user=None):
        return Booking.objects.create(
            user=user or self.user,
            time_slot=self.slot,
            total_price=150,
        )

    def cancel_url(self, booking):
        return f"/api/bookings/{booking.pk}/cancel/"

    def test_guest_cannot_list_bookings(self):
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_guest_cannot_create_booking(self):
        response = self.client.post(
            self.url, {"time_slot": self.slot.pk}, format="json"
        )
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
        self.assertEqual(Booking.objects.count(), 0)

    def test_guest_cannot_cancel_booking(self):
        booking = self.make_booking()
        response = self.client.post(self.cancel_url(booking))
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

        booking.refresh_from_db()
        self.assertEqual(booking.status, Booking.Status.CONFIRMED)

    def test_authenticated_booking_creation(self):
        self.authenticate()

        response = self.client.post(
            self.url, {"time_slot": self.slot.pk}, format="json"
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

        booking = Booking.objects.get(pk=response.data["id"])
        self.assertEqual(booking.user, self.user)
        self.assertEqual(booking.time_slot, self.slot)
        self.assertEqual(booking.total_price, 150)
        self.assertEqual(booking.status, Booking.Status.CONFIRMED)

    def test_client_cannot_override_booking_fields(self):
        self.authenticate()

        response = self.client.post(
            self.url,
            {
                "time_slot": self.slot.pk,
                "user": self.other_user.pk,
                "total_price": "0.01",
                "status": "cancelled",
            },
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

        booking = Booking.objects.get(pk=response.data["id"])
        self.assertEqual(booking.user, self.user)
        self.assertEqual(booking.total_price, 150)
        self.assertEqual(booking.status, Booking.Status.CONFIRMED)

    def test_missing_time_slot(self):
        self.authenticate()
        response = self.client.post(self.url, {}, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_invalid_time_slot(self):
        self.authenticate()

        for value in [-1, 0, "invalid"]:
            with self.subTest(value=value):
                response = self.client.post(
                    self.url, {"time_slot": value}, format="json"
                )
                self.assertEqual(
                    response.status_code,
                    status.HTTP_400_BAD_REQUEST,
                )

    def test_nonexistent_time_slot(self):
        self.authenticate()
        response = self.client.post(
            self.url, {"time_slot": 999999}, format="json"
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_duplicate_booking_rejected(self):
        self.make_booking(user=self.other_user)
        self.authenticate()

        response = self.client.post(
            self.url, {"time_slot": self.slot.pk}, format="json"
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(Booking.objects.count(), 1)

    def test_expired_slot_rejected(self):
        self.authenticate()

        now = timezone.now()

        slot = TimeSlot.objects.create(
            facility=self.facility,
            start_time=now - timedelta(hours=2),
            end_time=now - timedelta(hours=1),
        )

        response = self.client.post(
            self.url, {"time_slot": slot.pk}, format="json"
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_inactive_slot_rejected(self):
        self.slot.is_active = False
        self.slot.save(update_fields=["is_active"])
        self.authenticate()

        response = self.client.post(
            self.url, {"time_slot": self.slot.pk}, format="json"
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_inactive_facility_rejected(self):
        self.facility.is_active = False
        self.facility.save(update_fields=["is_active"])
        self.authenticate()

        response = self.client.post(
            self.url, {"time_slot": self.slot.pk}, format="json"
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_booking_list_ownership(self):
        other_booking = self.make_booking(user=self.other_user)
        self.authenticate()

        response = self.client.get(self.url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["count"], 0)

        self.client.force_authenticate(user=self.other_user)
        response = self.client.get(self.url)

        self.assertEqual(response.data["count"], 1)
        self.assertEqual(
            response.data["results"][0]["id"], other_booking.pk
        )

    def test_owner_can_cancel_booking(self):
        booking = self.make_booking()
        self.authenticate()

        response = self.client.post(self.cancel_url(booking))

        self.assertEqual(response.status_code, status.HTTP_200_OK)

        booking.refresh_from_db()
        self.assertEqual(booking.status, Booking.Status.CANCELLED)
        self.assertIsNotNone(booking.cancelled_at)
        self.assertEqual(Booking.objects.count(), 1)

    def test_other_user_cannot_cancel_booking(self):
        booking = self.make_booking(user=self.other_user)
        self.authenticate()

        response = self.client.post(self.cancel_url(booking))

        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

        booking.refresh_from_db()
        self.assertEqual(booking.status, Booking.Status.CONFIRMED)

    def test_get_cannot_cancel_booking(self):
        booking = self.make_booking()
        self.authenticate()

        response = self.client.get(self.cancel_url(booking))

        self.assertEqual(
            response.status_code,
            status.HTTP_405_METHOD_NOT_ALLOWED,
        )

        booking.refresh_from_db()
        self.assertEqual(booking.status, Booking.Status.CONFIRMED)

    def test_cancelled_slot_can_be_rebooked(self):
        booking = self.make_booking()
        self.authenticate()

        self.client.post(self.cancel_url(booking))

        response = self.client.post(
            self.url, {"time_slot": self.slot.pk}, format="json"
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Booking.objects.count(), 2)

        booking.refresh_from_db()
        self.assertEqual(booking.status, Booking.Status.CANCELLED)

    def test_session_creation_requires_csrf(self):
        client = APIClient(enforce_csrf_checks=True)
        client.force_login(self.user)

        response = client.post(
            self.url, {"time_slot": self.slot.pk}, format="json"
        )

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
        self.assertEqual(Booking.objects.count(), 0)

    def test_session_creation_with_valid_csrf(self):
        client = APIClient(enforce_csrf_checks=True)
        client.force_login(self.user)

        client.get("/accounts/login/")
        token = client.cookies["csrftoken"].value

        response = client.post(
            self.url,
            {"time_slot": self.slot.pk},
            format="json",
            HTTP_X_CSRFTOKEN=token,
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

    def test_session_cancellation_requires_csrf(self):
        booking = self.make_booking()

        client = APIClient(enforce_csrf_checks=True)
        client.force_login(self.user)

        response = client.post(self.cancel_url(booking))

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

        booking.refresh_from_db()
        self.assertEqual(booking.status, Booking.Status.CONFIRMED)
