from pathlib import Path
from datetime import datetime

p = Path("templates/_sidebar.html")

# Backup
if p.exists():
    backup = p.with_suffix(f".bak_{datetime.now().strftime('%Y%m%d_%H%M%S')}")
    backup.write_text(p.read_text(encoding="utf-8"), encoding="utf-8")
    print(f"[OK] Backup: {backup.name}")

# Sidebar mpya — role-based
template = '''{% load static %}
<aside class="w-64 bg-white border-r border-gray-200 min-h-screen flex flex-col">

    <!-- BRAND -->
    <div class="p-4 border-b border-gray-200">
        <a href="{% url 'dashboard' %}" class="flex items-center gap-2">
            <span class="text-2xl">🍽️</span>
            <span class="font-extrabold text-gray-900 text-lg">MDS Manager</span>
        </a>
        {% if employee %}
        <p class="text-xs text-gray-500 mt-1 truncate">{{ employee.restaurant.name }}</p>
        {% endif %}
    </div>

    <!-- USER INFO -->
    <div class="p-4 border-b border-gray-200 bg-gray-50">
        <p class="text-sm font-bold text-gray-900 truncate">{{ request.user.full_name }}</p>
        <p class="text-xs text-gray-500 truncate">{{ request.user.email }}</p>
        {% if user_role %}
        <span class="inline-block mt-2 text-xs font-black px-2 py-0.5 rounded-full
            {% if user_role == 'OWNER' %}bg-purple-100 text-purple-800
            {% elif user_role == 'MANAGER' %}bg-blue-100 text-blue-800
            {% elif user_role == 'WAITER' %}bg-green-100 text-green-800
            {% elif user_role == 'CHEF' %}bg-orange-100 text-orange-800
            {% elif user_role == 'CASHIER' %}bg-yellow-100 text-yellow-800
            {% elif user_role == 'STOREKEEPER' %}bg-pink-100 text-pink-800
            {% elif user_role == 'ACCOUNTANT' %}bg-indigo-100 text-indigo-800
            {% else %}bg-gray-100 text-gray-800{% endif %}">
            {{ user_role }}
        </span>
        {% endif %}
    </div>

    <!-- NAVIGATION -->
    <nav class="flex-1 overflow-y-auto p-3 space-y-1">

        <!-- ═══ OWNER & MANAGER: Full access ═══ -->
        {% if user_role == 'OWNER' or user_role == 'MANAGER' or is_platform_admin %}
        <a href="{% url 'dashboard' %}" class="nav-link">
            <span>📊</span> Dashboard
        </a>
        <a href="{% url 'kds_dashboard' %}" class="nav-link">
            <span>🍳</span> Kitchen Display
        </a>
        <a href="{% url 'waiter_dashboard' %}" class="nav-link">
            <span>🍽️</span> Waiter Dashboard
        </a>
        <a href="{% url 'cashier_dashboard' %}" class="nav-link">
            <span>💳</span> Cashier
        </a>
        {% endif %}

        <!-- ═══ WAITER ═══ -->
        {% if user_role == 'WAITER' %}
        <a href="{% url 'waiter_dashboard' %}" class="nav-link">
            <span>🍽️</span> Waiter Dashboard
        </a>
        {% endif %}

        <!-- ═══ CHEF ═══ -->
        {% if user_role == 'CHEF' %}
        <a href="{% url 'kds_dashboard' %}" class="nav-link">
            <span>🍳</span> Kitchen Display
        </a>
        {% endif %}

        <!-- ═══ CASHIER ═══ -->
        {% if user_role == 'CASHIER' %}
        <a href="{% url 'cashier_dashboard' %}" class="nav-link">
            <span>💳</span> Cashier
        </a>
        <a href="{% url 'my_shift' %}" class="nav-link">
            <span>⏰</span> Shift Yangu
        </a>
        {% endif %}

        <!-- ═══ MENU & TABLES (OWNER/MANAGER only) ═══ -->
        {% if user_role == 'OWNER' or user_role == 'MANAGER' %}
        <div class="pt-3 pb-1 px-2 text-xs font-black text-gray-400 uppercase">Usimamizi</div>
        <a href="{% url 'menu_view' %}" class="nav-link">
            <span>🍕</span> Menu
        </a>
        <a href="{% url 'tables_view' %}" class="nav-link">
            <span>🪑</span> Meza & QR
        </a>
        {% endif %}

        <!-- RECEPTIONIST: tables only -->
        {% if user_role == 'RECEPTIONIST' %}
        <a href="{% url 'tables_view' %}" class="nav-link">
            <span>🪑</span> Meza
        </a>
        {% endif %}

        <!-- ═══ INVENTORY (OWNER/MANAGER/STOREKEEPER/CHEF) ═══ -->
        {% if user_role == 'OWNER' or user_role == 'MANAGER' or user_role == 'STOREKEEPER' or user_role == 'CHEF' %}
        <div class="pt-3 pb-1 px-2 text-xs font-black text-gray-400 uppercase">Stoo</div>
        <a href="{% url 'inventory_view' %}" class="nav-link">
            <span>📦</span> Inventory
        </a>
        {% endif %}

        {% if user_role == 'OWNER' or user_role == 'MANAGER' or user_role == 'STOREKEEPER' %}
        <a href="{% url 'suppliers' %}" class="nav-link">
            <span>🚚</span> Suppliers
        </a>
        <a href="{% url 'purchase_orders' %}" class="nav-link">
            <span>📋</span> Purchase Orders
        </a>
        {% endif %}

        {% if user_role == 'OWNER' or user_role == 'MANAGER' or user_role == 'CHEF' or user_role == 'STOREKEEPER' %}
        <a href="{% url 'recipes' %}" class="nav-link">
            <span>📖</span> Recipes
        </a>
        {% endif %}

        <!-- ═══ FINANCE (OWNER/MANAGER/ACCOUNTANT) ═══ -->
        {% if user_role == 'OWNER' or user_role == 'MANAGER' or user_role == 'ACCOUNTANT' %}
        <div class="pt-3 pb-1 px-2 text-xs font-black text-gray-400 uppercase">Fedha</div>
        <a href="{% url 'expenses' %}" class="nav-link">
            <span>💰</span> Expenses
        </a>
        <a href="{% url 'reports' %}" class="nav-link">
            <span>📈</span> Ripoti
        </a>
        <a href="{% url 'profit_report' %}" class="nav-link">
            <span>💵</span> Faida
        </a>
        <a href="{% url 'audit_view' %}" class="nav-link">
            <span>📋</span> Audit Log
        </a>
        {% endif %}

        <!-- CASHIER: reports only -->
        {% if user_role == 'CASHIER' %}
        <a href="{% url 'reports' %}" class="nav-link">
            <span>📈</span> Ripoti Zangu
        </a>
        {% endif %}

        <!-- ═══ CUSTOMERS (OWNER/MANAGER/CASHIER) ═══ -->
        {% if user_role == 'OWNER' or user_role == 'MANAGER' or user_role == 'CASHIER' %}
        <a href="{% url 'customers_view' %}" class="nav-link">
            <span>👥</span> Wateja
        </a>
        {% endif %}

        <!-- ═══ ADMIN (OWNER/MANAGER) ═══ -->
        {% if user_role == 'OWNER' or user_role == 'MANAGER' %}
        <div class="pt-3 pb-1 px-2 text-xs font-black text-gray-400 uppercase">Mipangilio</div>
        <a href="{% url 'employees' %}" class="nav-link">
            <span>👨‍💼</span> Wafanyakazi
        </a>
        <a href="{% url 'devices' %}" class="nav-link">
            <span>📱</span> Vifaa
        </a>
        <a href="{% url 'payment_config' %}" class="nav-link">
            <span>💳</span> Malipo
        </a>
        <a href="{% url 'settings_view' %}" class="nav-link">
            <span>⚙️</span> Settings
        </a>
        {% endif %}

        <!-- ═══ PLATFORM ADMIN ═══ -->
        {% if is_platform_admin %}
        <div class="pt-3 pb-1 px-2 text-xs font-black text-gray-400 uppercase">Platform</div>
        <a href="{% url 'platform_dashboard' %}" class="nav-link">
            <span>🌐</span> Platform Dashboard
        </a>
        <a href="{% url 'platform_restaurants' %}" class="nav-link">
            <span>🏢</span> Restaurants
        </a>
        <a href="{% url 'platform_users' %}" class="nav-link">
            <span>👤</span> Watumiaji
        </a>
        <a href="{% url 'platform_audit' %}" class="nav-link">
            <span>📋</span> Audit
        </a>
        {% endif %}

        <!-- ═══ NOTIFICATIONS (kila mtu) ═══ -->
        {% if user_role or is_platform_admin %}
        <div class="pt-3 pb-1 px-2 text-xs font-black text-gray-400 uppercase">Mengineyo</div>
        <a href="{% url 'notifications_view' %}" class="nav-link">
            <span>🔔</span> Notifications
        </a>
        {% endif %}
    </nav>

    <!-- LOGOUT -->
    <div class="p-3 border-t border-gray-200">
        <form method="POST" action="{% url 'logout_view' %}">
            {% csrf_token %}
            <button type="submit" class="w-full text-left px-3 py-2 rounded-lg text-sm font-bold text-red-600 hover:bg-red-50 flex items-center gap-2">
                <span>🚪</span> Toka
            </button>
        </form>
    </div>
</aside>

<style>
.nav-link {
    display: flex;
    align-items: center;
    gap: 0.5rem;
    padding: 0.5rem 0.75rem;
    border-radius: 0.5rem;
    font-size: 0.875rem;
    font-weight: 500;
    color: #374151;
    text-decoration: none;
    transition: background-color 0.15s;
}
.nav-link:hover {
    background-color: #f3f4f6;
    color: #111827;
}
</style>
'''

p.write_text(template, encoding="utf-8")
print("[OK] _sidebar.html imeandikwa upya — role-based visibility")
