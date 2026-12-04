from pathlib import Path
p = Path("core/models.py")
c = p.read_text(encoding="utf-8")

# 1. Ongeza username field + make phone nullable
old_phone = '    phone = models.CharField(max_length=20, unique=True)\n    email = models.EmailField(blank=True)\n    full_name = models.CharField(max_length=150)'
new_phone = '''    username = models.CharField(max_length=150, unique=True, null=True, blank=True, db_index=True)
    phone = models.CharField(max_length=20, unique=True, blank=True, null=True, db_index=True)
    email = models.EmailField(blank=True)
    full_name = models.CharField(max_length=150)'''

if "username = models.CharField(max_length=150, unique=True" not in c and old_phone in c:
    c = c.replace(old_phone, new_phone, 1)
    print("[OK] username field added to CustomerAccount")
else:
    print("[SKIP] username already exists or pattern not matched")

# 2. Change USERNAME_FIELD
if '    USERNAME_FIELD = "phone"' in c:
    c = c.replace('    USERNAME_FIELD = "phone"', '    USERNAME_FIELD = "username"', 1)
    print("[OK] USERNAME_FIELD changed to 'username'")
else:
    print("[SKIP] USERNAME_FIELD already updated")

p.write_text(c, encoding="utf-8")
