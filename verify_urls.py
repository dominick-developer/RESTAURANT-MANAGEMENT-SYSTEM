from pathlib import Path
import re

path = Path("core/urls.py")
content = path.read_text(encoding='utf-8')

# Check for remaining issues
print("=" * 70)
print("URL VERIFICATION")
print("=" * 70)

# Find all UUID patterns
uuid_patterns = re.findall(r'<uuid:(\w+)>', content)
print("\nUUID parameters (should only be for UUID models):")
for param in sorted(set(uuid_patterns)):
    # Find the line
    for line in content.split('\n'):
        if '<uuid:' + param + '>' in line:
            print("  <uuid:{}>  -  {}".format(param, line.strip()[:80]))
            break

# Find all int patterns
int_patterns = re.findall(r'<int:(\w+)>', content)
print("\nInt parameters (should be for integer models):")
for param in sorted(set(int_patterns)):
    for line in content.split('\n'):
        if '<int:' + param + '>' in line:
            print("  <int:{}>  -  {}".format(param, line.strip()[:80]))
            break

print()
print("=" * 70)