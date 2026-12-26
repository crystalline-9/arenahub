from django.contrib.staticfiles import finders
from django.templatetags.static import static
from django.utils.text import slugify


def resolve_facility_image(facility):
    """Return an explicit image URL, local static image URL, or empty string."""

    if facility.image:
        return facility.image

    filename = f"images/{slugify(facility.name)}.webp"

    if finders.find(filename):
        return static(filename)

    return ""
