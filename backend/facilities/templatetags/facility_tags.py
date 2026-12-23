from django import template
from django.contrib.staticfiles import finders
from django.templatetags.static import static
from django.utils.text import slugify

register = template.Library()


@register.simple_tag
def facility_image(facility):
    # Prioritize an explicitly provided image URL
    if facility.image:
        return facility.image

    # Look for a matching local image
    filename = f"images/{slugify(facility.name)}.webp"

    if finders.find(filename):
        return static(filename)

    # No image is available
    return ""