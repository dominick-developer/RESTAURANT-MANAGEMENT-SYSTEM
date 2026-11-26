from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import (
    User, Restaurant, RestaurantSettings, Employee,
    DiningArea, RestaurantTable, TableQrToken,
    MenuCategory, MenuItem, MenuItemVariant,
    KitchenStation, DiningSession,
    Order, OrderItem, OrderStatusHistory, Payment,
)


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = ("email", "full_name", "is_platform_admin", "is_active")
    search_fields = ("email", "full_name")
    ordering = ("email",)
    fieldsets = (
        (None, {"fields": ("email", "password")}),
        ("Personal", {"fields": ("full_name", "phone")}),
        ("Permissions", {"fields": ("is_active", "is_staff", "is_superuser", "is_platform_admin")}),
    )
    add_fieldsets = (
        (None, {"classes": ("wide",), "fields": ("email", "full_name", "password1", "password2")}),
    )


class EmployeeInline(admin.TabularInline):
    model = Employee
    extra = 0


@admin.register(Restaurant)
class RestaurantAdmin(admin.ModelAdmin):
    list_display = ("name", "category", "region", "status")
    list_filter = ("category", "region", "status")
    search_fields = ("name", "email", "phone")
    inlines = [EmployeeInline]


admin.site.register(RestaurantSettings)
admin.site.register(Employee)


class TableQrInline(admin.StackedInline):
    model = TableQrToken
    extra = 0
    readonly_fields = ("token",)


@admin.register(RestaurantTable)
class TableAdmin(admin.ModelAdmin):
    list_display = ("label", "restaurant", "area", "capacity", "status")
    list_filter = ("restaurant", "status", "area")
    inlines = [TableQrInline]


admin.site.register(DiningArea)


class MenuItemVariantInline(admin.TabularInline):
    model = MenuItemVariant
    extra = 0


@admin.register(MenuItem)
class MenuItemAdmin(admin.ModelAdmin):
    list_display = ("name_en", "restaurant", "category", "price", "availability", "active")
    list_filter = ("restaurant", "category", "availability", "active")
    search_fields = ("name_en", "name_sw")
    inlines = [MenuItemVariantInline]


admin.site.register(MenuCategory)
admin.site.register(KitchenStation)
admin.site.register(DiningSession)


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    readonly_fields = ("name_snapshot", "unit_price", "line_total")


class StatusHistoryInline(admin.TabularInline):
    model = OrderStatusHistory
    extra = 0
    readonly_fields = ("created_at",)


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ("order_number", "restaurant", "table", "status", "payment_status", "total_amount", "created_at")
    list_filter = ("restaurant", "status", "payment_status", "type")
    search_fields = ("order_number", "customer_name", "customer_phone")
    inlines = [OrderItemInline, StatusHistoryInline]


admin.site.register(Payment)
# ── Phase B models ──
from .models import Customer, Notification, AuditLog


@admin.register(Customer)
class CustomerAdmin(admin.ModelAdmin):
    list_display = ("name", "phone", "email", "restaurant", "total_spent", "loyalty_points", "last_order_at")
    search_fields = ("name", "phone", "email")
    list_filter = ("restaurant",)


@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = ("title", "restaurant", "role", "recipient", "is_read", "created_at")
    list_filter = ("restaurant", "role", "is_read")


@admin.register(AuditLog)
class AuditLogAdmin(admin.ModelAdmin):
    list_display = ("created_at", "user_label", "action", "entity_type", "details", "restaurant")
    list_filter = ("restaurant", "action", "entity_type")
    search_fields = ("details", "user_label")
    readonly_fields = ("created_at", "user", "user_label", "action", "entity_type", "entity_id", "details", "ip_address", "restaurant")

# ── Phase C models ──
from .models import (
    InventoryCategory, InventoryItem, InventoryTransaction,
    Recipe, RecipeIngredient, Supplier, PurchaseOrder, PurchaseOrderItem,
    ExpenseCategory, Expense,
)


@admin.register(InventoryCategory)
class InventoryCategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "restaurant")
    list_filter = ("restaurant",)


@admin.register(InventoryItem)
class InventoryItemAdmin(admin.ModelAdmin):
    list_display = ("name", "restaurant", "unit", "current_stock", "reorder_level", "unit_cost")
    list_filter = ("restaurant", "unit", "active")
    search_fields = ("name",)


@admin.register(InventoryTransaction)
class InventoryTransactionAdmin(admin.ModelAdmin):
    list_display = ("created_at", "item", "type", "quantity", "created_by", "restaurant")
    list_filter = ("type", "restaurant")
    readonly_fields = ("created_at",)


class RecipeIngredientInline(admin.TabularInline):
    model = RecipeIngredient
    extra = 1


@admin.register(Recipe)
class RecipeAdmin(admin.ModelAdmin):
    list_display = ("menu_item",)
    inlines = [RecipeIngredientInline]


@admin.register(Supplier)
class SupplierAdmin(admin.ModelAdmin):
    list_display = ("name", "restaurant", "phone", "email", "active")
    list_filter = ("restaurant", "active")
    search_fields = ("name", "phone")


class POItemInline(admin.TabularInline):
    model = PurchaseOrderItem
    extra = 1


@admin.register(PurchaseOrder)
class PurchaseOrderAdmin(admin.ModelAdmin):
    list_display = ("po_number", "restaurant", "supplier", "status", "total_amount", "created_at")
    list_filter = ("status", "restaurant")
    inlines = [POItemInline]


@admin.register(ExpenseCategory)
class ExpenseCategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "restaurant")
    list_filter = ("restaurant",)


@admin.register(Expense)
class ExpenseAdmin(admin.ModelAdmin):
    list_display = ("expense_date", "restaurant", "description", "amount", "status", "recorded_by")
    list_filter = ("status", "restaurant", "category")
    search_fields = ("description", "recorded_by")

# ── Phase D models ──
from .models import CashierShift, CashMovement, PaymentProviderConfig


@admin.register(CashierShift)
class CashierShiftAdmin(admin.ModelAdmin):
    list_display = ("cashier", "restaurant", "status", "opening_cash", "expected_cash", "closing_cash_declared", "variance", "opened_at", "closed_at")
    list_filter = ("status", "restaurant")
    readonly_fields = ("opened_at", "closed_at", "expected_cash", "variance", "cash_received")


@admin.register(CashMovement)
class CashMovementAdmin(admin.ModelAdmin):
    list_display = ("created_at", "shift", "type", "amount", "reason", "created_by")
    list_filter = ("type",)


@admin.register(PaymentProviderConfig)
class PaymentProviderConfigAdmin(admin.ModelAdmin):
    list_display = ("restaurant", "method", "enabled", "updated_at")
    list_filter = ("method", "enabled")

# ─── Smartphone KDS Models ───
from .models import Device, DeviceActivityLog, OrderItemStatus


@admin.register(Device)
class DeviceAdmin(admin.ModelAdmin):
    list_display = ("name", "device_type", "restaurant", "kitchen_station", "active", "last_active")
    list_filter = ("device_type", "active", "restaurant")
    search_fields = ("name",)
    readonly_fields = ("token", "created_at", "last_active")


@admin.register(DeviceActivityLog)
class DeviceActivityLogAdmin(admin.ModelAdmin):
    list_display = ("device", "action", "order", "created_at")
    list_filter = ("action",)
    readonly_fields = ("device", "action", "order", "metadata", "created_at")


@admin.register(OrderItemStatus)
class OrderItemStatusAdmin(admin.ModelAdmin):
    list_display = ("order_item", "status", "updated_by", "updated_at")
    list_filter = ("status",)
