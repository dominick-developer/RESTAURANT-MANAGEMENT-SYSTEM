from pathlib import Path

print("=" * 70)
print("CUSTOMER_APP_URLS.PY – MISTARI 15 YA MWANZO")
print("=" * 70)
path = Path("core/customer_app_urls.py")
if path.exists():
    lines = path.read_text(encoding="utf-8").split("\n")
    for i, line in enumerate(lines[:15], 1):
        print(f"{i:3}: {line}")
    print("\n... (mistari mingine) ...\n")
    print("=" * 70)
    print("MISTARI 15 YA MWISHO")
    print("=" * 70)
    for i, line in enumerate(lines[-15:], len(lines) - 14):
        print(f"{i:3}: {line}")
else:
    print("❌ File haipo")