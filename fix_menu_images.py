"""Fix broken menu image tags: add if guard + emoji fallback."""
import re
from pathlib import Path

# Pattern: <img src="{{ X.image.url }}" ...>
PAT_IMG = re.compile(
    r'<img\s+src="\{\{\s*(\w+)\.image\.url\s*\}\}"([^>]*)>',
    re.IGNORECASE,
)

FALLBACK = (
    '    <div class="menu-img-placeholder" style="width:100%;height:100%;'
    'display:flex;align-items:center;justify-content:center;'
    'font-size:2.5rem;background:linear-gradient(135deg,#fef3c7,#fde68a);'
    'border-radius:8px;">🍽️</div>'
)

def fix_template(path: Path) -> int:
    c = path.read_text(encoding="utf-8")
    orig = c
    changes = 0

    def repl(m):
        nonlocal changes
        var = m.group(1)
        attrs = m.group(2)
        changes += 1
        return (
            '{% if ' + var + '.image %}\n'
            '    <img src="{{ ' + var + '.image.url }}"' + attrs + '>\n'
            '{% else %}\n'
            + FALLBACK + '\n'
            '{% endif %}'
        )

    c = PAT_IMG.sub(repl, c)
    if c != orig:
        path.write_text(c, encoding="utf-8")
    return changes

print("=" * 60)
print("MENU IMAGE FIXER")
print("=" * 60)

total = 0
for f in sorted(Path("templates").rglob("*.html")):
    n = fix_template(f)
    if n:
        print(f"[FIXED] {f.relative_to('templates')} ({n} img tags)")
        total += n

print(f"\nTotal img tags fixed: {total}")
if total:
    print("\nNext: git add -A && git commit -m 'Fix broken menu images' && git push")
else:
    msg = "Hakuna pattern ya img src image.url - paste template output hapa"
    print(msg)
