from pathlib import Path
import re

path = Path("core/views_customer_auth.py")
content = path.read_text(encoding="utf-8")

# Tafuta customer_logout function
match = re.search(r'(@\w+\n)*(?:@\w+\([^)]*\)\n)*def customer_logout\([^)]*\):.*?(?=\n(?:@|def |\Z))', content, re.DOTALL)
if match:
    print("=" * 70)
    print("CUSTOMER_LOGOUT VIEW")
    print("=" * 70)
    print(match.group(0))
else:
    print("❌ customer_logout function haipatikani kwa regex")
    # Try simpler
    idx = content.find("def customer_logout")
    if idx >= 0:
        end = content.find("\ndef ", idx + 10)
        if end == -1:
            end = len(content)
        print(content[idx:end])

print("\n" + "=" * 70)
print("CUSTOMER LOGOUT URL – KAMA IPO KWENYE URLS")
print("=" * 70)
for url_file in ["core/customer_urls.py", "core/customer_app_urls.py"]:
    if Path(url_file).exists():
        url_content = Path(url_file).read_text(encoding="utf-8")
        if "customer_logout" in url_content or "logout" in url_content.lower():
            for line in url_content.split("\n"):
                if "logout" in line.lower():
                    print(f"{url_file}:")
                    print(f"  {line.strip()}")