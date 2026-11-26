"""
Template tags kwa admin dashboard stats.
"""
from django import template
from django.utils import timezone
from datetime import timedelta

register = template.Library()


@register.simple_tag
def get_admin_stats():
    """Return dict ya stats zote za platform."""
    from core.models import (
        Restaurant, User, Employee, Order, MenuItem,
        RestaurantTable, Customer, Payment,
    )

    today = timezone.now().date()
    week_ago = today - timedelta(days=7)

    try:
        total_restaurants = Restaurant.objects.count()
        active_restaurants = Restaurant.objects.filter(status="ACTIVE").count()
        total_users = User.objects.count()
        total_staff = Employee.objects.filter(status="ACTIVE").count()
        total_orders = Order.objects.count()
        orders_today = Order.objects.filter(created_at__date=today).count()
        orders_week = Order.objects.filter(created_at__date__gte=week_ago).count()
        total_menu_items = MenuItem.objects.filter(active=True).count()
        total_tables = RestaurantTable.objects.count()
        total_customers = Customer.objects.count()

        from django.db.models import Sum
        revenue_today = (
            Order.objects.filter(created_at__date=today, payment_status="PAID")
            .aggregate(s=Sum("total_amount"))["s"] or 0
        )
        revenue_week = (
            Order.objects.filter(created_at__date__gte=week_ago, payment_status="PAID")
            .aggregate(s=Sum("total_amount"))["s"] or 0
        )
    except Exception:
        total_restaurants = active_restaurants = 0
        total_users = total_staff = 0
        total_orders = orders_today = orders_week = 0
        total_menu_items = total_tables = total_customers = 0
        revenue_today = revenue_week = 0

    return {
        "total_restaurants": total_restaurants,
        "active_restaurants": active_restaurants,
        "total_users": total_users,
        "total_staff": total_staff,
        "total_orders": total_orders,
        "orders_today": orders_today,
        "orders_week": orders_week,
        "total_menu_items": total_menu_items,
        "total_tables": total_tables,
        "total_customers": total_customers,
        "revenue_today": revenue_today,
        "revenue_week": revenue_week,
    }


@register.simple_tag
def get_recent_restaurants(limit=5):
    """Return restaurants 5 za karibuni."""
    from core.models import Restaurant
    return Restaurant.objects.order_by("-created_at")[:limit]


@register.simple_tag
def get_recent_orders(limit=5):
    """Return orders 5 za karibuni (aggregate)."""
    from core.models import Order
    return Order.objects.select_related("restaurant", "table").order_by("-created_at")[:limit]

@register.simple_tag
def group_core_models(core_app):
    """
    Group models za Core app kwenye makundi yenye maana.
    Inarudisha dict: {group_name: [models...]}
    """
    GROUPS = {
        "🏪 Setup ya Mgahawa": [],
        "🍔 Menyu": [],
        "🧾 Oda & Malipo": [],
        "👥 Watu": [],
        "📦 Ghala & Recipes": [],
        "🚚 Manunuzi": [],
        "💸 Fedha": [],
        "⚙️ Mfumo": [],
    }

    # Mapping: model name -> group
    MAPPING = {
        # Setup
        "Restaurants": "🏪 Setup ya Mgahawa",
        "Restaurant settingss": "🏪 Setup ya Mgahawa",
        "Restaurant settings": "🏪 Setup ya Mgahawa",
        "Dining areas": "🏪 Setup ya Mgahawa",
        "Restaurant tables": "🏪 Setup ya Mgahawa",
        "Table qr tokens": "🏪 Setup ya Mgahawa",
        "Kitchen stations": "🏪 Setup ya Mgahawa",
        # Menu
        "Menu categorys": "🍔 Menyu",
        "Menu categories": "🍔 Menyu",
        "Menu items": "🍔 Menyu",
        "Menu item variants": "🍔 Menyu",
        # Orders & Payments
        "Dining sessions": "🧾 Oda & Malipo",
        "Orders": "🧾 Oda & Malipo",
        "Order items": "🧾 Oda & Malipo",
        "Order status historys": "🧾 Oda & Malipo",
        "Order status histories": "🧾 Oda & Malipo",
        "Payments": "🧾 Oda & Malipo",
        "Cashier shifts": "🧾 Oda & Malipo",
        "Cash movements": "🧾 Oda & Malipo",
        "Customer sessions": "🧾 Oda & Malipo",
        # People
        "Employees": "👥 Watu",
        "Customers": "👥 Watu",
        # Inventory
        "Inventory categorys": "📦 Ghala & Recipes",
        "Inventory categories": "📦 Ghala & Recipes",
        "Inventory items": "📦 Ghala & Recipes",
        "Inventory transactions": "📦 Ghala & Recipes",
        "Recipes": "📦 Ghala & Recipes",
        "Recipe ingredients": "📦 Ghala & Recipes",
        # Procurement
        "Suppliers": "🚚 Manunuzi",
        "Purchase orders": "🚚 Manunuzi",
        "Purchase order items": "🚚 Manunuzi",
        # Finance
        "Expense categorys": "💸 Fedha",
        "Expense categories": "💸 Fedha",
        "Expenses": "💸 Fedha",
        # System
        "Notifications": "⚙️ Mfumo",
        "Audit logs": "⚙️ Mfumo",
        "Payment provider configs": "⚙️ Mfumo",
    }

    models = core_app.get("models", []) if isinstance(core_app, dict) else getattr(core_app, "models", [])

    for model in models:
        name = model.get("name", "") if isinstance(model, dict) else getattr(model, "name", "")
        group = MAPPING.get(name, "⚙️ Mfumo")
        GROUPS[group].append(model)

    # Rudisha tu makundi yenye models
    return {k: v for k, v in GROUPS.items() if v}
