"""
Universal emoji fixer:
- Scans ALL .html templates
- Converts ANY non-ASCII char to HTML entity (&#NNNN;)
- Skips <script> and <style> blocks (they need raw text)
- Verifies zero non-ASCII remains
"""
import re
from pathlib import Path

SCRIPT_STYLE = re.compile(r'<script\b[^>]*>.*?</script>|<style\b[^>]*>.*?</style>', re.DOTALL | re.IGNORECASE)


def convert_chunk(chunk):
    """Convert non-ASCII chars in a text chunk to HTML entities."""
    return ''.join(f'&#{ord(c)};' if ord(c) > 127 else c for c in chunk)


def convert_to_entities(text):
    """Convert all non-ASCII text outside script/style blocks."""
    result = []
    last_end = 0
    for match in SCRIPT_STYLE.finditer(text):
        # Convert text before this script/style block
        result.append(convert_chunk(text[last_end:match.start()]))
        # Keep script/style block as-is
        result.append(match.group(0))
        last_end = match.end()
    # Convert trailing chunk
    result.append(convert_chunk(text[last_end:]))
    return ''.join(result)


def main():
    template_dir = Path("templates")
    if not template_dir.exists():
        print("ERROR: templates/ folder haipo!")
        return

    print("=" * 70)
    print("EMOJI FIXER – Convert non-ASCII to HTML entities")
    print("=" * 70)

    files_total = 0
    files_fixed = 0
    total_chars = 0

    for template in sorted(template_dir.rglob("*.html")):
        files_total += 1
        rel = template.relative_to(template_dir)
        content = template.read_text(encoding="utf-8")

        non_ascii_count = sum(1 for c in content if ord(c) > 127)
        if non_ascii_count == 0:
            print(f"[OK]    {rel}")
            continue

        new_content = convert_to_entities(content)
        template.write_text(new_content, encoding="utf-8")
        files_fixed += 1
        total_chars += non_ascii_count
        print(f"[FIXED] {rel}  ({non_ascii_count} chars → entities)")

    print()
    print("=" * 70)
    print(f"Files scanned:  {files_total}")
    print(f"Files fixed:    {files_fixed}")
    print(f"Chars converted: {total_chars}")
    print("=" * 70)

    # ─── VERIFICATION ───
    print("\nVERIFYING (hakuna non-ASCII inapaswa kubaki)...")
    bad = []
    for template in template_dir.rglob("*.html"):
        content = template.read_text(encoding="utf-8")
        # Only check text outside script/style (since we skip those)
        cleaned = SCRIPT_STYLE.sub('', content)
        non_ascii = [c for c in cleaned if ord(c) > 127]
        if non_ascii:
            bad.append((template.relative_to(template_dir), len(non_ascii)))

    if not bad:
        print("✅ ALL CLEAN – hakuna emojis zilizovunjika kwenye HTML content")
    else:
        print(f"⚠️  Files {len(bad)} bado zina non-ASCII:")
        for path, count in bad:
            print(f"   {path}: {count} chars")


if __name__ == "__main__":
    main()