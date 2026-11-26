import os
import django
from decimal import Decimal

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
django.setup()

from core.models import (
    Restaurant, InventoryCategory, InventoryItem, Recipe, RecipeIngredient,
    MenuItem, Supplier, ExpenseCategory,
)


def run():
    print("🌱 Seed ya Phase C...")
    restaurant = Restaurant.objects.first()
    if not restaurant:
        print("⚠️  Hakuna restaurant. Run seed ya awali kwanza.")
        return

    if InventoryItem.objects.filter(restaurant=restaurant).exists():
        print("⚠️  Inventory tayari ipo. Seed imerukwa.")
        return

    # Categories
    cat_meat = InventoryCategory.objects.create(restaurant=restaurant, name="Nyama")
    cat_grain = InventoryCategory.objects.create(restaurant=restaurant, name="Nafaka")
    cat_oil = InventoryCategory.objects.create(restaurant=restaurant, name="Mafuta")
    cat_drinks = InventoryCategory.objects.create(restaurant=restaurant, name="Vinywaji")

    # Items
    chicken = InventoryItem.objects.create(restaurant=restaurant, category=cat_meat, name="Kuku", unit="g", current_stock=Decimal("5000"), reorder_level=Decimal("1000"), unit_cost=Decimal("8"))
    rice = InventoryItem.objects.create(restaurant=restaurant, category=cat_grain, name="Mchele", unit="g", current_stock=Decimal("10000"), reorder_level=Decimal("2000"), unit_cost=Decimal("2"))
    oil = InventoryItem.objects.create(restaurant=restaurant, category=cat_oil, name="Mafuta ya Kupikia", unit="ml", current_stock=Decimal("3000"), reorder_level=Decimal("500"), unit_cost=Decimal("5"))
    juice_orange = InventoryItem.objects.create(restaurant=restaurant, category=cat_drinks, name="Juice ya Chungwa", unit="ml", current_stock=Decimal("5000"), reorder_level=Decimal("1000"), unit_cost=Decimal("2"))
    coffee_beans = InventoryItem.objects.create(restaurant=restaurant, category=cat_drinks, name="Kahawa (Maharage)", unit="g", current_stock=Decimal("1000"), reorder_level=Decimal("200"), unit_cost=Decimal("30"))

    # Recipe kwa Chicken & Rice (kama ipo)
    chicken_rice = MenuItem.objects.filter(restaurant=restaurant, name_en__icontains="Chicken").first()
    if chicken_rice:
        recipe, _ = Recipe.objects.get_or_create(menu_item=chicken_rice)
        RecipeIngredient.objects.create(recipe=recipe, inventory_item=chicken, quantity=Decimal("250"))
        RecipeIngredient.objects.create(recipe=recipe, inventory_item=rice, quantity=Decimal("200"))
        RecipeIngredient.objects.create(recipe=recipe, inventory_item=oil, quantity=Decimal("20"))
        print(f"✅ Recipe imeundwa kwa: {chicken_rice.name_en}")

    # Suppliers
    Supplier.objects.create(restaurant=restaurant, name="Mama Lishe Supplies", contact_person="Asha", phone="+255712000001", payment_terms="Cash on delivery")
    Supplier.objects.create(restaurant=restaurant, name="Kilimanjaro Meat Co.", contact_person="Joseph", phone="+255712000002", payment_terms="Net 7")

    # Expense categories
    for name in ["Umeme", "Maji", "Kodi ya Nyumba", "Mishahara", "Usafiri", "Matengenezo", "Internet"]:
        ExpenseCategory.objects.create(restaurant=restaurant, name=name)

    print("✅ Phase C seed imekamilika!")
    print(f"   - Stock items: {InventoryItem.objects.filter(restaurant=restaurant).count()}")
    print(f"   - Suppliers: {Supplier.objects.filter(restaurant=restaurant).count()}")
    print(f"   - Expense categories: {ExpenseCategory.objects.filter(restaurant=restaurant).count()}")


if __name__ == "__main__":
    run()