"""Seed demo data for demonstration. Idempotent (get_or_create)."""
from decimal import Decimal
import urllib.request
from django.core.files.base import ContentFile
from django.core.management.base import BaseCommand
from django.db import transaction
from core.models import (
    User, Restaurant, RestaurantSettings, Employee, DiningArea, RestaurantTable,
    TableQrToken, MenuCategory, MenuItem, KitchenStation,
    InventoryCategory, InventoryItem, Supplier, ExpenseCategory,
)


IMAGE_URLS = {
    "Ugali Maharage": "https://images.unsplash.com/photo-1512058564366-18510be2db19?w=800",
    "Ugali Nyama": "https://images.unsplash.com/photo-1544025162-811114215b2e?w=800",
    "Ugali Samaki": "https://images.unsplash.com/photo-1519708227418-c8fd9a32b7a2?w=800",
    "Wali Maharage": "https://images.unsplash.com/photo-1512058564366-18510be2db19?w=800",
    "Wali Nyama": "https://images.unsplash.com/photo-1546069901-ba9599a7e63c?w=800",
    "Pilau ya Kuku": "https://images.unsplash.com/photo-1563379926898-05f4575a45d8?w=800",
    "Biryani ya Nyama": "https://images.unsplash.com/photo-1563379926898-05f4575a45d8?w=800",
    "Chips Mayai": "https://images.unsplash.com/photo-1573080496219-bb080dd4f877?w=800",
    "Chips Plain": "https://images.unsplash.com/photo-1573080496219-bb080dd4f877?w=800",
    "Chips Kuku": "https://images.unsplash.com/photo-1573080496219-bb080dd4f877?w=800",
    "Kuku Kwa Kupaka": "https://images.unsplash.com/photo-1598515214211-89d3c73ae83b?w=800",
    "Nyama Choma (1/2kg)": "https://images.unsplash.com/photo-1544025162-811114215b2e?w=800",
    "Mishkaki wa Ng'ombe": "https://images.unsplash.com/photo-1555939594-58d7cb561ad1?w=800",
    "Mishkaki wa Kuku": "https://images.unsplash.com/photo-1555939594-58d7cb561ad1?w=800",
    "Samosas (3pcs)": "https://images.unsplash.com/photo-1601050690597-df0568f70950?w=800",
    "Coca Cola 500ml": "https://images.unsplash.com/photo-1622483767028-3f66f32aef97?w=800",
    "Fanta 500ml": "https://images.unsplash.com/photo-1622483767028-3f66f32aef97?w=800",
    "Juice ya Embe": "https://images.unsplash.com/photo-1600271886742-f049cd451bba?w=800",
    "Juice ya Machungwa": "https://images.unsplash.com/photo-1600271886742-f049cd451bba?w=800",
}

DEMO_PASSWORD = "KukuWali2026!"


