"""
Fix emojis INSIDE script blocks - convert JS string emojis to unicode escapes.
JavaScript handles \\uXXXX natively - browser renders emoji.
"""
import re
from pathlib import Path

SCRIPT_BLOCK = re.compile(r'<script\b[^>]*>(.*?)</script>', re.DOTALL | re.IGNORECASE)


def convert_js_strings(script_content):
    """Convert non-ASCII chars to JS unicode escapes."""
    result = []
    for c in script_content:
        code = ord(c)
        if code > 0xFFFF:
            # Emoji kubwa zaidi ya BMP - convert kwa surrogate pair
            code -= 0x10000
            high = 0xD800 + (code >> 10)
            low = 0xDC00 + (code & 0x3FF)
            result.append('\\u{:04X}\\u{:04X}'.format(high, low))
        elif code > 127:
            result.append('\\u{:04X}'.format(code))
        else:
            result.append(c)
    return ''.join(result)


def main():
    template_dir = Path("templates")
    files_fixed = 0
    total_chars = 0

    print("=" * 70)
    print("JS EMOJI FIXER - Convert script emojis to unicode escapes")
    print("=" * 70)

    # Templates zenye JavaScript nyingi
    JS_TEMPLATES = ["kds.html", "waiter.html", "manager_monitor.html", "devices.html", "devices_form.html", "device_form.html", "order_menu.html", "order_cart.html", "order_track.html"]

    for template in sorted(template_dir.rglob("*.html")):
        if template.name not in JS_TEMPLATES:
            continue

        rel = template.relative_to(template_dir)
        content = template.read_text(encoding="utf-8")
        original_content = content

        def replace_script(match):
            script_body = match.group(1)
            converted = convert_js_strings(script_body)
            return match.group(0).replace(script_body, converted)

        new_content = SCRIPT_BLOCK.sub(replace_script, content)

        if new_content != original_content:
            fixed_count = sum(1 for c in original_content if ord(c) > 127)
            template.write_text(new_content, encoding="utf-8")
            files_fixed += 1
            total_chars += fixed_count
            print("[FIXED] {}  ({} chars)".format(rel, fixed_count))
        else:
            print("[OK]    {}".format(rel))

    print()
    print("Files fixed: {}".format(files_fixed))
    print("Chars converted: {}".format(total_chars))


if __name__ == "__main__":
    main()