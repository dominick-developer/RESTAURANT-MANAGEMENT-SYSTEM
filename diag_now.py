from pathlib import Path

# Kagua bytes halisi
path = Path("templates/core/dashboard.html")
raw = path.read_bytes()
text = raw.decode('utf-8')

idx = text.find("Karibu")
if idx >= 0:
    chunk = text[idx:idx+30]
    print("Sample: {!r}".format(chunk))
    print()
    if "ðŸ" in chunk:
        print("STATUS: MOJIBAKE (double-encoded)")
        print("  Fix: reverse + convert to HTML entities")
    elif "&#" in chunk and "128" in chunk:
        print("STATUS: Already HTML entities")
    else:
        print("STATUS: Check manually")