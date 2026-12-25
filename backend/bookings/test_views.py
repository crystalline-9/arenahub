from datetime import timedelta
from decimal import Decimal
from html.parser import HTMLParser

from django.contrib.auth import get_user_model
from django.test import Client, TestCase
from django.urls import reverse
from django.utils import timezone

from facilities.models import Facility, Sport, TimeSlot

from .models import Booking


User = get_user_model()


class CSRFFormParser(HTMLParser):
    """Extract the CSRF token from a specific rendered form."""

    def __init__(self, action):
        super().__init__()
        self.action = action
        self.inside_form = False
        self.token = None

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)

        if tag == "form":
            self.inside_form = attrs.get("action") == self.action

        if tag == "input" and self.inside_form:
            if attrs.get("name") == "csrfmiddlewaretoken":
                self.token = attrs.get("value")

    def handle_endtag(self, tag):
        if tag == "form":
            self.inside_form = False


class BookingViewTests(TestCase):

    @classmethod
    def setUpTestData(cls):
        cls.user = User.objects.create_user(
            username="test_player",
        )

        cls.other_user = User.objects.create_user(
            username="other_player",
        )

        cls.sport = Sport.objects.create(
            name="Hockey",
        )

        cls.facility = Facility.objects.create(
            sport=cls.sport,
            name="Test Ice Arena",
            hourly_rate=Decimal("150.00"),
            capacity=200,
        )

        start = timezone.now() + timedelta(days=2)

        cls.slot = TimeSlot.objects.create(
            facility=cls.facility,
            start_time=start,
            end_time=start + timedelta(hours=1),
        )

        cls.other_slot = TimeSlot.objects.create(
            facility=cls.facility,
            start_time=start + timedelta(hours=2),
            end_time=start + timedelta(hours=3),
        )

    def setUp(self):
        self.client.force_login(self.user)

    def make_booking(self, user=None, slot=None):
        return Booking.objects.create(
            user=user or self.user,
            time_slot=slot or self.slot,
            status=Booking.Status.CONFIRMED,
            total_price=self.facility.hourly_rate,
        )

    # Authentication

    def test_guest_cannot_access_dashboard(self):
        self.client.logout()

        response = self.client.get(
            reverse("bookings:list")
        )

        self.assertRedirects(
            response,
            reverse("accounts:login") + "?next=/bookings/",
        )

    def test_guest_cannot_create_booking(self):
        self.client.logout()

        response = self.client.post(
            reverse("bookings:create", args=[self.slot.pk])
        )

        self.assertEqual(response.status_code, 302)
        self.assertEqual(Booking.objects.count(), 0)

    def test_guest_cannot_cancel_booking(self):
        booking = self.make_booking()
        self.client.logout()

        response = self.client.post(
            reverse("bookings:cancel", args=[booking.pk])
        )

        self.assertEqual(response.status_code, 302)

        booking.refresh_from_db()

        self.assertEqual(
            booking.status,
            Booking.Status.CONFIRMED,
        )

    # Reservation creation

    def test_confirmation_page_loads(self):
        response = self.client.get(
            reverse("bookings:create", args=[self.slot.pk])
        )

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(
            response,
            "bookings/booking_confirm.html",
        )
        self.assertTrue(response.context["is_available"])
        self.assertEqual(Booking.objects.count(), 0)

    def test_user_can_create_booking(self):
        response = self.client.post(
            reverse("bookings:create", args=[self.slot.pk])
        )

        self.assertRedirects(
            response,
            reverse("bookings:list"),
        )

        booking = Booking.objects.get(
            time_slot=self.slot,
        )

        self.assertEqual(booking.user, self.user)
        self.assertEqual(
            booking.status,
            Booking.Status.CONFIRMED,
        )
        self.assertEqual(
            booking.total_price,
            Decimal("150.00"),
        )

    def test_duplicate_booking_is_rejected(self):
        self.make_booking(user=self.other_user)

        response = self.client.post(
            reverse("bookings:create", args=[self.slot.pk])
        )

        self.assertEqual(response.status_code, 200)
        self.assertFalse(response.context["is_available"])
        self.assertEqual(Booking.objects.count(), 1)

    def test_inactive_slot_returns_404(self):
        self.slot.is_active = False
        self.slot.save(update_fields=["is_active"])

        response = self.client.post(
            reverse("bookings:create", args=[self.slot.pk])
        )

        self.assertEqual(response.status_code, 404)
        self.assertEqual(Booking.objects.count(), 0)

    def test_inactive_facility_returns_404(self):
        self.facility.is_active = False
        self.facility.save(update_fields=["is_active"])

        response = self.client.post(
            reverse("bookings:create", args=[self.slot.pk])
        )

        self.assertEqual(response.status_code, 404)
        self.assertEqual(Booking.objects.count(), 0)

    # Dashboard privacy

    def test_dashboard_displays_own_bookings_only(self):
        own_booking = self.make_booking()

        self.make_booking(
            user=self.other_user,
            slot=self.other_slot,
        )

        response = self.client.get(
            reverse("bookings:list")
        )

        self.assertEqual(response.status_code, 200)

        self.assertEqual(
            list(response.context["upcoming_bookings"]),
            [own_booking],
        )

        self.assertEqual(
            response.context["upcoming_count"],
            1,
        )

    def test_dashboard_displays_cancelled_history(self):
        booking = self.make_booking()

        booking.status = Booking.Status.CANCELLED
        booking.cancelled_at = timezone.now()
        booking.save()

        response = self.client.get(
            reverse("bookings:list")
        )

        self.assertEqual(
            response.context["upcoming_count"],
            0,
        )

        self.assertEqual(
            list(response.context["cancelled_bookings"]),
            [booking],
        )

    # Reservation cancellation

    def test_user_can_cancel_own_booking(self):
        booking = self.make_booking()

        response = self.client.post(
            reverse("bookings:cancel", args=[booking.pk])
        )

        self.assertRedirects(
            response,
            reverse("bookings:list"),
        )

        booking.refresh_from_db()

        self.assertEqual(
            booking.status,
            Booking.Status.CANCELLED,
        )
        self.assertIsNotNone(booking.cancelled_at)

    def test_user_cannot_cancel_another_users_booking(self):
        booking = self.make_booking(
            user=self.other_user,
        )

        response = self.client.post(
            reverse("bookings:cancel", args=[booking.pk])
        )

        self.assertEqual(response.status_code, 404)

        booking.refresh_from_db()

        self.assertEqual(
            booking.status,
            Booking.Status.CONFIRMED,
        )

    def test_cancellation_rejects_get_request(self):
        booking = self.make_booking()

        response = self.client.get(
            reverse("bookings:cancel", args=[booking.pk])
        )

        self.assertEqual(response.status_code, 405)

        booking.refresh_from_db()

        self.assertEqual(
            booking.status,
            Booking.Status.CONFIRMED,
        )

    def test_started_booking_cannot_be_cancelled(self):
        start = timezone.now() - timedelta(minutes=15)

        self.slot.start_time = start
        self.slot.end_time = start + timedelta(hours=1)
        self.slot.save()

        booking = self.make_booking()

        response = self.client.post(
            reverse("bookings:cancel", args=[booking.pk])
        )

        self.assertRedirects(
            response,
            reverse("bookings:list"),
        )

        booking.refresh_from_db()

        self.assertEqual(
            booking.status,
            Booking.Status.CONFIRMED,
        )

    def test_cancelled_slot_can_be_reserved_again(self):
        original_booking = self.make_booking()

        self.client.post(
            reverse(
                "bookings:cancel",
                args=[original_booking.pk],
            )
        )

        response = self.client.post(
            reverse("bookings:create", args=[self.slot.pk])
        )

        self.assertRedirects(
            response,
            reverse("bookings:list"),
        )

        original_booking.refresh_from_db()

        self.assertEqual(
            original_booking.status,
            Booking.Status.CANCELLED,
        )

        self.assertEqual(
            Booking.objects.filter(
                time_slot=self.slot,
                status=Booking.Status.CONFIRMED,
            ).count(),
            1,
        )

        self.assertEqual(
            Booking.objects.filter(
                time_slot=self.slot,
            ).count(),
            2,
        )

    # CSRF protection

    def test_cancellation_without_csrf_token_is_rejected(self):
        booking = self.make_booking()

        csrf_client = Client(enforce_csrf_checks=True)
        csrf_client.force_login(self.user)

        csrf_client.get(reverse("bookings:list"))

        response = csrf_client.post(
            reverse("bookings:cancel", args=[booking.pk])
        )

        self.assertEqual(response.status_code, 403)

        booking.refresh_from_db()

        self.assertEqual(
            booking.status,
            Booking.Status.CONFIRMED,
        )

    def test_cancellation_with_rendered_csrf_token_succeeds(self):
        booking = self.make_booking()

        csrf_client = Client(enforce_csrf_checks=True)
        csrf_client.force_login(self.user)

        cancel_url = reverse(
            "bookings:cancel",
            args=[booking.pk],
        )

        dashboard = csrf_client.get(
            reverse("bookings:list")
        )

        parser = CSRFFormParser(cancel_url)
        parser.feed(dashboard.content.decode())

        self.assertTrue(
            parser.token,
            "Cancellation form is missing its CSRF token.",
        )

        response = csrf_client.post(
            cancel_url,
            {"csrfmiddlewaretoken": parser.token},
        )

        self.assertRedirects(
            response,
            reverse("bookings:list"),
        )

        booking.refresh_from_db()

        self.assertEqual(
            booking.status,
            Booking.Status.CANCELLED,
        )