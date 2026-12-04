from pathlib import Path

# Fix BOM in all Python files
fixed = []
for path in Path(".").rglob("*.py"):
    if "backups" in str(path) or ".venv" in str(path):
        continue
    try:
        content = path.read_text(encoding='utf-8-sig')  # utf-8-sig strips BOM
        if content.startswith('\ufeff'):
            content = content.lstrip('\ufeff')
        # Write as pure UTF-8 (no BOM)
        with open(path, 'w', encoding='utf-8', newline='') as f:
            f.write(content)
        # Check if original had BOM
        raw = path.read_bytes()
        if raw.startswith(b'\xef\xbb\xbf'):
            print(f"[STILL BOM] {path}")
        else:
            # Only report if we actually changed something
            pass
    except Exception as e:
        print(f"[ERROR] {path}: {e}")

# Specifically verify urls.py
urls = Path("core/urls.py")
raw = urls.read_bytes()
if raw.startswith(b'\xef\xbb\xbf'):
    print("❌ urls.py still has BOM")
else:
    print("✅ urls.py: No BOM")

# Verify all key files
for name in ["core/urls.py", "core/models.py", "core/views.py", "config/settings.py"]:
    p = Path(name)
    if p.exists():
        raw = p.read_bytes()
        has_bom = raw.startswith(b'\xef\xbb\xbf')
        status = "❌ BOM" if has_bom else "✅ Clean"
        print(f"{status}: {name}")