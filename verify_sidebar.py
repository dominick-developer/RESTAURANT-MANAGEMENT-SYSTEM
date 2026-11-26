path = "templates/_sidebar.html"
with open(path, "rb") as f:
    raw = f.read()

text = raw.decode("utf-8")

# Should have NO non-ASCII chars now
non_ascii = [c for c in text if ord(c) > 127]
print(f"File size: {len(raw)} bytes")
print(f"Non-ASCII chars: {len(non_ascii)}")

if len(non_ascii) == 0:
    print("✅ PERFECT: File ni pure ASCII - hakuna corruption")
else:
    print(f"⚠️  Kuna chars {len(non_ascii)} zisizo ASCII:")
    for c in non_ascii[:10]:
        print(f"   '{c}' U+{ord(c):04X}")

# Count HTML entities
import re
entities = re.findall(r'&#\d+;', text)
print(f"\nHTML entities zilizopatikana: {len(entities)}")
print(f"Mfano: {entities[:8]}")

# Verify no garbage
if "&#" in text and len(non_ascii) == 0:
    print("\n✅ TEMPLATE IKO SAHIHI - emojis zitaonekana vizuri")