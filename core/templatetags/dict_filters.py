from django import template
register = template.Library()


@register.filter
def get_item(dictionary, key):
    """Pata item kwenye dict kwa key."""
    if not dictionary:
        return None
    return dictionary.get(key)
