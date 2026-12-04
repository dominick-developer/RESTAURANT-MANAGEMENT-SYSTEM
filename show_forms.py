from pathlib import Path

path = Path("core/forms.py")
lines = path.read_text(encoding='utf-8').split('\n')

print("=" * 70)
print("core/forms.py - Lines 45-75")
print("=" * 70)

for i in range(44, min(75, len(lines))):
    marker = " <<< ERROR" if i == 60 else ""
    print("{:3}: {}{}".format(i + 1, lines[i], marker))

print()
print("=" * 70)