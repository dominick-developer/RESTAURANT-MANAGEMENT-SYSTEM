with open("templates/core/dashboard.html", "rb") as f:
    raw = f.read()

print("File size: {} bytes".format(len(raw)))

# Jaribu decode kama ASCII
try:
    raw.decode('ascii')
    print("✅ File is pure ASCII - cannot be corrupted again")
except UnicodeDecodeError:
    print("⚠️  File has non-ASCII - fix incomplete")

# Angalia emoji entities
text = raw.decode('ascii', errors='ignore')
print()
print("Emoji entities found:")
for code in ['128075', '128176', '128202', '129681', '128203']:
    if '&#' + code + ';' in text:
        print("  ✅ &#{}; present".format(code))

# Angalia mojibake
print()
print("Mojibake check:")
if 'ðŸ' in text:
    print("  ❌ Still has mojibake")
else:
    print("  ✅ No mojibake")