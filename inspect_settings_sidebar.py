from pathlib import Path

print("=" * 70)
print("SETTINGS.HTML – MISTARI 30 YA MWISHO")
print("=" * 70)
settings = Path("templates/core/customer_app/settings.html")
if settings.exists():
    lines = settings.read_text(encoding="utf-8").split("\n")
    for i, line in enumerate(lines[-40:], len(lines) - 39):
        print(f"{i:4}: {line}")

print("\n" + "=" * 70)
print("_SIDEBAR.HTML – MISTARI YOTE")
print("=" * 70)
sidebar = Path("templates/core/customer_app/_sidebar.html")
if sidebar.exists():
    lines = sidebar.read_text(encoding="utf-8").split("\n")
    for i, line in enumerate(lines, 1):
        print(f"{i:4}: {line}")