from pathlib import Path

path = Path("config/settings.py")
content = path.read_text(encoding="utf-8")

if "DashboardRedirectMiddleware" in content:
    print("[SKIP] Middleware tayari imeongezwa")
    exit(0)

import re
middleware_match = re.search(r'MIDDLEWARE\s*=\s*\[(.*?)\]', content, re.DOTALL)

if middleware_match:
    old_block = middleware_match.group(0)
    # Ongeza middleware mpya kabla ya closing ]
    new_block = old_block[:-1].rstrip() + ',\n    "core.middleware_dashboard.DashboardRedirectMiddleware",\n]'
    content = content.replace(old_block, new_block, 1)
    path.write_text(content, encoding="utf-8")
    print("[OK] DashboardRedirectMiddleware imeongezwa kwenye MIDDLEWARE")
    print()
    print("=== MIDDLEWARE MPYA ===")
    match = re.search(r'MIDDLEWARE\s*=\s*\[.*?\]', content, re.DOTALL)
    if match:
        print(match.group(0))
else:
    print("[ERROR] MIDDLEWARE list haipatikani")