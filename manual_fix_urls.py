from pathlib import Path

# Direct replacements
path = Path("core/urls.py")
content = path.read_text(encoding='utf-8')
original = content

REPLACEMENTS = [
    # (old, new, comment)
    ('inventory/<uuid:item_id>/edit/', 'inventory/<int:item_id>/edit/', 'InventoryItem edit'),
    ('inventory/<uuid:item_id>/tx/', 'inventory/<int:item_id>/tx/', 'InventoryItem tx'),
    ('menu/categories/<uuid:cat_id>/edit/', 'menu/categories/<int:cat_id>/edit/', 'MenuCategory edit'),
    ('menu/categories/<uuid:cat_id>/delete/', 'menu/categories/<int:cat_id>/delete/', 'MenuCategory delete'),
    ('purchase-orders/<uuid:po_id>/receive/', 'purchase-orders/<int:po_id>/receive/', 'PurchaseOrder receive'),
    ('expenses/<uuid:expense_id>/approve/', 'expenses/<int:expense_id>/approve/', 'Expense approve'),
    ('api/items/<uuid:item_id>/status/', 'api/items/<int:item_id>/status/', 'OrderItem status'),
    ('api/payment/status/<uuid:payment_id>/', 'api/payment/status/<int:payment_id>/', 'Payment status'),
]

print("=" * 70)
print("MANUAL URL FIX")
print("=" * 70)

for old, new, comment in REPLACEMENTS:
    if old in content:
        content = content.replace(old, new)
        print("[FIXED] {} ({})".format(comment, old.split('/')[1] if '/' in old else old))
    elif new in content:
        print("[SKIP]  {} (already fixed)".format(comment))
    else:
        print("[WARN]  {} - pattern haipatikani".format(comment))

if content != original:
    path.write_text(content, encoding='utf-8')
    print()
    print("urls.py imehifadhiwa")
else:
    print()
    print("Hakuna mabadiliko")