"""
Fix URL patterns: replace <uuid:...> with <int:...> for models
that use BigAutoField (integer) as primary key.
"""
import re
from pathlib import Path

# Map: model name -> whether it uses UUID (True) or integer (False)
# Only includes models referenced in URL patterns
MODEL_PK_TYPE = {
    # UUID models
    "Order": "uuid",
    "RestaurantTable": "uuid",
    "MenuItem": "uuid",
    "Restaurant": "uuid",
    "Device": "uuid",
    "TableQrToken": "token",  # .token is UUID, not .id
    "CustomerSession": "token",
    # Integer models
    "InventoryItem": "int",
    "InventoryTransaction": "int",
    "MenuCategory": "int",
    "PurchaseOrder": "int",
    "Expense": "int",
    "OrderItem": "int",
    "Payment": "int",
    "Customer": "int",
    "Employee": "int",
    "Notification": "int",
    "AuditLog": "int",
    "Supplier": "int",
    "Recipe": "int",
    "RecipeIngredient": "int",
    "InventoryCategory": "int",
    "ExpenseCategory": "int",
    "KitchenStation": "int",
    "DiningArea": "int",
    "DiningSession": "uuid",
}

# URL name -> expected type (int or uuid)
# Based on which model the view queries
URL_ID_TYPE = {
    # Integer models
    "inventory_item_edit": "int",
    "inventory_transaction_create": "int",
    "menu_category_edit": "int",
    "menu_category_delete": "int",
    "purchase_order_receive": "int",
    "expense_approve": "int",
    "api_item_status_update": "int",
    "payment_status": "int",
    # UUID models (keep as uuid)
    "order_menu": "uuid",
    "order_add": "uuid",
    "order_cart": "uuid",
    "order_checkout": "uuid",
    "order_confirmation": "uuid",
    "order_track": "uuid",
    "order_receipt": "uuid",
    "kds_advance": "uuid",
    "confirm_cash": "uuid",
    "close_table": "uuid",
    "table_create": "uuid",
    "table_delete": "uuid",
    "menu_item_edit": "uuid",
    "menu_item_toggle": "uuid",
    "recipe_edit": "uuid",
    "device_edit": "uuid",
    "device_toggle": "uuid",
    "device_delete": "uuid",
    "device_print_qr": "uuid",
    "platform_restaurant_detail": "uuid",
    "platform_restaurant_action": "uuid",
    "public_menu": "uuid",
    "api_order_advance": "uuid",
    "api_call_waiter": "uuid",
    "payment_waiting": "uuid",
}


def fix_urls_file(path):
    content = path.read_text(encoding='utf-8')
    original = content
    changes = []

    # For each URL name that needs int, replace <uuid:param> with <int:param>
    for url_name, expected_type in URL_ID_TYPE.items():
        if expected_type != "int":
            continue

        # Find the line containing this URL name
        # Pattern: path("...", view, name="URL_NAME")
        # We look for <uuid:xxx> within that path and replace with <int:xxx>
        pattern = re.compile(
            r'(path\(\s*"[^"]*?)(<uuid:(\w+)>)([^"]*?,\s*[^,]+,\s*name="' + re.escape(url_name) + r'")',
            re.MULTILINE
        )
        match = pattern.search(content)
        if match:
            old_param = match.group(2)  # <uuid:item_id>
            new_param = '<int:' + match.group(3) + '>'  # <int:item_id>
            content = content.replace(match.group(0), match.group(1) + new_param + match.group(4))
            changes.append((url_name, old_param, new_param))

    # Also check for menu category URLs which might have been missed
    # These use path("menu/categories/<uuid:cat_id>/...")
    for url_name in ["menu_category_edit", "menu_category_delete"]:
        pattern = re.compile(
            r'(menu/categories/)(<uuid:(\w+)>)(/[^"]*?name="' + re.escape(url_name) + r'")',
            re.MULTILINE
        )
        match = pattern.search(content)
        if match and "<uuid:" in match.group(2):
            old_param = match.group(2)
            new_param = '<int:' + match.group(3) + '>'
            content = content.replace(match.group(0), match.group(1) + new_param + match.group(3 and 4))
            changes.append((url_name, old_param, new_param))

    if content != original:
        path.write_text(content, encoding='utf-8')
        return changes
    return []


def main():
    print("=" * 70)
    print("FIX URL PATTERNS: uuid -> int for integer-PK models")
    print("=" * 70)

    urls_path = Path("core/urls.py")
    if not urls_path.exists():
        print("ERROR: core/urls.py haipo")
        return

    changes = fix_urls_file(urls_path)

    if changes:
        print("Fixes applied:")
        for url_name, old, new in changes:
            print("  [FIXED] {}: {} -> {}".format(url_name, old, new))
    else:
        print("No changes made - checking manually...")

    # Verify: find any remaining <uuid:...> for inventory/category/purchase/expense
    content = urls_path.read_text(encoding='utf-8')
    remaining = []
    for line_num, line in enumerate(content.split('\n'), 1):
        if '<uuid:' in line:
            for keyword in ['inventory', 'menu_category', 'purchase-order', 'expense']:
                if keyword in line.lower():
                    remaining.append((line_num, line.strip()))

    if remaining:
        print("\nWARNING: Still using <uuid:...> for integer models:")
        for ln, line in remaining:
            print("  Line {}: {}".format(ln, line))
    else:
        print("\nVerification: All integer models now use <int:...>")

    # Also verify api/payment
    if 'payment/status/<uuid:' in content:
        print("WARNING: payment_status still uses <uuid:")

    print()
    print("=" * 70)


if __name__ == "__main__":
    main()