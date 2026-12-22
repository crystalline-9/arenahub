from datetime import datetime, time, timedelta
from decimal import Decimal

from django.conf import settings
from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.utils import timezone
from bookings.models import Booking

from bookings.models import Booking
from facilities.models import Sport, Facility, TimeSlot


class Command(BaseCommand):
    help = "Populate ArenaHub with fictional demonstration data."

    @transaction.atomic
    def handle(self, *args, **options):
        if not settings.DEBUG:
            raise CommandError(
                "Demo seeding is only permitted in development mode."
            )

        self.stdout.write("Seeding ArenaHub demonstration data...")

        # 1. Seed sports

        sports_data = {
            "Hockey": "Team sport played on ice.",
            "Basketball": "Team sport played on a court.",
            "Tennis": "Racquet sport played on a court.",
            "Soccer": "Team sport played on a field.",
            "Volleyball": "Team sport played across a net.",
        }

        sports = {}

        for name, description in sports_data.items():
            sport, created = Sport.objects.get_or_create(
                name=name,
                defaults={"description": description},
            )

            sports[name] = sport

            if created:
                self.stdout.write(f"Created sport: {name}")

        # 2. Seed facilities

        facilities_data = [
            ("Northpoint Ice Arena", "Hockey", "150.00", 200, True),
            ("Summit Ice Arena", "Hockey", "125.00", 150, True),
            ("Riverside Court", "Basketball", "75.00", 30, True),
            ("Lakeside Tennis Centre", "Tennis", "40.00", 4, True),
            ("Cedar Valley Field", "Soccer", "100.00", 50, True),
            ("Horizon Volleyball Court", "Volleyball", "60.00", 24, True),
            ("Westwood Ice Arena", "Hockey", "110.00", 100, False),
        ]

        demo_facilities = []

        for name, sport_name, rate, capacity, is_active in facilities_data:
            facility, created = Facility.objects.get_or_create(
                name=name,
                sport=sports[sport_name],
                defaults={
                    "description": (
                        f"A fictional {sport_name.lower()} facility "
                        "created for ArenaHub demonstrations."
                    ),
                    "hourly_rate": Decimal(rate),
                    "capacity": capacity,
                    "is_active": is_active,
                },
            )

            demo_facilities.append(facility)

            if created:
                self.stdout.write(f"Created facility: {name}")

        self.stdout.write(
            self.style.SUCCESS(
                "Sports and facilities seeded successfully."
            )
        )

        # 3. Generate time slots

        self.stdout.write("Generating demonstration time slots...")

        active_facilities = [
            facility
            for facility in demo_facilities
            if facility.is_active
        ]

        first_date = timezone.localdate() + timedelta(days=1)

        slots_created = 0

        for facility in active_facilities:
            for day_offset in range(7):
                slot_date = first_date + timedelta(days=day_offset)

                for hour in range(9, 21):
                    start_time = timezone.make_aware(
                        datetime.combine(slot_date, time(hour))
                    )

                    end_time = start_time + timedelta(hours=1)

                    if TimeSlot.objects.filter(
                        facility=facility,
                        start_time=start_time,
                    ).exists():
                        continue

                    slot = TimeSlot(
                        facility=facility,
                        start_time=start_time,
                        end_time=end_time,
                        is_active=True,
                    )

                    slot.full_clean()
                    slot.save()

                    slots_created += 1

        self.stdout.write(
            self.style.SUCCESS(
                f"Created {slots_created} new time slots."
            )
        )

                # 4. Seed demonstration users

        self.stdout.write("Creating demonstration users...")

        User = get_user_model()

        users_data = [
            ("demo_alex", "Alex", "Morgan"),
            ("demo_jordan", "Jordan", "Taylor"),
            ("demo_sam", "Sam", "Parker"),
        ]

        demo_users = []

        for username, first_name, last_name in users_data:
            user, created = User.objects.get_or_create(
                username=username,
                defaults={
                    "first_name": first_name,
                    "last_name": last_name,
                    "email": f"{username}@example.com",
                },
            )

            if created:
                user.set_unusable_password()
                user.save(update_fields=["password"])

                self.stdout.write(f"Created user: {username}")

            demo_users.append(user)

        self.stdout.write(
            self.style.SUCCESS(
                "Demonstration users seeded successfully."
            )
        )

                # 5. Seed demonstration bookings

        self.stdout.write("Creating demonstration bookings...")

        bookings_data = [
            (demo_users[0], "Northpoint Ice Arena", Booking.Status.CONFIRMED),
            (demo_users[1], "Riverside Court", Booking.Status.CONFIRMED),
            (demo_users[2], "Lakeside Tennis Centre", Booking.Status.CONFIRMED),
            (demo_users[0], "Northpoint Ice Arena", Booking.Status.CANCELLED),
        ]

        bookings_created = 0

        for user, facility_name, status in bookings_data:
            facility = next(
                facility
                for facility in demo_facilities
                if facility.name == facility_name
            )

            slot = TimeSlot.objects.filter(
                facility=facility,
                is_active=True,
                start_time__gt=timezone.now(),
            ).order_by("start_time").first()

            if slot is None:
                continue

            if Booking.objects.filter(
                user=user,
                time_slot=slot,
                status=status,
            ).exists():
                continue

            if status == Booking.Status.CONFIRMED:
                if Booking.objects.filter(
                    time_slot=slot,
                    status=Booking.Status.CONFIRMED,
                ).exists():
                    continue

            booking = Booking(
                user=user,
                time_slot=slot,
                status=status,
                total_price=facility.hourly_rate,
                cancelled_at=(
                    timezone.now()
                    if status == Booking.Status.CANCELLED
                    else None
                ),
            )

            booking.full_clean()
            booking.save()

            bookings_created += 1

        self.stdout.write(
            self.style.SUCCESS(
                f"Created {bookings_created} new demonstration bookings."
            )
        )