"""
Emoji Fix v4 - Correct approach:
1. DECODE existing entities (&#240; -> ð, etc.)
2. REVERSE mojibake (ðŸ'‹ -> 👋)
3. RE-ENCODE non-ASCII to correct entities (👋 -> &#128075;)
4. Handle JS blocks with \\uXXXX, skip style blocks
"""
import re
from pathlib import Path
from datetime import datetime
import shutil

SCRIPT_STYLE = re.compile(
    r'(<script\b[^>]*>)(.*?)(</script>)|(<style\b[^>]*>)(.*?)(</style>)',
    re.DOTALL | re.IGNORECASE
)

# Chars in cp1252 0x80-0xFF range that mojibake uses
CP1252_MOJIBAKE_CHARS = (
    '\u20ac\u201a\u0192\u201e\u2026\u2020\u2021\u02c6\u2030\u0160'
    '\u2039\u0152\u017d\u2018\u2019\u201c\u201d\u2022\u2013\u2014'
    '\u02dc\u2122\u0161\u203a\u0153\u017e\u0178'
)


def decode_numeric_entities(text):
    """&#NNN; -> chr(NNN). Named entities (&amp;) untouched."""
    return re.sub(r'&#(\d+);', lambda m: chr(int(m.group(1))), text)


def try_reverse_segment(segment):
    """Try to reverse a mojibake segment. Return decoded string or None."""
    try:
        bs = bytearray()
        for c in segment:
            code = ord(c)
            if code < 256:
                bs.append(code)
            else:
                bs.extend(c.encode('cp1252'))
        decoded = bs.decode('utf-8')
        # Sanity: all result chars must be non-ASCII (mojibake always produces non-ASCII)
        if decoded and all(ord(ch) > 0x7F for ch in decoded):
            return decoded
    except (UnicodeEncodeError, UnicodeDecodeError):
        pass
    return None


def reverse_mojibake(text):
    """Reverse mojibake in-place, handling mixed content."""
    result = []
    i = 0
    while i < len(text):
        matched = False
        for length in (4, 3, 2):
            if i + length > len(text):
                continue
            segment = text[i:i+length]
            # Skip segments without any non-ASCII (won't be mojibake)
            if not any(ord(c) > 0x7F for c in segment):
                continue
            decoded = try_reverse_segment(segment)
            if decoded:
                result.append(decoded)
                i += length
                matched = True
                break
        if not matched:
            result.append(text[i])
            i += 1
    return ''.join(result)


def encode_html(text):
    """Non-ASCII -> HTML entities (&#NNN;)."""
    return ''.join('&#{};'.format(ord(c)) if ord(c) > 127 else c for c in text)


def encode_js(text):
    """Non-ASCII -> JavaScript \\uXXXX escapes."""
    out = []
    for c in text:
        code = ord(c)
        if code > 0xFFFF:
            code -= 0x10000
            high = 0xD800 + (code >> 10)
            low = 0xDC00 + (code & 0x3FF)
            out.append('\\u{:04X}\\u{:04X}'.format(high, low))
        elif code > 127:
            out.append('\\u{:04X}'.format(code))
        else:
            out.append(c)
    return ''.join(out)


def process_html_chunk(text):
    decoded = decode_numeric_entities(text)
    reversed_text = reverse_mojibake(decoded)
    return encode_html(reversed_text)


def process_script_chunk(text):
    decoded = decode_numeric_entities(text)
    reversed_text = reverse_mojibake(decoded)
    return encode_js(reversed_text)


def fix_file(path):
    raw = path.read_bytes()
    try:
        text = raw.decode('utf-8')
    except UnicodeDecodeError:
        return False

    original = text
    result = []
    last_end = 0

    for m in SCRIPT_STYLE.finditer(text):
        html_chunk = text[last_end:m.start()]
        result.append(process_html_chunk(html_chunk))

        if m.group(1):  # script block
            result.append(m.group(1))
            result.append(process_script_chunk(m.group(2)))
            result.append(m.group(3))
        else:  # style block - leave as-is
            result.append(m.group(4))
            result.append(m.group(5))
            result.append(m.group(6))

        last_end = m.end()

    result.append(process_html_chunk(text[last_end:]))
    new_text = ''.join(result)

    if new_text != original:
        path.write_text(new_text, encoding='utf-8')
        return True
    return False


def main():
    templates_dir = Path("templates")
    if not templates_dir.exists():
        print("ERROR: templates/ haipo")
        return

    # Backup
    backup_name = "backups_emoji_v4_" + datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_dir = Path(backup_name)
    backup_dir.mkdir()
    shutil.copytree(templates_dir, backup_dir / "templates")
    print("Backup: {}/".format(backup_name))
    print()

    print("=" * 70)
    print("EMOJI FIX v4 - Decode + Reverse + Re-encode")
    print("=" * 70)

    fixed = 0
    total = 0

    for template in sorted(templates_dir.rglob("*.html")):
        total += 1
        try:
            if fix_file(template):
                print("[FIXED] {}".format(template.relative_to(templates_dir)))
                fixed += 1
        except Exception as e:
            print("[ERROR] {}: {}".format(template.name, e))

    print()
    print("=" * 70)
    print("Scanned: {}  |  Fixed: {}".format(total, fixed))
    print("=" * 70)

    # Verify dashboard
    print()
    print("VERIFY dashboard.html:")
    dash = templates_dir / "core" / "dashboard.html"
    if dash.exists():
        content = dash.read_text(encoding='utf-8')
        for code, emoji in [
            ('128075', 'wave'), ('128176', 'money'), ('128202', 'chart'),
            ('129681', 'chair'), ('128203', 'clipboard'),
        ]:
            if '&#' + code + ';' in content:
                print("  OK: &#{}; ({})".format(code, emoji))

        # Check for bad entities
        bad = re.findall(r'&#(?:240|376|8216|8249|8217|8220|8221|8211|8212);', content)
        if bad:
            print("  WARNING: {} corrupted entities remain".format(len(bad)))
        else:
            print("  OK: No corrupted entities (240/376/8216/8249)")


if __name__ == "__main__":
    main()