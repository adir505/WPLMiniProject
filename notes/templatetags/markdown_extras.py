from django import template
from django.utils.html import escape
from django.utils.safestring import mark_safe

import markdown

register = template.Library()


@register.filter(name='render_markdown')
def render_markdown(value):
    if not value:
        return ''

    safe_text = escape(value)
    rendered = markdown.markdown(
        safe_text,
        extensions=['extra', 'nl2br', 'sane_lists'],
    )
    return mark_safe(rendered)
