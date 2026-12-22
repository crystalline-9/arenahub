from datetime import timedelta
from decimal import Decimal
from io import StringIO

from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.core.management import call_command
from django.core.management.base import CommandError
from django.db import IntegrityError, transaction
from django.db.models.deletion import ProtectedError
from django.test import TestCase, override_settings
from django.utils import timezone

from bookings.models import Booking
from .models import Sport, Facility, TimeSlot


class SportModelTests(TestCase):

    def test_create_sport(self):
        sport = Sport.objects.create(
            name="Hockey",
            description="A team sport played on ice.",
        )

        self.assertEqual(sport.name, "Hockey")
        self.assertEqual(Sport.objects.count(), 1)

    def test_sport_string_representation(self):
        sport = Sport.objects.create(name="Tennis")

        self.assertEqual(str(sport), "Tennis")

    def test_sport_name_must_be_unique(self):
        Sport.objects.create(name="Basketball")

        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                Sport.objects.create(name="Basketball")

        self.assertEqual(Sport.objects.count(), 1)


class FacilityModelTests(TestCase):

    @classmethod
    def setUpTestData(cls):
        cls.sport = Sport.objects.create(name="Hockey")

    def create_facility(self, **overrides):
        data = {
            "sport": self.sport,
            "name": "Test Ice Arena",
            "description": "A fictional testing facility.",
            "hourly_rate": Decimal("150.00"),
            "capacity": 200,
        }

        data.update(overrides)

        return Facility(**data)

    def test_create_facility(self):
        facility = self.create_facility()

        facility.full_clean()
        facility.save()

        self.assertEqual(Facility.objects.count(), 1)
        self.assertEqual(facility.sport, self.sport)
        self.assertTrue(facility.is_active)

    def test_facility_string_representation(self):
        facility = self.create_facility()

        self.assertEqual(str(facility), "Test Ice Arena")

    def test_negative_hourly_rate_validation(self):
        facility = self.create_facility(
            hourly_rate=Decimal("-10.00")
        )

        with self.assertRaises(ValidationError):
            facility.full_clean()

    def test_zero_capacity_validation(self):
        facility = self.create_facility(capacity=0)

        with self.assertRaises(ValidationError):
            facility.full_clean()

    def test_negative_hourly_rate_database_constraint(self):
        facility = self.create_facility(
            hourly_rate=Decimal("-10.00")
        )

        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                facility.save()

    def test_zero_capacity_database_constraint(self):
        facility = self.create_facility(capacity=0)

        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                facility.save()

    def test_sport_deletion_is_protected(self):
        facility = self.create_facility()
        facility.save()

        with self.assertRaises(ProtectedError):
            self.sport.delete()

        self.assertEqual(Sport.objects.count(), 1)
        self.assertEqual(Facility.objects.count(), 1)

