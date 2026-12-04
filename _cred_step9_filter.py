from pathlib import Path
p = Path("core/templatetags/__init__.py")
if not p.exists():
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text("", encoding="utf-8")

# Unda filter file
fp = Path("core/templatetags/dict_filters.py")
if fp.exists():
    print("[SKIP] dict_filters already exists")
else:
    fp.write_text('''from django import template
register = template.Library()


@register.filter
def get_item(dictionary, key):
    """Pata item kwenye dict kwa key."""
    if not dictionary:
        return None
    return dictionary.get(key)
''', encoding="utf-8")
    print("[OK] dict_filters.py")