class Command(BaseCommand):
    help = "Seed demo data: restaurant, 8 staff users, menu, tables, inventory."

    def handle(self, *args, **opts):
        with transaction.atomic():
            r = self._restaurant()
            self._employees(r)
            self._areas_and_tables(r)
            self._stations(r)
            self._menu(r)
            self._inventory(r)
            self._suppliers(r)
            self._expense_categories(r)

        self.stdout.write(self.style.SUCCESS("\nDemo data ready."))
        self.stdout.write(f"Password for ALL demo users: {DEMO_PASSWORD}\n")
        self.stdout.write("Login accounts:")
        for e in Employee.objects.filter(restaurant=r).select_related("user"):
            self.stdout.write(f"  {e.role:15s} {e.user.email}")

    def _restaurant(self):
        r, _ = Restaurant.objects.get_or_create(
            name="MDS Demo Restaurant",
            defaults=dict(
                category="RESTAURANT",
                address="123 Samora Avenue",
                region="Dar es Salaam",
                district="Ilala",
                phone="+255700000000",
                email="demo@mds.co.tz",
                currency="TZS",
            ),
        )
        return r

    def _employees(self, r):
        staff = [
            ("OWNER", "owner@demo.com", "Mwl. Owner"),
            ("MANAGER", "manager@demo.com", "Juma Manager"),
            ("WAITER", "waiter@demo.com", "Asha Waiter"),
            ("CHEF", "chef@demo.com", "Rashid Chef"),
            ("CASHIER", "cashier@demo.com", "Neema Cashier"),
            ("STOREKEEPER", "store@demo.com", "Baraka Storekeeper"),
            ("ACCOUNTANT", "accountant@demo.com", "Halima Accountant"),
            ("RECEPTIONIST", "reception@demo.com", "Tumaini Reception"),
        ]
        for role, email, full_name in staff:
            is_owner = role == "OWNER"
            user, created = User.objects.get_or_create(
                email=email,
                defaults=dict(
                    full_name=full_name,
                    is_active=True,
                    is_staff=is_owner,
                    is_superuser=is_owner,
                    is_platform_admin=is_owner,
                ),
            )
            if created:
                user.set_password(DEMO_PASSWORD)
                user.save()
            Employee.objects.get_or_create(
                user=user,
                defaults=dict(restaurant=r, role=role, status="ACTIVE"),
            )

    def _areas_and_tables(self, r):
        area, _ = DiningArea.objects.get_or_create(restaurant=r, name="Main Hall")
        vip, _ = DiningArea.objects.get_or_create(restaurant=r, name="VIP Section")

        # Safisha meza za awali (T1-T6, VIP1-VIP2) zisizo na sessions
        LEGACY = ["T1", "T2", "T3", "T4", "T5", "T6", "VIP1", "VIP2"]
        for label in LEGACY:
            t = RestaurantTable.objects.filter(restaurant=r, label=label).first()
            if t and not t.sessions.exists():
                t.delete()

        # Meza 30: T01-T20 Main Hall, V01-V10 VIP
        tables = []
        for i in range(1, 21):
            cap = 4 if i <= 10 else (6 if i <= 15 else 8)
            tables.append((f"T{i:02d}", cap, area))
        for i in range(1, 11):
            tables.append((f"V{i:02d}", 8, vip))

        for label, cap, ar in tables:
            t, _ = RestaurantTable.objects.get_or_create(
                restaurant=r, label=label,
                defaults=dict(area=ar, capacity=cap, status="AVAILABLE"),
            )
            TableQrToken.objects.get_or_create(table=t)

    def _stations(self, r):
        for name in ["Hot Kitchen", "Cold Kitchen", "Grill", "Bar"]:
            KitchenStation.objects.get_or_create(restaurant=r, name=name)

    def _menu(self, r):
        station = {s.name: s for s in KitchenStation.objects.filter(restaurant=r)}
        hot, grill, bar = station["Hot Kitchen"], station["Grill"], station["Bar"]

        menu = {
            "Vitafunio": [
                ("Chips Mayai", 3500, grill, 10),
                ("Chips Kuku", 8000, grill, 15),
                ("Mishkaki wa Ng'ombe", 2000, grill, 10),
                ("Mishkaki wa Kuku", 2500, grill, 10),
                ("Samosas (3pcs)", 2000, hot, 8),
                ("Kachori (3pcs)", 1500, hot, 8),
            ],
            "Vyakula Vikuu": [
                ("Wali Maharage", 3000, hot, 10),
                ("Wali Nyama", 6000, hot, 15),
                ("Ugali Nyama", 5500, hot, 15),
                ("Ugali Samaki", 7000, hot, 20),
                ("Pilau ya Kuku", 8500, hot, 25),
                ("Biryani ya Nyama", 9000, hot, 25),
                ("Chips Plain", 2500, hot, 10),
                ("Kuku Kwa Kupaka", 12000, grill, 30),
                ("Nyama Choma (1/2kg)", 15000, grill, 30),
            ],
            "Vinywaji": [
                ("Coca Cola 500ml", 1500, bar, 1),
                ("Fanta 500ml", 1500, bar, 1),
                ("Sprite 500ml", 1500, bar, 1),
                ("Maji ya Baridi 500ml", 1000, bar, 1),
                ("Juice ya Embe", 3000, bar, 5),
                ("Juice ya Machungwa", 3000, bar, 5),
                ("Kahawa", 2000, bar, 5),
                ("Chai ya Maziwa", 1500, bar, 5),
                ("Kilimanjaro Beer", 4000, bar, 1),
                ("Serengeti Beer", 4000, bar, 1),
            ],
            "Vitindamlo": [
                ("Ice Cream Vanilla", 3000, hot, 5),
                ("Keki ya Chokoleti", 4000, hot, 5),
                ("Fruit Salad", 3500, hot, 10),
            ],
        }
        order = 0
        for cat_name, items in menu.items():
            order += 1
            cat, _ = MenuCategory.objects.get_or_create(
                restaurant=r, name_en=cat_name,
                defaults=dict(name_sw=cat_name, sort_order=order),
            )
            for item_name, price, stn, prep in items:
                MenuItem.objects.get_or_create(
                    restaurant=r, category=cat, name_en=item_name,
                    defaults=dict(
                        name_sw=item_name,
                        price=Decimal(price),
                        prep_minutes=prep,
                        station=stn,
                        availability="AVAILABLE",
                        active=True,
                    ),
                )

    def _inventory(self, r):
        cats = {}
        for name in ["Nyama", "Mboga", "Viungo", "Vinywaji", "Nafaka"]:
            c, _ = InventoryCategory.objects.get_or_create(restaurant=r, name=name)
            cats[name] = c
        items = [
            ("Nyama ya Ng'ombe", "kg", "Nyama", "12000", "20"),
            ("Nyama ya Kuku", "kg", "Nyama", "8000", "15"),
            ("Samaki", "kg", "Nyama", "10000", "10"),
            ("Mchele", "kg", "Nafaka", "2500", "50"),
            ("Unga wa Sembe", "kg", "Nafaka", "1800", "40"),
            ("Viazi", "kg", "Mboga", "1500", "30"),
            ("Nyanya", "kg", "Mboga", "2000", "20"),
            ("Kitunguu", "kg", "Mboga", "1800", "25"),
            ("Mafuta ya Kupikia", "l", "Viungo", "6000", "10"),
            ("Chumvi", "kg", "Viungo", "800", "5"),
        ]
        for name, unit, catname, cost, stock in items:
            InventoryItem.objects.get_or_create(
                restaurant=r, name=name,
                defaults=dict(
                    category=cats[catname],
                    unit=unit,
                    unit_cost=Decimal(cost),
                    current_stock=Decimal(stock),
                    reorder_level=Decimal(stock) / 4,
                    active=True,
                ),
            )

    def _suppliers(self, r):
        for name in ["Tanzania Meat Supplier", "Kariakoo Fresh Veggies", "Mlimani Beverages"]:
            Supplier.objects.get_or_create(
                restaurant=r, name=name,
                defaults=dict(phone="+255700000000", active=True),
            )

    def _expense_categories(self, r):
        for name in ["Umeme", "Maji", "Kodi", "Mishahara", "Matengenezo", "Usafi"]:
            ExpenseCategory.objects.get_or_create(restaurant=r, name=name)
