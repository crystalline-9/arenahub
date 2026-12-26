from django.test import TestCase
from django.templatetags.static import static

from .images import resolve_facility_image
from .models import Facility, Sport
from .templatetags.facility_tags import facility_image


class FacilityImageTests(TestCase):

    @classmethod
    def setUpTestData(cls):
        cls.hockey = Sport.objects.create(name="Hockey")

        cls.facility = Facility.objects.create(
            name="Northpoint Ice Arena",
            sport=cls.hockey,
            hourly_rate=150,
            capacity=200,
        )

    def test_explicit_image_url(self):
        self.facility.name = "External Image Facility"
        self.facility.image = "https://example.com/facility.webp"

        self.assertEqual(
            resolve_facility_image(self.facility),
            "https://example.com/facility.webp",
        )

    def test_local_webp_image(self):
        self.assertEqual(
            resolve_facility_image(self.facility),
            static("images/northpoint-ice-arena.webp"),
        )

    def test_missing_image(self):
        self.facility.name = "Facility Without An Image"

        self.assertEqual(
            resolve_facility_image(self.facility),
            "",
        )

    def test_explicit_image_overrides_local_image(self):
        self.facility.image = "https://example.com/custom.webp"

        self.assertEqual(
            resolve_facility_image(self.facility),
            "https://example.com/custom.webp",
        )

    def test_template_tag_uses_shared_resolution(self):
        self.assertEqual(
            facility_image(self.facility),
            resolve_facility_image(self.facility),
        )

    def test_api_list_returns_resolved_image(self):
        response = self.client.get("/api/facilities/")

        self.assertEqual(response.status_code, 200)

        facility = response.json()["results"][0]

        self.assertEqual(
            facility["image"],
            static("images/northpoint-ice-arena.webp"),
        )
