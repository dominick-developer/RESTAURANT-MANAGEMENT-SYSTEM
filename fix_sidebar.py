"""
Rewrite _sidebar.html using HTML entities (pure ASCII, can't be corrupted).
"""

SIDEBAR = """<aside class="w-64 bg-white border-r border-gray-200 min-h-screen flex flex-col flex-shrink-0">

    {# ═══ URL VARIABLES ═══ #}
    {% url 'dashboard' as u_dash %}
    {% url 'manager_monitor' as u_monitor %}
    {% url 'waiter_dashboard' as u_wait %}
    {% url 'kds_dashboard' as u_kds %}
    {% url 'cashier_dashboard' as u_cash %}
    {% url 'tables_view' as u_tbl %}
    {% url 'menu_view' as u_menu %}
    {% url 'customers_view' as u_cust %}
    {% url 'employees_view' as u_emp %}
    {% url 'devices_view' as u_devices %}
    {% url 'my_shift' as u_shift %}
    {% url 'inventory_view' as u_inv %}
    {% url 'recipes_view' as u_rec %}
    {% url 'suppliers_view' as u_sup %}
    {% url 'purchase_orders_view' as u_po %}
    {% url 'expenses_view' as u_exp %}
    {% url 'reports' as u_rep %}
    {% url 'profit_report' as u_prof %}
    {% url 'notifications_view' as u_noti %}
    {% url 'audit_view' as u_audit %}
    {% url 'payment_config' as u_pay %}
    {% url 'settings_view' as u_set %}

    {# ═══ BRAND ═══ #}
    <div class="px-5 py-5 border-b border-gray-100">
        <div class="flex items-center gap-2.5">
            <div class="w-10 h-10 rounded-xl bg-gradient-to-br from-[#142B45] to-[#1e3a5f] flex items-center justify-center text-white font-extrabold text-lg shadow-sm">M</div>
            <div class="min-w-0">
                <p class="text-sm font-extrabold text-gray-900 leading-tight">MDS Restaurant</p>
                <p class="text-xs text-gray-500 font-medium">Manager</p>
            </div>
        </div>
    </div>

    {# ═══ NAVIGATION ═══ #}
    <nav class="flex-1 overflow-y-auto py-3 px-2">

        <p class="px-3 py-2 text-xs font-bold text-gray-400 uppercase tracking-wider">Kuu</p>

        <a href="{{ u_dash }}" class="flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm font-semibold mb-0.5 transition {% if request.path == u_dash %}bg-orange-50 text-orange-700 border-l-4 border-orange-500 pl-2{% else %}text-gray-700 hover:bg-gray-50{% endif %}">
            <span class="text-base">&#128202;</span><span>Dashboard</span>
        </a>

        <a href="{{ u_monitor }}" class="flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm font-semibold mb-0.5 transition {% if request.path == u_monitor %}bg-orange-50 text-orange-700 border-l-4 border-orange-500 pl-2{% else %}text-gray-700 hover:bg-gray-50{% endif %}">
            <span class="text-base">&#128200;</span><span>Manager Monitor</span>
        </a>

        <a href="{{ u_wait }}" class="flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm font-semibold mb-0.5 transition {% if request.path == u_wait %}bg-orange-50 text-orange-700 border-l-4 border-orange-500 pl-2{% else %}text-gray-700 hover:bg-gray-50{% endif %}">
            <span class="text-base">&#127869;</span><span>Waiter</span>
        </a>

        <a href="{{ u_kds }}" class="flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm font-semibold mb-0.5 transition {% if request.path == u_kds %}bg-orange-50 text-orange-700 border-l-4 border-orange-500 pl-2{% else %}text-gray-700 hover:bg-gray-50{% endif %}">
            <span class="text-base">&#127859;</span><span>Kitchen</span>
        </a>

        <a href="{{ u_cash }}" class="flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm font-semibold mb-0.5 transition {% if request.path == u_cash %}bg-orange-50 text-orange-700 border-l-4 border-orange-500 pl-2{% else %}text-gray-700 hover:bg-gray-50{% endif %}">
            <span class="text-base">&#128176;</span><span>Cashier</span>
        </a>

        <p class="px-3 py-2 mt-4 text-xs font-bold text-gray-400 uppercase tracking-wider">Usimamizi</p>

        <a href="{{ u_tbl }}" class="flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm font-semibold mb-0.5 transition {% if request.path == u_tbl %}bg-orange-50 text-orange-700 border-l-4 border-orange-500 pl-2{% else %}text-gray-700 hover:bg-gray-50{% endif %}">
            <span class="text-base">&#129681;</span><span>Meza</span>
        </a>

        <a href="{{ u_menu }}" class="flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm font-semibold mb-0.5 transition {% if request.path == u_menu %}bg-orange-50 text-orange-700 border-l-4 border-orange-500 pl-2{% else %}text-gray-700 hover:bg-gray-50{% endif %}">
            <span class="text-base">&#127828;</span><span>Menyu</span>
        </a>

        <a href="{{ u_cust }}" class="flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm font-semibold mb-0.5 transition {% if request.path == u_cust %}bg-orange-50 text-orange-700 border-l-4 border-orange-500 pl-2{% else %}text-gray-700 hover:bg-gray-50{% endif %}">
            <span class="text-base">&#128101;</span><span>Wateja</span>
        </a>

        <a href="{{ u_emp }}" class="flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm font-semibold mb-0.5 transition {% if request.path == u_emp %}bg-orange-50 text-orange-700 border-l-4 border-orange-500 pl-2{% else %}text-gray-700 hover:bg-gray-50{% endif %}">
            <span class="text-base">&#128084;</span><span>Wafanyakazi</span>
        </a>

        <a href="{{ u_devices }}" class="flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm font-semibold mb-0.5 transition {% if request.path == u_devices %}bg-orange-50 text-orange-700 border-l-4 border-orange-500 pl-2{% else %}text-gray-700 hover:bg-gray-50{% endif %}">
            <span class="text-base">&#128241;</span><span>Vifaa</span>
        </a>

        <a href="{{ u_shift }}" class="flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm font-semibold mb-0.5 transition {% if request.path == u_shift %}bg-orange-50 text-orange-700 border-l-4 border-orange-500 pl-2{% else %}text-gray-700 hover:bg-gray-50{% endif %}">
            <span class="text-base">&#9200;</span><span>Shift</span>
        </a>

        <p class="px-3 py-2 mt-4 text-xs font-bold text-gray-400 uppercase tracking-wider">Ghala &amp; Fedha</p>

        <a href="{{ u_inv }}" class="flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm font-semibold mb-0.5 transition {% if request.path == u_inv %}bg-orange-50 text-orange-700 border-l-4 border-orange-500 pl-2{% else %}text-gray-700 hover:bg-gray-50{% endif %}">
            <span class="text-base">&#128230;</span><span>Ghala</span>
        </a>

        <a href="{{ u_rec }}" class="flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm font-semibold mb-0.5 transition {% if request.path == u_rec %}bg-orange-50 text-orange-700 border-l-4 border-orange-500 pl-2{% else %}text-gray-700 hover:bg-gray-50{% endif %}">
            <span class="text-base">&#128214;</span><span>Recipes</span>
        </a>

        <a href="{{ u_sup }}" class="flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm font-semibold mb-0.5 transition {% if request.path == u_sup %}bg-orange-50 text-orange-700 border-l-4 border-orange-500 pl-2{% else %}text-gray-700 hover:bg-gray-50{% endif %}">
            <span class="text-base">&#128666;</span><span>Suppliers</span>
        </a>

        <a href="{{ u_po }}" class="flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm font-semibold mb-0.5 transition {% if request.path == u_po %}bg-orange-50 text-orange-700 border-l-4 border-orange-500 pl-2{% else %}text-gray-700 hover:bg-gray-50{% endif %}">
            <span class="text-base">&#128229;</span><span>Manunuzi</span>
        </a>

        <a href="{{ u_exp }}" class="flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm font-semibold mb-0.5 transition {% if request.path == u_exp %}bg-orange-50 text-orange-700 border-l-4 border-orange-500 pl-2{% else %}text-gray-700 hover:bg-gray-50{% endif %}">
            <span class="text-base">&#128184;</span><span>Gharama</span>
        </a>

        <p class="px-3 py-2 mt-4 text-xs font-bold text-gray-400 uppercase tracking-wider">Ripoti</p>

        <a href="{{ u_rep }}" class="flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm font-semibold mb-0.5 transition {% if request.path == u_rep %}bg-orange-50 text-orange-700 border-l-4 border-orange-500 pl-2{% else %}text-gray-700 hover:bg-gray-50{% endif %}">
            <span class="text-base">&#128200;</span><span>Ripoti</span>
        </a>

        <a href="{{ u_prof }}" class="flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm font-semibold mb-0.5 transition {% if request.path == u_prof %}bg-orange-50 text-orange-700 border-l-4 border-orange-500 pl-2{% else %}text-gray-700 hover:bg-gray-50{% endif %}">
            <span class="text-base">&#128142;</span><span>Faida</span>
        </a>

        <p class="px-3 py-2 mt-4 text-xs font-bold text-gray-400 uppercase tracking-wider">Mfumo</p>

        <a href="{{ u_noti }}" class="flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm font-semibold mb-0.5 transition {% if request.path == u_noti %}bg-orange-50 text-orange-700 border-l-4 border-orange-500 pl-2{% else %}text-gray-700 hover:bg-gray-50{% endif %}">
            <span class="text-base">&#128276;</span><span>Notifications</span>
            {% if unread_notifications %}<span class="ml-auto bg-red-500 text-white text-xs font-bold px-2 py-0.5 rounded-full">{{ unread_notifications }}</span>{% endif %}
        </a>

        <a href="{{ u_audit }}" class="flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm font-semibold mb-0.5 transition {% if request.path == u_audit %}bg-orange-50 text-orange-700 border-l-4 border-orange-500 pl-2{% else %}text-gray-700 hover:bg-gray-50{% endif %}">
            <span class="text-base">&#128203;</span><span>Audit</span>
        </a>

        <a href="{{ u_pay }}" class="flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm font-semibold mb-0.5 transition {% if request.path == u_pay %}bg-orange-50 text-orange-700 border-l-4 border-orange-500 pl-2{% else %}text-gray-700 hover:bg-gray-50{% endif %}">
            <span class="text-base">&#128179;</span><span>Malipo</span>
        </a>

        <a href="{{ u_set }}" class="flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm font-semibold mb-0.5 transition {% if request.path == u_set %}bg-orange-50 text-orange-700 border-l-4 border-orange-500 pl-2{% else %}text-gray-700 hover:bg-gray-50{% endif %}">
            <span class="text-base">&#9881;&#65039;</span><span>Mipangilio</span>
        </a>

        {% if request.user.is_platform_admin %}
        <a href="/admin/" class="flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm font-semibold text-gray-500 hover:bg-gray-50 transition mb-0.5">
            <span class="text-base">&#128295;</span><span>Platform Admin</span>
        </a>
        {% endif %}

    </nav>

    {# ═══ FOOTER ═══ #}
    <div class="border-t border-gray-100 p-3">
        <div class="flex items-center gap-2 px-2 py-2 mb-1">
            <div class="w-9 h-9 rounded-full bg-gradient-to-br from-orange-400 to-orange-500 flex items-center justify-center text-white font-bold text-sm flex-shrink-0">
                {{ request.user.full_name|first|upper }}
            </div>
            <div class="flex-1 min-w-0">
                <p class="text-sm font-semibold text-gray-900 truncate">{{ request.user.full_name }}</p>
                <p class="text-xs text-gray-500 truncate">{{ request.user.email }}</p>
            </div>
        </div>
        <a href="{% url 'logout' %}" class="flex items-center gap-2 px-3 py-2 rounded-lg text-sm font-semibold text-red-600 hover:bg-red-50 transition">
            <span>&#128682;</span><span>Toka</span>
        </a>
    </div>
</aside>
"""

with open("templates/_sidebar.html", "w", encoding="utf-8") as f:
    f.write(SIDEBAR)

print("SUCCESS: _sidebar.html imeandikwa upya kwa HTML entities")
print(f"File size: {len(SIDEBAR.encode('utf-8'))} bytes")
print("Emojis sasa ni HTML entities - haziwezi kuharibika")