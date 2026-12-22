from datetime import timedelta
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction
from django.db.models.deletion import ProtectedError
from django.test import TestCase
from django.utils import timezone

from facilities.models import Sport, Facility, TimeSlot
from .models import Booking


class BookingModelTests(TestCase):

    @classmethod
    def setUpTestData(cls):
        User = get_user_model()

        cls.user = User.objects.create_user(
            username="test_alex"
        )

        cls.second_user = User.objects.create_user(
            username="test_jordan"
        )

        cls.sport = Sport.objects.create(name="Hockey")

        cls.facility = Facility.objects.create(
            sport=cls.sport,
            name="Test Ice Arena",
            description="A fictional testing facility.",
            hourly_rate=Decimal("150.00"),
            capacity=200,
        )

        start_time = timezone.now() + timedelta(days=1)

        cls.slot = TimeSlot.objects.create(
            facility=cls.facility,
            start_time=start_time,
            end_time=start_time + timedelta(hours=1),
        )

    def create_booking(self, **overrides):
        data = {
            "user": self.user,
            "time_slot": self.slot,
            "status": Booking.Status.CONFIRMED,
            "total_price": Decimal("150.00"),
        }

        data.update(overrides)

        return Booking(**data)

    def test_create_confirmed_booking(self):
        booking = self.create_booking()

        booking.full_clean()
        booking.save()

        self.assertEqual(Booking.objects.count(), 1)
        self.assertEqual(
            booking.status,
            Booking.Status.CONFIRMED,
        )
        self.assertIsNone(booking.cancelled_at)

    def test_double_booking_validation(self):
        self.create_booking().save()

        second_booking = self.create_booking(
            user=self.second_user
        )

        with self.assertRaises(ValidationError):
            second_booking.full_clean()

    def test_double_booking_database_constraint(self):
        self.create_booking().save()

        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                self.create_booking(
                    user=self.second_user
                ).save()

        self.assertEqual(Booking.objects.count(), 1)

    def test_cancelled_slot_can_be_rebooked(self):
        original_booking = self.create_booking()
        original_booking.save()

        original_booking.status = Booking.Status.CANCELLED
        original_booking.cancelled_at = timezone.now()

        original_booking.full_clean()
        original_booking.save()

        new_booking = self.create_booking(
            user=self.second_user
        )

        new_booking.full_clean()
        new_booking.save()

        self.assertEqual(Booking.objects.count(), 2)

        self.assertEqual(
            Booking.objects.filter(
                status=Booking.Status.CONFIRMED
            ).count(),
            1,
        )

        self.assertEqual(
            Booking.objects.filter(
                status=Booking.Status.CANCELLED
            ).count(),
            1,
        )

    def test_multiple_cancelled_bookings_are_allowed(self):
        for user in [self.user, self.second_user]:
            booking = self.create_booking(
                user=user,
                status=Booking.Status.CANCELLED,
                cancelled_at=timezone.now(),
            )

            booking.full_clean()
            booking.save()

        self.assertEqual(Booking.objects.count(), 2)

    def test_cancelled_booking_requires_timestamp(self):
        booking = self.create_booking(
            status=Booking.Status.CANCELLED
        )

        with self.assertRaises(ValidationError):
            booking.full_clean()

    def test_confirmed_booking_cannot_have_cancellation_timestamp(self):
        booking = self.create_booking(
            cancelled_at=timezone.now()
        )

        with self.assertRaises(ValidationError):
            booking.full_clean()

    def test_invalid_cancellation_database_constraint(self):
        booking = self.create_booking(
            status=Booking.Status.CANCELLED
        )

        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                booking.save()

    def test_negative_price_validation(self):
        booking = self.create_booking(
            total_price=Decimal("-10.00")
        )

        with self.assertRaises(ValidationError):
            booking.full_clean()

    def test_negative_price_database_constraint(self):
        booking = self.create_booking(
            total_price=Decimal("-10.00")
        )

        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                booking.save()

    def test_booking_preserves_original_price(self):
        booking = self.create_booking()
        booking.save()

        self.facility.hourly_rate = Decimal("175.00")
        self.facility.save()

        booking.refresh_from_db()

        self.assertEqual(
            booking.total_price,
            Decimal("150.00"),
        )

    def test_user_deletion_is_protected(self):
        self.create_booking().save()

        with self.assertRaises(ProtectedError):
            self.user.delete()

    def test_time_slot_deletion_is_protected(self):
        self.create_booking().save()

        with self.assertRaises(ProtectedError):
            self.slot.delete()