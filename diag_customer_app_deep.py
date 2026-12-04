from pathlib import Path

print("=" * 70)
print("CUSTOMER APP – DIAGNOSTIC YA KINA")
print("=" * 70)

# 1. Templates zote za customer_app
print("\n1. TEMPLATES: templates/core/customer_app/")
folder = Path("templates/core/customer_app")
if folder.exists():
    for f in sorted(folder.rglob("*")):
        if f.is_file():
            size = f.stat().st_size
            print(f"   {f.name:40} ({size:>6} bytes)")
else:
    print("   ❌ Folder haipo")

# 2. Views za customer_app (file kuu tu, sio .bak)
print("\n2. VIEWS: core/views_customer_app.py")
views_file = Path("core/views_customer_app.py")
if views_file.exists():
    content = views_file.read_text(encoding="utf-8")
    # Tafuta function definitions
    import re
    funcs = re.findall(r'^def (\w+)\(', content, re.MULTILINE)
    print(f"   Functions ({len(funcs)}):")
    for f in funcs:
        print(f"     - {f}()")
else:
    print("   ❌ Haipo")

# 3. URLs za customer_app
print("\n3. URLS: core/customer_app_urls.py")
urls_file = Path("core/customer_app_urls.py")
if urls_file.exists():
    content = urls_file.read_text(encoding="utf-8")
    import re
    # Tafuta path() calls
    paths = re.findall(r'path\(["\']([^"\']+)["\'][^)]*?name=["\']([^"\']+)["\']', content)
    print(f"   URLs ({len(paths)}):")
    for url, name in paths:
        print(f"     /{url:40} -> {name}")
else:
    print("   ❌ Haipo")

# 4. Tafuta 'settings' kwenye customer_app URLs
print("\n4. SETTINGS URL KWENYE CUSTOMER APP:")
if urls_file.exists():
    content = urls_file.read_text(encoding="utf-8")
    if "settings" in content.lower():
        print("   ✅ 'settings' imetajwa kwenye customer_app_urls.py")
        for line in content.split('\n'):
            if 'settings' in line.lower():
                print(f"     {line.strip()}")
    else:
        print("   ❌ 'settings' haitajwi kwenye customer_app_urls.py")

# 5. Tafuta 'settings' kwenye customer_app views
print("\n5. SETTINGS FUNCTION KWENYE customer_app VIEWS:")
if views_file.exists():
    content = views_file.read_text(encoding="utf-8")
    if "settings" in content.lower():
        print("   ✅ 'settings' imetajwa kwenye views_customer_app.py")
        for line in content.split('\n'):
            if 'def ' in line and 'settings' in line.lower():
                print(f"     {line.strip()}")
    else:
        print("   ❌ 'settings' haitajwi kwenye views_customer_app.py")

# 6. Logout function kwenye views_customer_app
print("\n6. LOGOUT FUNCTION KWENYE customer_app VIEWS:")
if views_file.exists():
    content = views_file.read_text(encoding="utf-8")
    if "logout" in content.lower():
        for line in content.split('\n'):
            if 'def ' in line and 'logout' in line.lower():
                print(f"   ✅ {line.strip()}")
    else:
        print("   ❌ Logout haipo kwenye views_customer_app.py")

# 7. Tafuta logout kwenye customer_app URLs
print("\n7. LOGOUT URL KWENYE customer_app:")
if urls_file.exists():
    content = urls_file.read_text(encoding="utf-8")
    if "logout" in content.lower():
        for line in content.split('\n'):
            if 'logout' in line.lower():
                print(f"   ✅ {line.strip()}")
    else:
        print("   ❌ Logout URL haipo kwenye customer_app_urls.py")

# 8. First 40 lines za dashboard (kama ipo)
print("\n8. DASHBOARD TEMPLATE:")
dash_candidates = [
    "templates/core/customer_app/dashboard.html",
    "templates/core/customer_app/home.html",
    "templates/core/customer_app/index.html",
    "templates/core/customer_app/base.html",
]
for c in dash_candidates:
    if Path(c).exists():
        print(f"   ✅ {c} ipo")
    else:
        print(f"   ❌ {c} haipo")