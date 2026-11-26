import os
from pathlib import Path

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
import django
django.setup()

from django.conf import settings

templates_dir = Path(settings.BASE_DIR) / "templates"
print("=" * 70)
print("CSRF TOKEN CHECK")
print("=" * 70)

missing = []
ok = 0

for html_file in templates_dir.rglob("*.html"):
    content = html_file.read_text(encoding="utf-8")
    post_forms = content.count('method="post"') + content.count("method='post'") + content.count("method=post")
    csrf_count = content.count("{% csrf_token %}")

    if post_forms > 0:
        rel = str(html_file.relative_to(templates_dir))
        if csrf_count >= post_forms:
            print(f"[OK]   {rel:<55} POST={post_forms} CSRF={csrf_count}")
            ok += 1
        else:
            print(f"[FAIL] {rel:<55} POST={post_forms} CSRF={csrf_count}  <-- MISSING")
            missing.append(rel)

print("=" * 70)
if not missing:
    print(f"PASS: Templates zote {ok} zina CSRF token sahihi")
else:
    print(f"FAIL: Templates {len(missing)} zinakosa CSRF:")
    for m in missing:
        print(f"   - {m}")
print("=" * 70)