with open("templates/core/dashboard.html", "r", encoding="utf-8") as f:
    text = f.read()

# Tafuta "Karibu"
idx = text.find("Karibu")
if idx >= 0:
    print("Sample: {}".format(repr(text[idx:idx+40])))
    print()
    
    if "&#128075;" in text:
        print("OK: Karibu 👋 entity ipo sahihi")
    elif "&#240;&#376;" in text:
        print("ERROR: mojibake bado ipo")
    else:
        print("CHECK: angalia manually")

print()
print("Total entities in file:")
import re
entities = re.findall(r'&#(\d+);', text)
unique = sorted(set(int(e) for e in entities))
print("  Unique entity codes: {} total".format(len(unique)))
print("  First 10: {}".format(unique[:10]))