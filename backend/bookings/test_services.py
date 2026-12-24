from datetime import timedelta
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.contrib.auth.models import AnonymousUser
from django.test import TestCase
from django.utils import timezone

from facilities.models import Facility, Sport, TimeSlot

from .models import Booking
from .services import BookingError, create_booking, cancel_booking


class BookingServiceTests(TestCase):

    @classmethod
    def setUpTestData(cls):
        User = get_user_model()

        cls.user = User.objects.create_user(
            username="test_player",
        )

        cls.other_user = User.objects.create_user(
            username="other_player",
        )

        cls.sport = Sport.objects.create(name="Hockey")

        cls.facility = Facility.objects.create(
            name="Test Ice Arena",
            sport=cls.sport,
            description="A test hockey facility.",
            hourly_rate=Decimal("150.00"),
            capacity=200,
            is_active=True,
        )

        future = timezone.now() + timedelta(days=2)

        cls.slot = TimeSlot.objects.create(
            facility=cls.facility,
            start_time=future,
            end_time=future + timedelta(hours=1),
            is_active=True,
        )

    def test_create_booking_successfully(self):
        booking = create_booking(
            user=self.user,
            time_slot_id=self.slot.pk,
        )

        self.assertEqual(booking.user, self.user)
        self.assertEqual(booking.time_slot, self.slot)
        self.assertEqual(booking.status, Booking.Status.CONFIRMED)
        self.assertEqual(booking.total_price, Decimal("150.00"))
        self.assertIsNone(booking.cancelled_at)
        self.assertEqual(Booking.objects.count(), 1)

    def test_anonymous_user_cannot_create_booking(self):
        with self.assertRaises(BookingError):
            create_booking(
                user=AnonymousUser(),
                time_slot_id=self.slot.pk,
            )

        self.assertEqual(Booking.objects.count(), 0)

    def test_inactive_user_cannot_create_booking(self):
        self.user.is_active = False
        self.user.save(update_fields=["is_active"])

        with self.assertRaises(BookingError):
            create_booking(
                user=self.user,
                time_slot_id=self.slot.pk,
            )

        self.assertEqual(Booking.objects.count(), 0)

    def test_nonexistent_slot_cannot_be_booked(self):
        with self.assertRaises(BookingError):
            create_booking(
                user=self.user,
                time_slot_id=999999,
            )

        self.assertEqual(Booking.objects.count(), 0)

    def test_inactive_facility_cannot_be_booked(self):
        self.facility.is_active = False
        self.facility.save(update_fields=["is_active"])

        with self.assertRaises(BookingError):
            create_booking(
                user=self.user,
                time_slot_id=self.slot.pk,
            )

        self.assertEqual(Booking.objects.count(), 0)

    def test_inactive_slot_cannot_be_booked(self):
        self.slot.is_active = False
        self.slot.save(update_fields=["is_active"])

        with self.assertRaises(BookingError):
            create_booking(
                user=self.user,
                time_slot_id=self.slot.pk,
            )

        self.assertEqual(Booking.objects.count(), 0)

    def test_expired_slot_cannot_be_booked(self):
        past = timezone.now() - timedelta(days=1)

        self.slot.start_time = past
        self.slot.end_time = past + timedelta(hours=1)
        self.slot.save(update_fields=["start_time", "end_time"])

        with self.assertRaises(BookingError):
            create_booking(
                user=self.user,
                time_slot_id=self.slot.pk,
            )

        self.assertEqual(Booking.objects.count(), 0)

    def test_invalid_slot_duration_cannot_be_booked(self):
        self.slot.end_time = (
            self.slot.start_time + timedelta(hours=2)
        )
        self.slot.save(update_fields=["end_time"])

        with self.assertRaises(BookingError):
            create_booking(
                user=self.user,
                time_slot_id=self.slot.pk,
            )

        self.assertEqual(Booking.objects.count(), 0)

    def test_double_booking_is_rejected(self):
        create_booking(
            user=self.user,
            time_slot_id=self.slot.pk,
        )

        with self.assertRaises(BookingError):
            create_booking(
                user=self.other_user,
                time_slot_id=self.slot.pk,
            )

        self.assertEqual(Booking.objects.count(), 1)

    def test_cancel_booking_successfully(self):
        booking = create_booking(
            user=self.user,
            time_slot_id=self.slot.pk,
        )

        cancel_booking(
            user=self.user,
            booking_id=booking.pk,
        )

        booking.refresh_from_db()

        self.assertEqual(booking.status, Booking.Status.CANCELLED)
        self.assertIsNotNone(booking.cancelled_at)
        self.assertEqual(Booking.objects.count(), 1)

    def test_user_cannot_cancel_another_users_booking(self):
        booking = create_booking(
            user=self.user,
            time_slot_id=self.slot.pk,
        )

        with self.assertRaises(BookingError):
            cancel_booking(
                user=self.other_user,
                booking_id=booking.pk,
            )

        booking.refresh_from_db()

        self.assertEqual(booking.status, Booking.Status.CONFIRMED)
        self.assertIsNone(booking.cancelled_at)

    def test_anonymous_user_cannot_cancel_booking(self):
        booking = create_booking(
            user=self.user,
            time_slot_id=self.slot.pk,
        )

        with self.assertRaises(BookingError):
            cancel_booking(
                user=AnonymousUser(),
                booking_id=booking.pk,
            )

        booking.refresh_from_db()

        self.assertEqual(booking.status, Booking.Status.CONFIRMED)

    def test_inactive_user_cannot_cancel_booking(self):
        booking = create_booking(
            user=self.user,
            time_slot_id=self.slot.pk,
        )

        self.user.is_active = False
        self.user.save(update_fields=["is_active"])

        with self.assertRaises(BookingError):
            cancel_booking(
                user=self.user,
                booking_id=booking.pk,
            )

        booking.refresh_from_db()

        self.assertEqual(booking.status, Booking.Status.CONFIRMED)

    def test_nonexistent_booking_cannot_be_cancelled(self):
        with self.assertRaises(BookingError):
            cancel_booking(
                user=self.user,
                booking_id=999999,
            )

    def test_booking_cannot_be_cancelled_twice(self):
        booking = create_booking(
            user=self.user,
            time_slot_id=self.slot.pk,
        )

        cancelled = cancel_booking(
            user=self.user,
            booking_id=booking.pk,
        )

        original_cancelled_at = cancelled.cancelled_at

        with self.assertRaises(BookingError):
            cancel_booking(
                user=self.user,
                booking_id=booking.pk,
            )

        booking.refresh_from_db()

        self.assertEqual(booking.status, Booking.Status.CANCELLED)
        self.assertEqual(booking.cancelled_at, original_cancelled_at)

    def test_started_booking_cannot_be_cancelled(self):
        booking = create_booking(
            user=self.user,
            time_slot_id=self.slot.pk,
        )

        past = timezone.now() - timedelta(minutes=30)

        self.slot.start_time = past
        self.slot.end_time = past + timedelta(hours=1)
        self.slot.save(update_fields=["start_time", "end_time"])

        with self.assertRaises(BookingError):
            cancel_booking(
                user=self.user,
                booking_id=booking.pk,
            )

        booking.refresh_from_db()

        self.assertEqual(booking.status, Booking.Status.CONFIRMED)

    def test_cancelled_slot_can_be_booked_again(self):
        original_booking = create_booking(
            user=self.user,
            time_slot_id=self.slot.pk,
        )

        cancel_booking(
            user=self.user,
            booking_id=original_booking.pk,
        )

        new_booking = create_booking(
            user=self.other_user,
            time_slot_id=self.slot.pk,
        )

        original_booking.refresh_from_db()

        self.assertEqual(
            original_booking.status,
            Booking.Status.CANCELLED,
        )
        self.assertEqual(
            new_booking.status,
            Booking.Status.CONFIRMED,
        )
        self.assertEqual(new_booking.user, self.other_user)
        self.assertNotEqual(original_booking.pk, new_booking.pk)
        self.assertEqual(Booking.objects.count(), 2)

    def test_booking_preserves_original_price(self):
        booking = create_booking(
            user=self.user,
            time_slot_id=self.slot.pk,
        )

        self.facility.hourly_rate = Decimal("200.00")
        self.facility.save(update_fields=["hourly_rate"])

        booking.refresh_from_db()

        self.assertEqual(booking.total_price, Decimal("150.00"))

        cancel_booking(
            user=self.user,
            booking_id=booking.pk,
        )

        booking.refresh_from_db()

        self.assertEqual(booking.total_price, Decimal("150.00"))