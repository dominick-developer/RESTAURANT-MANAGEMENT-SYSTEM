from pathlib import Path

print("=" * 70)
print("DIAGNOSTIC: CustomerAccount migration")
print("=" * 70)

# 1. Kagua migration 0018
mig_path = Path("core/migrations/0018_alter_customeraccount_id.py")
if mig_path.exists():
    print("\n✅ Migration 0018 ipo:")
    print("-" * 70)
    print(mig_path.read_text(encoding="utf-8"))
    print("-" * 70)
else:
    print("\n❌ Migration 0018 haipo kwenye folder")
    # Tafuta migration yoyote inayohusisha CustomerAccount.id
    for m in Path("core/migrations").glob("*.py"):
        content = m.read_text(encoding="utf-8")
        if "customeraccount" in content.lower() and "uuid" in content.lower():
            print("\n⚠️  Migration nyingine inayohusisha CustomerAccount.id:")
            print(m.name)

# 2. Kagua model ya sasa
print("\n2. MODEL: CustomerAccount")
models = Path("core/models.py").read_text(encoding="utf-8")
idx = models.find("class CustomerAccount")
if idx >= 0:
    end = models.find("\nclass ", idx + 10)
    if end == -1:
        end = len(models)
    print(models[idx:end][:600])
else:
    print("Haipo")

# 3. Orodhesha migrations zote
print("\n3. MIGRATIONS ZOTE:")
for m in sorted(Path("core/migrations").glob("*.py")):
    print("   " + m.name)