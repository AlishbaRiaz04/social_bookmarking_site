from urllib.parse import urlparse

from django import template

register=template.Library()

@register.filter
def domain_name(url):
    netloc=urlparse(url or '').netloc.lower()
    return netloc.removeprefix('www.')