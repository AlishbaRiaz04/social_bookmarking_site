from django import template
from urllib.parse import urlparse

register=template.Library()

@register.filter
def domain_name(url):
    netloc=urlparse(url or '').netloc.lower()
    return netloc[4:] if netloc.startswith('www.') else netloc