from django import template
from urllib.parse import urlparse

register=template.Library()

@register.filter
def domain_name(url):
    parsed_url=urlparse(url)
    return parsed_url.netloc