import os
import django
from decimal import Decimal

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
django.setup()

from core.models import (
    User, Restaurant, RestaurantSettings, Employee,
    DiningArea, RestaurantTable, TableQrToken,
    MenuCategory, MenuItem, MenuItemVariant, KitchenStation,
)


def run():
    print("🌱 Inaanza seeding...")

    if User.objects.filter(email="admin@mds.co.tz").exists():
        print("⚠️  Data ipo tayari – seed imerukwa.")
        return

    User.objects.create_superuser(
        email="admin@mds.co.tz", password="Password123!",
        full_name="Platform Admin",
    )

    restaurant = Restaurant.objects.create(
        name="MDS Demo Restaurant",
        category="RESTAURANT",
        description="Mkahawa wa majaribio",
        address="Ali Hassan Mwinyi Rd",
        region="Dar es Salaam",
        district="Kinondoni",
        phone="+255700000000",
        email="demo@mds.co.tz",
    )
    RestaurantSettings.objects.create(restaurant=restaurant)

    staff = [
        ("owner@demo.com",   "Owner Demo",   "OWNER"),
        ("manager@demo.com", "Manager Demo", "MANAGER"),
        ("waiter@demo.com",  "Waiter Demo",  "WAITER"),
        ("chef@demo.com",    "Chef Demo",    "CHEF"),
        ("cashier@demo.com", "Cashier Demo", "CASHIER"),
    ]
    for email, name, role in staff:
        user = User.objects.create_user(email=email, password="Password123!", full_name=name)
        Employee.objects.create(user=user, restaurant=restaurant, role=role)

    main_kitchen = KitchenStation.objects.create(restaurant=restaurant, name="Main Kitchen")
    beverages = KitchenStation.objects.create(restaurant=restaurant, name="Beverages")

    main_area = DiningArea.objects.create(restaurant=restaurant, name="Main Dining")
    outdoor = DiningArea.objects.create(restaurant=restaurant, name="Outdoor")
    tables = [
        (main_area, "Table 01", 4), (main_area, "Table 02", 4),
        (main_area, "Table 03", 2), (main_area, "Table 04", 6),
        (outdoor, "Table 05", 4), (outdoor, "Table 06", 4),
    ]
    for area, label, cap in tables:
        table = RestaurantTable.objects.create(restaurant=restaurant, area=area, label=label, capacity=cap)
        TableQrToken.objects.create(table=table)

    breakfast = MenuCategory.objects.create(restaurant=restaurant, name_en="Breakfast", name_sw="Kiamsha kinywa", sort_order=1)
    mains = MenuCategory.objects.create(restaurant=restaurant, name_en="Main Dishes", name_sw="Vyakula vikuu", sort_order=2)
    drinks = MenuCategory.objects.create(restaurant=restaurant, name_en="Beverages", name_sw="Vinywaji", sort_order=3)

    MenuItem.objects.create(
        restaurant=restaurant, category=breakfast,
        name_en="Chapati & Beans", name_sw="Chapati na Maharage",
        price=Decimal("3000"), prep_minutes=10, station=main_kitchen,
    )
    chicken_rice = MenuItem.objects.create(
        restaurant=restaurant, category=mains,
        name_en="Chicken & Rice", name_sw="Kuku na Wali",
        price=Decimal("8000"), prep_minutes=20, station=main_kitchen,
    )
    MenuItemVariant.objects.create(item=chicken_rice, name="Small", price_delta=Decimal("0"))
    MenuItemVariant.objects.create(item=chicken_rice, name="Medium", price_delta=Decimal("1500"))
    MenuItemVariant.objects.create(item=chicken_rice, name="Large", price_delta=Decimal("3000"))

    MenuItem.objects.create(
        restaurant=restaurant, category=mains,
        name_en="Ugali & Fish", name_sw="Ugali na Samaki",
        price=Decimal("7000"), prep_minutes=15, station=main_kitchen,
    )
    MenuItem.objects.create(
        restaurant=restaurant, category=drinks,
        name_en="Fresh Juice", name_sw="Juice ya Matunda",
        price=Decimal("2500"), prep_minutes=5, station=beverages,
    )
    MenuItem.objects.create(
        restaurant=restaurant, category=drinks,
        name_en="Coffee", name_sw="Kahawa",
        price=Decimal("2000"), prep_minutes=5, station=beverages,
    )

    print("✅ Seeding imekamilika!")
    print("─" * 40)
    print("admin@mds.co.tz    / Password123!  (Django admin)")
    print("owner@demo.com     / Password123!  (owner)")
    print("waiter@demo.com    / Password123!  (waiter)")
    print("chef@demo.com      / Password123!  (chef)")
    print("cashier@demo.com   / Password123!  (cashier)")


if __name__ == "__main__":
    run()