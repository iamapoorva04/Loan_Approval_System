from django import template
from ..formatting import inr as _inr

register = template.Library()


@register.filter
def inr(value):
    return _inr(value)