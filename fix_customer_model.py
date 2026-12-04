from pathlib import Path
import re

path = Path("core/models.py")
content = path.read_text(encoding="utf-8")

# Find CustomerAccount class
pattern = r'(class CustomerAccount\(models\.Model\):)(.*?)(?=\nclass |\Z)'
match = re.search(pattern, content, re.DOTALL)

if not match:
    print("[ERROR] CustomerAccount class haipo!")
    exit(1)

block = match.group(0)
print("[BEFORE] CustomerAccount block (mistari 15 ya kwanza):")
for i, line in enumerate(block.split('\n')[:15], 1):
    print(f"  {i:2}: {line}")

# Look for "id = models.UUIDField(...)" and remove it
# BigAutoField ni default, hivyo kuondoa UUIDField kunatosha
new_block = re.sub(
    r'\n    id = models\.UUIDField\([^\n]+\)\n(?:    [^\n]*\n)*?(?=    [a-z_]+ =)',
    '\n',
    block,
    count=1
)

# Also try simpler pattern if above doesn't match
if new_block == block:
    new_block = re.sub(
        r'\n    id = models\.UUIDField\([^\n]*\)\n',
        '\n',
        block,
        count=1
    )

if new_block != block:
    content = content.replace(block, new_block, 1)
    path.write_text(content, encoding="utf-8")
    print("\n[OK] CustomerAccount.id imeondolewa - sasa ni BigAutoField (default)")
    print("\n[AFTER] CustomerAccount block:")
    after_idx = content.find("class CustomerAccount")
    after_end = content.find("\nclass ", after_idx + 10)
    if after_end == -1:
        after_end = len(content)
    for i, line in enumerate(content[after_idx:after_end].split('\n')[:15], 1):
        print(f"  {i:2}: {line}")
else:
    print("\n[SKIP] Hakuna 'id = UUIDField' iliyopatikana - angalia kwa mkono")
    print("  Tafuta line yenye 'class CustomerAccount' na angalia mistari 3-4 ijayo")