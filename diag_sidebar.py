import os
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
import django
django.setup()

path = "templates/_sidebar.html"
with open(path, "rb") as f:
    raw = f.read()

print("=" * 60)
print(f"DIAGNOSTIC: {path}")
print("=" * 60)
print(f"File size: {len(raw)} bytes")
print(f"First 3 bytes (BOM check): {raw[:3].hex()}")

# Try decode as UTF-8
try:
    text = raw.decode("utf-8")
    print("UTF-8 decode: ✅ OK")
except UnicodeDecodeError as e:
    print(f"UTF-8 decode: ❌ FAILED – {e}")
    text = raw.decode("utf-8", errors="replace")

# Count emojis (non-ASCII chars)
non_ascii = [c for c in text if ord(c) > 127]
print(f"\nNon-ASCII chars: {len(non_ascii)}")
if non_ascii:
    print(f"Examples (should be real emojis):")
    for c in non_ascii[:10]:
        print(f"  '{c}' = U+{ord(c):04X}")

# Check for corruption indicators
corrupted = [c for c in text if 0x80 <= ord(c) <= 0xFF and ord(c) not in (0x0A, 0x0D, 0x09)]
if corrupted:
    print(f"\n⚠️  Suspicious bytes (Windows-1252 corruption): {len(corrupted)}")
    for c in corrupted[:5]:
        print(f"  '{c}' = U+{ord(c):04X}")

print("\n" + "=" * 60)