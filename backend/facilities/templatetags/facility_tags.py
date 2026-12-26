from django import template

from facilities.images import resolve_facility_image

register = template.Library()


@register.simple_tag
def facility_image(facility):
    return resolve_facility_image(facility)
