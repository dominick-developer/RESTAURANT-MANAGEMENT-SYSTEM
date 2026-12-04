from pathlib import Path

# (old, new)
REPLACEMENTS = [
    ("Mwenda Digital Services", "TanzaTech Solutions"),
    ("MDS Restaurant Manager", "TanzaTech Restaurant Manager"),
    ("MDS Restaurant", "TanzaTech Restaurant"),
    ("MDS Manager", "TanzaTech Manager"),
    ("MDS Platform", "TanzaTech Platform"),
    ("MDS Super Admin", "TanzaTech Super Admin"),
    # usiguse: "MDS Demo Restaurant" - ni demo data tu
]

templates_dir = Path("templates")
changed = []

for f in templates_dir.rglob("*.html"):
    try:
        content = f.read_text(encoding='utf-8')
        original = content
        for old, new in REPLACEMENTS:
            if old in content:
                content = content.replace(old, new)
        if content != original:
            f.write_text(content, encoding='utf-8')
            changed.append(str(f.relative_to(templates_dir)))
    except Exception as e:
        print(f"ERROR {f}: {e}")

print(f"Files changed: {len(changed)}")
for c in changed:
    print(f"  ✓ {c}")