"""
Bulletproof emoji fixer.
- Reverses double-encoding (mojibake) using CP1252 mapping
- Converts all emojis to HTML entities
- Handles JS blocks with \\uXXXX escapes
- Idempotent (safe to run multiple times)
- Makes file pure ASCII
"""
import re
from pathlib import Path

SCRIPT_STYLE = re.compile(
    r'(<script\b[^>]*>)(.*?)(</script>)',
    re.DOTALL | re.IGNORECASE,
)
STYLE_BLOCK = re.compile(
    r'(<style\b[^>]*>)(.*?)(</style>)',
    re.DOTALL | re.IGNORECASE,
)


def reverse_mojibake(text):
    """Reverse UTF-8 -> cp1252 -> UTF-8 double-encoding."""
    out = bytearray()
    for c in text:
        code = ord(c)
        if code < 256:
            # Direct byte (ASCII or latin-1 range)
            out.append(code)
        else:
            # Try cp1252 mapping (handles 0x80-0x9F chars like ', ', -, etc)
            try:
                b = c.encode('cp1252')
                out.extend(b)
            except UnicodeEncodeError:
                # Can't reverse - keep original UTF-8 bytes
                out.extend(c.encode('utf-8'))
    try:
        return out.decode('utf-8')
    except UnicodeDecodeError:
        # Reverse failed - return original
        return text


def to_html_entity(c):
    """Non-ASCII -> HTML entity."""
    if ord(c) > 127:
        return '&#{};'.format(ord(c))
    return c


def to_js_escape(c):
    """Non-ASCII -> JavaScript \\uXXXX escape."""
    code = ord(c)
    if code > 0xFFFF:
        code -= 0x10000
        high = 0xD800 + (code >> 10)
        low = 0xDC00 + (code & 0x3FF)
        return '\\u{:04X}\\u{:04X}'.format(high, low)
    if code > 127:
        return '\\u{:04X}'.format(code)
    return c


def convert_chunk(text):
    """Non-ASCII in HTML/regular text -> entities."""
    return ''.join(to_html_entity(c) for c in text)


def convert_js(text):
    """Non-ASCII in JS -> unicode escapes."""
    return ''.join(to_js_escape(c) for c in text)


def fix_template(path):
    """Fix a single file."""
    raw = path.read_bytes()

    try:
        text = raw.decode('utf-8')
    except UnicodeDecodeError:
        print("  [SKIP] Invalid UTF-8: {}".format(path.name))
        return False

    original = text

    # Step 1: reverse mojibake (if any)
    text = reverse_mojibake(text)

    # Step 2: process each section
    result = []
    last_end = 0

    # Find all script and style blocks (in document order)
    blocks = []
    for m in SCRIPT_STYLE.finditer(text):
        blocks.append(('script', m.start(), m.end(), m.group(0), m.group(1), m.group(2), m.group(3)))
    for m in STYLE_BLOCK.finditer(text):
        blocks.append(('style', m.start(), m.end(), m.group(0), m.group(1), m.group(2), m.group(3)))
    blocks.sort(key=lambda b: b[1])

    for kind, start, end, full, open_tag, body, close_tag in blocks:
        # Convert content before this block
        result.append(convert_chunk(text[last_end:start]))

        if kind == 'script':
            # Convert script body to unicode escapes
            result.append(open_tag + convert_js(body) + close_tag)
        else:
            # Style: keep as-is (CSS doesn't support HTML entities)
            result.append(full)

        last_end = end

    # Trailing content
    result.append(convert_chunk(text[last_end:]))

    new_text = ''.join(result)

    if new_text != original:
        with open(path, 'w', encoding='ascii', errors='ignore') as f:
            f.write(new_text)
        return True
    return False


def main():
    templates_dir = Path("templates")
    if not templates_dir.exists():
        print("ERROR: templates/ haipo")
        return

    print("=" * 70)
    print("EMOJI FIX - Reverses mojibake + converts to HTML entities")
    print("=" * 70)

    fixed = 0
    total = 0
    failed = []

    for template in sorted(templates_dir.rglob("*.html")):
        total += 1
        try:
            if fix_template(template):
                print("[FIXED] {}".format(template.relative_to(templates_dir)))
                fixed += 1
        except Exception as e:
            print("[ERROR] {}: {}".format(template.name, e))
            failed.append((template.name, str(e)))

    print()
    print("=" * 70)
    print("Scanned: {}  |  Fixed: {}  |  Errors: {}".format(total, fixed, len(failed)))
    print("=" * 70)

    if failed:
        for name, err in failed:
            print("  {}: {}".format(name, err))

    # Final verification
    print("\nVerification - should be pure ASCII:")
    bad = []
    for template in templates_dir.rglob("*.html"):
        try:
            content = template.read_bytes().decode('ascii')
        except UnicodeDecodeError:
            # Check if non-ASCII remains
            content = template.read_bytes().decode('utf-8', errors='replace')
            remaining = [c for c in content if ord(c) > 127]
            if remaining:
                bad.append((template.name, len(remaining)))

    if not bad:
        print("  ✅ All templates pure ASCII (HTML entities)")
    else:
        print("  ⚠️  Non-ASCII remains:")
        for name, count in bad:
            print("    {}: {} chars".format(name, count))


if __name__ == "__main__":
    main()