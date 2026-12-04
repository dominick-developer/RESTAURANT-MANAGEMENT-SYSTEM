from pathlib import Path
import re

p = Path("core/models.py")
c = p.read_text(encoding="utf-8")

# Ondoa blocks zote mbili kwa mpangilio wowote
# 1. CustomerAccountManager block
manager_pat = re.compile(
    r'class CustomerAccountManager\(BaseUserManager\):\n(?:    .*\n|\n)*',
    re.MULTILINE,
)
manager_match = manager_pat.search(c)
manager_block = manager_match.group(0) if manager_match else None

# 2. CustomerAccount block (hadi class inayofuata au EOF)
account_pat = re.compile(
    r'class CustomerAccount\(AbstractBaseUser\):\n(?:    .*\n|\n)*(?=\nclass |\Z)',
    re.MULTILINE,
)
account_match = account_pat.search(c)
account_block = account_match.group(0) if account_match else None

if not manager_block or not account_block:
    print("[ERR] Moja ya blocks haipo. Angalia file manually.")
    raise SystemExit(1)

# Ondoa zote mbili kwanza
c = manager_pat.sub("", c, count=1)
c = account_pat.sub("", c, count=1)

# Safisha newlines nyingi
c = re.sub(r'\n{4,}', '\n\n\n', c).rstrip() + "\n\n"

# Ongeza kwa mpangilio SAHIHI: Manager KWANZA, Model BAADAYE
proper = (
    "# ═══════════════════════════════════════════════════════════════\n"
    "# CUSTOMER ACCOUNT (Mteja — global across restaurants)\n"
    "# ═══════════════════════════════════════════════════════════════\n\n"
    + manager_block.strip() + "\n\n\n"
    + account_block.strip() + "\n"
)

c = c + proper
p.write_text(c, encoding="utf-8")
print("[OK] CustomerAccountManager imewekwa KABLA ya CustomerAccount")