class TimeSlotModelTests(TestCase):

    @classmethod
    def setUpTestData(cls):
        cls.sport = Sport.objects.create(name="Hockey")

        cls.facility = Facility.objects.create(
            sport=cls.sport,
            name="Test Ice Arena",
            description="A fictional testing facility.",
            hourly_rate=Decimal("150.00"),
            capacity=200,
        )

        cls.start_time = timezone.now() + timedelta(days=1)

    def create_slot(self, **overrides):
        data = {
            "facility": self.facility,
            "start_time": self.start_time,
            "end_time": self.start_time + timedelta(hours=1),
        }

        data.update(overrides)

        return TimeSlot(**data)

    def test_create_valid_time_slot(self):
        slot = self.create_slot()

        slot.full_clean()
        slot.save()

        self.assertEqual(TimeSlot.objects.count(), 1)
        self.assertTrue(slot.is_active)

    def test_slot_must_be_one_hour(self):
        slot = self.create_slot(
            end_time=self.start_time + timedelta(minutes=30)
        )

        with self.assertRaises(ValidationError):
            slot.full_clean()

    def test_overlapping_slots_are_rejected(self):
        existing_slot = self.create_slot()
        existing_slot.save()

        overlapping_slot = self.create_slot(
            start_time=self.start_time + timedelta(minutes=30),
            end_time=self.start_time + timedelta(minutes=90),
        )

        with self.assertRaises(ValidationError):
            overlapping_slot.full_clean()

    def test_adjacent_slots_are_allowed(self):
        first_slot = self.create_slot()
        first_slot.save()

        second_slot = self.create_slot(
            start_time=self.start_time + timedelta(hours=1),
            end_time=self.start_time + timedelta(hours=2),
        )

        second_slot.full_clean()
        second_slot.save()

        self.assertEqual(TimeSlot.objects.count(), 2)

    def test_same_time_at_different_facilities_is_allowed(self):
        first_slot = self.create_slot()
        first_slot.save()

        second_facility = Facility.objects.create(
            sport=self.sport,
            name="Second Test Arena",
            description="Another fictional testing facility.",
            hourly_rate=Decimal("100.00"),
            capacity=100,
        )

        second_slot = self.create_slot(
            facility=second_facility
        )

        second_slot.full_clean()
        second_slot.save()

        self.assertEqual(TimeSlot.objects.count(), 2)

    def test_duplicate_start_time_database_constraint(self):
        self.create_slot().save()

        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                self.create_slot().save()

    def test_end_before_start_database_constraint(self):
        slot = self.create_slot(
            end_time=self.start_time - timedelta(hours=1)
        )

        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                slot.save()

    def test_facility_deletion_is_protected(self):
        self.create_slot().save()

        with self.assertRaises(ProtectedError):
            self.facility.delete()

        self.assertEqual(Facility.objects.count(), 1)
        self.assertEqual(TimeSlot.objects.count(), 1)


class SeedDemoCommandTests(TestCase):

    @override_settings(DEBUG=True)
    def test_seed_demo_creates_expected_records(self):
        call_command("seed_demo", stdout=StringIO())

        User = get_user_model()

        self.assertEqual(Sport.objects.count(), 5)
        self.assertEqual(Facility.objects.count(), 7)
        self.assertEqual(
            Facility.objects.filter(is_active=True).count(),
            6,
        )
        self.assertEqual(TimeSlot.objects.count(), 504)
        self.assertEqual(User.objects.count(), 3)
        self.assertEqual(Booking.objects.count(), 4)

        self.assertEqual(
            Booking.objects.filter(
                status=Booking.Status.CONFIRMED
            ).count(),
            3,
        )

        self.assertEqual(
            Booking.objects.filter(
                status=Booking.Status.CANCELLED
            ).count(),
            1,
        )

    @override_settings(DEBUG=True)
    def test_seed_demo_is_idempotent(self):
        call_command("seed_demo", stdout=StringIO())
        call_command("seed_demo", stdout=StringIO())

        User = get_user_model()

        self.assertEqual(Sport.objects.count(), 5)
        self.assertEqual(Facility.objects.count(), 7)
        self.assertEqual(TimeSlot.objects.count(), 504)
        self.assertEqual(User.objects.count(), 3)
        self.assertEqual(Booking.objects.count(), 4)

    @override_settings(DEBUG=True)
    def test_demo_users_have_unusable_passwords(self):
        call_command("seed_demo", stdout=StringIO())

        User = get_user_model()

        for user in User.objects.all():
            self.assertFalse(user.has_usable_password())
            self.assertFalse(user.is_staff)
            self.assertFalse(user.is_superuser)

    @override_settings(DEBUG=False)
    def test_seed_demo_rejects_non_debug_mode(self):
        with self.assertRaises(CommandError):
            call_command("seed_demo", stdout=StringIO())

        self.assertEqual(Sport.objects.count(), 0)
        self.assertEqual(Facility.objects.count(), 0)
        self.assertEqual(TimeSlot.objects.count(), 0)
        self.assertEqual(Booking.objects.count(), 0)
