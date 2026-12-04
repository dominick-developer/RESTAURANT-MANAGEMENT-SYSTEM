from pathlib import Path

path = Path("core/urls.py")
content = path.read_text(encoding="utf-8")

print("=" * 70)
print("URLS.PY DIAGNOSTIC")
print("=" * 70)

# Check imports
print("\n1. IMPORTS:")
if "from . import landing_views" in content:
    print("   ✅ landing_views import ipo")
else:
    print("   ❌ landing_views import HAIPO")

# Check URL patterns
print("\n2. URL PATTERNS:")
checks = [
    ("request_installation", "Request Installation"),
    ("landing_page", "Landing Page"),
    ("request_demo", "Demo Request"),
    ("admin_installation_requests", "Admin Requests"),
]
for key, label in checks:
    if "landing_views." + key in content or "name=\"" + key + "\"" in content:
        print("   ✅ " + label)
    else:
        print("   ❌ " + label + " – HAIPO")

# Show last 20 lines
print("\n3. MWISHO WA URLS.PY (mistari 20 ya mwisho):")
print("-" * 70)
lines = content.split('\n')
for i, line in enumerate(lines[-20:], len(lines) - 19):
    print("{:3}: {}".format(i, line))
print("-" * 70)

# Find urlpatterns closing
print("\n4. URLPATTERNS STRUCTURE:")
idx = content.find("urlpatterns = [")
if idx >= 0:
    print("   urlpatterns inaanza line " + str(content[:idx].count('\n') + 1))
    # Find matching ]
    bracket_count = 0
    in_string = False
    string_char = None
    pos = idx + len("urlpatterns = ")
    for i in range(pos, len(content)):
        c = content[i]
        if not in_string:
            if c == ']':
                bracket_count -= 1
                if bracket_count == 0:
                    line_num = content[:i].count('\n') + 1
                    print("   urlpatterns inaisha line " + str(line_num) + " (pos " + str(i) + ")")
                    break
            elif c == '[':
                bracket_count += 1
            elif c in ('"', "'"):
                in_string = True
                string_char = c
        else:
            if c == string_char and content[i-1] != '\\':
                in_string = False