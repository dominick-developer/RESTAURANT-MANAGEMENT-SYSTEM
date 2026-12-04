from pathlib import Path

path = Path("core/models.py")
content = path.read_text(encoding="utf-8")

# Find User class and add fields after is_platform_admin
old_line = '    is_platform_admin = models.BooleanField(default=False)'

new_lines = '''    is_platform_admin = models.BooleanField(default=False)

    # TanzaTech Terms & Privacy acceptance
    terms_accepted_at = models.DateTimeField(null=True, blank=True)
    terms_version = models.CharField(max_length=20, default="")'''

if "terms_accepted_at" not in content:
    if old_line in content:
        content = content.replace(old_line, new_lines, 1)
        path.write_text(content, encoding='utf-8')
        print("[OK] User model imesasishwa (terms_accepted_at, terms_version)")
    else:
        print("[WARN] 'is_platform_admin' haipatikani - angalia models.py manually")
else:
    print("[SKIP] Fields tayari zipo")