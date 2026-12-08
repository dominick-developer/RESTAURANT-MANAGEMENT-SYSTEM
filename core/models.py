import uuid
from decimal import Decimal
from django.db import models
from django.contrib.auth.models import AbstractBaseUser, PermissionsMixin, BaseUserManager
from django.utils import timezone


class UserManager(BaseUserManager):
    def create_user(self, email, password=None, **extra):
        if not email:
            raise ValueError("Email is required")
        email = self.normalize_email(email)
        user = self.model(email=email, **extra)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, password=None, **extra):
        extra.setdefault("is_staff", True)
        extra.setdefault("is_superuser", True)
        extra.setdefault("is_platform_admin", True)
        return self.create_user(email, password, **extra)


class User(AbstractBaseUser, PermissionsMixin):
    email = models.EmailField(unique=True)
    phone = models.CharField(max_length=20, unique=True, blank=True, null=True)
    full_name = models.CharField(max_length=150)
    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)
    is_platform_admin = models.BooleanField(default=False)

    # TanzaTech Terms & Privacy acceptance
    terms_accepted_at = models.DateTimeField(null=True, blank=True)
    terms_version = models.CharField(max_length=20, default="")
    created_at = models.DateTimeField(auto_now_add=True)

    objects = UserManager()
    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = ["full_name"]

    def __str__(self):
        return f"{self.full_name} <{self.email}>"


class Restaurant(models.Model):
    CATEGORIES = [
        ("RESTAURANT", "Restaurant"),
        ("CAFE", "Cafe"),
        ("FAST_FOOD", "Fast Food Restaurant"),
        ("BAR", "Bar & Restaurant"),
        ("BAKERY", "Bakery and Cafe"),
        ("OUTLET", "Food Outlet"),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=150)
    category = models.CharField(max_length=20, choices=CATEGORIES, default="RESTAURANT")
    description = models.TextField(blank=True)
    logo = models.ImageField(upload_to="logos/", blank=True, null=True)
    address = models.CharField(max_length=255)
    region = models.CharField(max_length=80)
    district = models.CharField(max_length=80)
    phone = models.CharField(max_length=20)
    email = models.EmailField()
    currency = models.CharField(max_length=8, default="TZS")
    timezone = models.CharField(max_length=64, default="Africa/Dar_es_Salaam")
    status = models.CharField(max_length=20, default="ACTIVE")
    latitude = models.DecimalField(max_digits=10, decimal_places=7, null=True, blank=True, help_text="GPS lat")
    longitude = models.DecimalField(max_digits=10, decimal_places=7, null=True, blank=True, help_text="GPS lng")
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name


class RestaurantSettings(models.Model):
    restaurant = models.OneToOneField(Restaurant, on_delete=models.CASCADE, related_name="settings")
    service_charge_pct = models.DecimalField(max_digits=5, decimal_places=2, default=Decimal("0"))
    tax_pct = models.DecimalField(max_digits=5, decimal_places=2, default=Decimal("0"))
    require_payment_first = models.BooleanField(default=False)
    allow_guest_checkout = models.BooleanField(default=True)
    
    # Promo & Loyalty Settings
    promo_banner_enabled = models.BooleanField(default=True, help_text="Washa/Kuzima promo banner ya app")
    promo_heading = models.CharField(max_length=100, default="MORE ORDERS. MORE REWARDS!", blank=True)
    promo_message = models.TextField(default="Install our app today and enjoy exclusive rewards every time you visit us.", blank=True)
    loyalty_points_per_1000 = models.PositiveIntegerField(default=10, help_text="Points kwa kila TZS 1000 iliyotumika")
    loyalty_min_points_for_reward = models.PositiveIntegerField(default=100, help_text="Points zinazohitajika kwa reward moja")
    
    # Delivery / Geofencing
    points_per_queue_join = models.PositiveIntegerField(default=100, help_text="Points kwa kujiunga foleni")
    points_per_delivery = models.PositiveIntegerField(default=150, help_text="Points kwa kuomba delivery")
    loyalty_reward_value_tzs = models.DecimalField(max_digits=10, decimal_places=2, default=5000, help_text="Thamani ya reward (TZS) kwa points zilizowekwa")
    delivery_enabled = models.BooleanField(default=False, help_text="Washa huduma ya delivery")
    delivery_radius_km = models.DecimalField(max_digits=5, decimal_places=2, default=5, help_text="Umbali wa juu wa delivery (km)")
    delivery_fee = models.DecimalField(max_digits=10, decimal_places=2, default=0, help_text="Ada ya delivery (TZS)")
    free_delivery_min_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0, help_text="Kiasi cha chini kwa delivery bure (0 = hakuna)")


class Employee(models.Model):
    ROLES = [
        ("OWNER", "Owner"),
        ("MANAGER", "Manager"),
        ("WAITER", "Waiter"),
        ("CHEF", "Chef"),
        ("CASHIER", "Cashier"),
        ("STOREKEEPER", "Storekeeper"),
        ("ACCOUNTANT", "Accountant"),
        ("RECEPTIONIST", "Receptionist"),
    ]

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="employee")
    restaurant = models.ForeignKey(Restaurant, on_delete=models.CASCADE, related_name="employees")
    role = models.CharField(max_length=20, choices=ROLES)
    status = models.CharField(max_length=20, default="ACTIVE")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        indexes = [models.Index(fields=["restaurant", "role"])]

    def __str__(self):
        return f"{self.user.full_name} ({self.role})"


class DiningArea(models.Model):
    restaurant = models.ForeignKey(Restaurant, on_delete=models.CASCADE, related_name="areas")
    name = models.CharField(max_length=80)

    def __str__(self):
        return f"{self.restaurant.name} - {self.name}"


class RestaurantTable(models.Model):
    STATUS = [
        ("AVAILABLE", "Available"),
        ("OCCUPIED", "Occupied"),
        ("RESERVED", "Reserved"),
        ("AWAITING_CLEANING", "Awaiting Cleaning"),
        ("OUT_OF_SERVICE", "Out of Service"),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    restaurant = models.ForeignKey(Restaurant, on_delete=models.CASCADE, related_name="tables")
    area = models.ForeignKey(DiningArea, on_delete=models.SET_NULL, null=True, blank=True)
    label = models.CharField(max_length=30)
    capacity = models.PositiveIntegerField(default=4)
    status = models.CharField(max_length=25, choices=STATUS, default="AVAILABLE")

    class Meta:
        unique_together = [("restaurant", "label")]

    def __str__(self):
        return f"{self.label} ({self.restaurant.name})"


class TableQrToken(models.Model):
    table = models.OneToOneField(RestaurantTable, on_delete=models.CASCADE, related_name="qr_token")
    token = models.CharField(max_length=64, unique=True, default=uuid.uuid4)
    active = models.BooleanField(default=True)
    rotated_at = models.DateTimeField(auto_now=True)


class MenuCategory(models.Model):
    restaurant = models.ForeignKey(Restaurant, on_delete=models.CASCADE, related_name="categories")
    name_en = models.CharField(max_length=80)
    name_sw = models.CharField(max_length=80, blank=True)
    sort_order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["sort_order", "name_en"]

    def __str__(self):
        return self.name_en


class MenuItem(models.Model):
    AVAILABILITY = [
        ("AVAILABLE", "Available"),
        ("TEMPORARILY_UNAVAILABLE", "Temporarily Unavailable"),
        ("OUT_OF_STOCK", "Out of Stock"),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    restaurant = models.ForeignKey(Restaurant, on_delete=models.CASCADE, related_name="menu_items")
    category = models.ForeignKey(MenuCategory, on_delete=models.CASCADE, related_name="items")
    name_en = models.CharField(max_length=150)
    name_sw = models.CharField(max_length=150, blank=True)
    description_en = models.TextField(blank=True)
    description_sw = models.TextField(blank=True)
    ingredients = models.TextField(blank=True, help_text="Viungo vya chakula hiki")
    nutrition_info = models.TextField(blank=True, help_text="Taarifa za virutubisho (mfano: Protini, Wanga)")
    image = models.ImageField(upload_to="menu/", blank=True, null=True)
    price = models.DecimalField(max_digits=12, decimal_places=2)
    prep_minutes = models.PositiveIntegerField(default=10)
    station = models.ForeignKey("KitchenStation", on_delete=models.SET_NULL, null=True, blank=True)
    availability = models.CharField(max_length=25, choices=AVAILABILITY, default="AVAILABLE")
    active = models.BooleanField(default=True)

    class Meta:
        ordering = ["name_en"]

    def __str__(self):
        return self.name_en


class MenuItemVariant(models.Model):
    item = models.ForeignKey(MenuItem, on_delete=models.CASCADE, related_name="variants")
    name = models.CharField(max_length=50)
    price_delta = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    active = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.item.name_en} - {self.name}"


class KitchenStation(models.Model):
    restaurant = models.ForeignKey(Restaurant, on_delete=models.CASCADE, related_name="kitchen_stations")
    name = models.CharField(max_length=80)

    def __str__(self):
        return f"{self.restaurant.name} - {self.name}"


class DiningSession(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    restaurant = models.ForeignKey(Restaurant, on_delete=models.CASCADE, related_name="sessions")
    table = models.ForeignKey(RestaurantTable, on_delete=models.CASCADE, related_name="sessions")
    status = models.CharField(max_length=20, default="OPEN")
    opened_at = models.DateTimeField(auto_now_add=True)
    closed_at = models.DateTimeField(null=True, blank=True)


class Order(models.Model):
    STATUS = [
        ("DRAFT", "Draft"), ("SUBMITTED", "Submitted"), ("ACCEPTED", "Accepted"),
        ("PREPARING", "Preparing"), ("READY", "Ready"), ("SERVED", "Served"),
        ("COMPLETED", "Completed"), ("CANCELLED", "Cancelled"),
    ]
    PAYMENT_STATUS = [
        ("PENDING", "Pending"), ("PARTIALLY_PAID", "Partially Paid"),
        ("PAID", "Paid"), ("REFUNDED", "Refunded"),
    ]
    TYPES = [("DINE_IN", "Dine-In"), ("TAKEAWAY", "Takeaway")]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    order_number = models.CharField(max_length=30, unique=True)
    restaurant = models.ForeignKey(Restaurant, on_delete=models.CASCADE, related_name="orders")
    table = models.ForeignKey(RestaurantTable, on_delete=models.SET_NULL, null=True, blank=True)
    session = models.ForeignKey(DiningSession, on_delete=models.SET_NULL, null=True, blank=True, related_name="orders")
    customer_session = models.ForeignKey("CustomerSession", on_delete=models.SET_NULL, null=True, blank=True, related_name="orders")
    customer_name = models.CharField(max_length=120, blank=True)
    customer_phone = models.CharField(max_length=20, blank=True)
    type = models.CharField(max_length=20, choices=TYPES, default="DINE_IN")
    status = models.CharField(max_length=20, choices=STATUS, default="SUBMITTED")
    payment_status = models.CharField(max_length=20, choices=PAYMENT_STATUS, default="PENDING")
    subtotal = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    tax_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    service_charge = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    discount_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    total_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    notes = models.TextField(blank=True)
    delivery_address = models.TextField(blank=True)
    delivery_lat = models.DecimalField(max_digits=10, decimal_places=7, null=True, blank=True)
    delivery_lng = models.DecimalField(max_digits=10, decimal_places=7, null=True, blank=True)
    scheduled_for = models.DateTimeField(null=True, blank=True, help_text="Muda wa kula/kuagiza (pre-order)")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["restaurant", "status", "created_at"]),
            models.Index(fields=["session"]),
            models.Index(fields=["scheduled_for"]),
        ]

    def __str__(self):
        return self.order_number

    @staticmethod
    def next_order_number(restaurant):
        from django.db import transaction
        from django.db.models import Max
        year = timezone.now().year
        prefix = f"ORD-{year}-"
        with transaction.atomic():
            Restaurant.objects.select_for_update().get(pk=restaurant.pk)
            last = Order.objects.filter(
                restaurant=restaurant, order_number__startswith=prefix
            ).aggregate(m=Max("order_number"))["m"]
        n = int(last.split("-")[-1]) + 1 if last else 1
        return f"{prefix}{str(n).zfill(6)}"


class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name="items")
    item = models.ForeignKey(MenuItem, on_delete=models.PROTECT)
    variant = models.ForeignKey(MenuItemVariant, on_delete=models.SET_NULL, null=True, blank=True)
    name_snapshot = models.CharField(max_length=150)
    unit_price = models.DecimalField(max_digits=12, decimal_places=2)
    quantity = models.PositiveIntegerField()
    line_total = models.DecimalField(max_digits=12, decimal_places=2)
    notes = models.CharField(max_length=500, blank=True)


class OrderStatusHistory(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name="status_history")
    from_status = models.CharField(max_length=20, blank=True)
    to_status = models.CharField(max_length=20)
    changed_by = models.CharField(max_length=150, blank=True)
    reason = models.CharField(max_length=255, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)


class Payment(models.Model):
    METHODS = [
        ("CASH", "Cash"), ("M_PESA", "M-Pesa"), ("AIRTEL", "Airtel Money"),
        ("MIXX", "Mixx by Yas"), ("HALOPESA", "HaloPesa"), ("CARD", "Card"),
    ]
    STATUS = [
        ("PENDING", "Pending"), ("INITIATED", "Initiated"), ("PAID", "Paid"),
        ("FAILED", "Failed"), ("REFUNDED", "Refunded"),
    ]

    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name="payments")
    restaurant = models.ForeignKey(Restaurant, on_delete=models.CASCADE)
    method = models.CharField(max_length=20, choices=METHODS)
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    status = models.CharField(max_length=20, choices=STATUS, default="PENDING")
    provider_ref = models.CharField(max_length=120, blank=True)
    confirmed_by = models.CharField(max_length=150, blank=True)
    confirmed_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
# ═══════════════════════════════════════════════════
# CUSTOMER, NOTIFICATION, AUDIT (Phase B)
# ═══════════════════════════════════════════════════
    azampay_external_id = models.CharField(max_length=64, blank=True, null=True, db_index=True)

class Customer(models.Model):
    restaurant = models.ForeignKey(Restaurant, on_delete=models.CASCADE, related_name="customers")
    name = models.CharField(max_length=120, blank=True)
    phone = models.CharField(max_length=20, blank=True)
    email = models.EmailField(blank=True)
    loyalty_points = models.PositiveIntegerField(default=0)
    total_spent = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    last_order_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-last_order_at", "-created_at"]
        indexes = [models.Index(fields=["restaurant", "phone"])]

    def __str__(self):
        return f"{self.name or 'Mteja'} ({self.phone or 'no phone'})"


class Notification(models.Model):
    restaurant = models.ForeignKey(Restaurant, on_delete=models.CASCADE, related_name="notifications")
    role = models.CharField(max_length=20, blank=True)
    recipient = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True, related_name="notifications")
    title = models.CharField(max_length=150)
    message = models.TextField(blank=True)
    link = models.CharField(max_length=255, blank=True)
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [models.Index(fields=["restaurant", "is_read", "created_at"])]


class AuditLog(models.Model):
    restaurant = models.ForeignKey(Restaurant, on_delete=models.SET_NULL, null=True, blank=True, related_name="audit_logs")
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    user_label = models.CharField(max_length=150, blank=True)
    action = models.CharField(max_length=50)
    entity_type = models.CharField(max_length=50)
    entity_id = models.CharField(max_length=64, blank=True)
    details = models.TextField(blank=True)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [models.Index(fields=["restaurant", "created_at"])]

# ═══════════════════════════════════════════════════
# INVENTORY (Phase C)
# ═══════════════════════════════════════════════════
class InventoryCategory(models.Model):
    restaurant = models.ForeignKey(Restaurant, on_delete=models.CASCADE, related_name="inventory_categories")
    name = models.CharField(max_length=80)

    class Meta:
        verbose_name_plural = "inventory categories"
        ordering = ["name"]

    def __str__(self):
        return self.name


class InventoryItem(models.Model):
    UNIT_CHOICES = [
        ("g", "Gramu"),
        ("kg", "Kilogramu"),
        ("ml", "Mililita"),
        ("l", "Lita"),
        ("pcs", "Vipande"),
    ]

    restaurant = models.ForeignKey(Restaurant, on_delete=models.CASCADE, related_name="inventory_items")
    category = models.ForeignKey(InventoryCategory, on_delete=models.SET_NULL, null=True, blank=True, related_name="items")
    name = models.CharField(max_length=120)
    unit = models.CharField(max_length=10, choices=UNIT_CHOICES, default="pcs")
    current_stock = models.DecimalField(max_digits=14, decimal_places=3, default=0)
    reorder_level = models.DecimalField(max_digits=14, decimal_places=3, default=0)
    unit_cost = models.DecimalField(max_digits=12, decimal_places=2, default=0, help_text="Gharama kwa unit moja")
    active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["name"]
        indexes = [models.Index(fields=["restaurant", "active"])]

    def __str__(self):
        return f"{self.name} ({self.unit})"

    @property
    def is_low_stock(self):
        return self.current_stock <= self.reorder_level

    @property
    def stock_value(self):
        return (self.current_stock or 0) * (self.unit_cost or 0)


class InventoryTransaction(models.Model):
    TYPES = [
        ("OPENING", "Stock ya Kuanzia"),
        ("PURCHASE", "Manunuzi"),
        ("USAGE", "Matumizi (Mauzo)"),
        ("WASTAGE", "Uharibifu"),
        ("ADJUSTMENT", "Marekebisho"),
        ("RETURN", "Kurudisha"),
    ]

    restaurant = models.ForeignKey(Restaurant, on_delete=models.CASCADE, related_name="inventory_transactions")
    item = models.ForeignKey(InventoryItem, on_delete=models.CASCADE, related_name="transactions")
    type = models.CharField(max_length=15, choices=TYPES)
    quantity = models.DecimalField(max_digits=14, decimal_places=3, help_text="Chanya = ongeza, Hasi = punguza")
    unit_cost = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    order = models.ForeignKey(Order, on_delete=models.SET_NULL, null=True, blank=True, related_name="inventory_transactions")
    reference = models.CharField(max_length=120, blank=True)
    notes = models.TextField(blank=True)
    created_by = models.CharField(max_length=150, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [models.Index(fields=["restaurant", "item", "created_at"])]

    def __str__(self):
        return f"{self.item.name} {self.quantity} ({self.type})"


# ═══════════════════════════════════════════════════
# RECIPES (Phase C)
# ═══════════════════════════════════════════════════
class Recipe(models.Model):
    menu_item = models.OneToOneField(MenuItem, on_delete=models.CASCADE, related_name="recipe")
    instructions = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Recipe: {self.menu_item.name_en}"


class RecipeIngredient(models.Model):
    recipe = models.ForeignKey(Recipe, on_delete=models.CASCADE, related_name="ingredients")
    inventory_item = models.ForeignKey(InventoryItem, on_delete=models.PROTECT)
    quantity = models.DecimalField(max_digits=14, decimal_places=3)

    class Meta:
        unique_together = [("recipe", "inventory_item")]

    def __str__(self):
        return f"{self.quantity}{self.inventory_item.unit} {self.inventory_item.name}"


# ═══════════════════════════════════════════════════
# SUPPLIERS & PURCHASES (Phase C)
# ═══════════════════════════════════════════════════
class Supplier(models.Model):
    restaurant = models.ForeignKey(Restaurant, on_delete=models.CASCADE, related_name="suppliers")
    name = models.CharField(max_length=150)
    contact_person = models.CharField(max_length=120, blank=True)
    phone = models.CharField(max_length=20, blank=True)
    email = models.EmailField(blank=True)
    address = models.CharField(max_length=255, blank=True)
    payment_terms = models.CharField(max_length=120, blank=True)
    active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name


class PurchaseOrder(models.Model):
    STATUS = [
        ("DRAFT", "Rasimu"),
        ("SENT", "Imetumwa"),
        ("RECEIVED", "Imepokelewa"),
        ("CANCELLED", "Imeghairiwa"),
    ]

    restaurant = models.ForeignKey(Restaurant, on_delete=models.CASCADE, related_name="purchase_orders")
    supplier = models.ForeignKey(Supplier, on_delete=models.PROTECT, related_name="purchase_orders")
    po_number = models.CharField(max_length=30, unique=True)
    status = models.CharField(max_length=20, choices=STATUS, default="DRAFT")
    notes = models.TextField(blank=True)
    total_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    created_by = models.CharField(max_length=150, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    received_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return self.po_number

    @staticmethod
    def next_number(restaurant):
        from django.db import transaction
        from django.db.models import Max
        year = timezone.now().year
        prefix = f"PO-{year}-"
        with transaction.atomic():
            Restaurant.objects.select_for_update().get(pk=restaurant.pk)
            last = PurchaseOrder.objects.filter(
                restaurant=restaurant, po_number__startswith=prefix
            ).aggregate(m=Max("po_number"))["m"]
        n = int(last.split("-")[-1]) + 1 if last else 1
        return f"{prefix}{str(n).zfill(5)}"


class PurchaseOrderItem(models.Model):
    purchase_order = models.ForeignKey(PurchaseOrder, on_delete=models.CASCADE, related_name="items")
    inventory_item = models.ForeignKey(InventoryItem, on_delete=models.PROTECT)
    quantity = models.DecimalField(max_digits=14, decimal_places=3)
    unit_cost = models.DecimalField(max_digits=12, decimal_places=2)

    @property
    def line_total(self):
        return self.quantity * self.unit_cost


# ═══════════════════════════════════════════════════
# EXPENSES (Phase C)
# ═══════════════════════════════════════════════════
class ExpenseCategory(models.Model):
    restaurant = models.ForeignKey(Restaurant, on_delete=models.CASCADE, related_name="expense_categories")
    name = models.CharField(max_length=80)

    class Meta:
        verbose_name_plural = "expense categories"
        ordering = ["name"]

    def __str__(self):
        return self.name


class Expense(models.Model):
    STATUS = [
        ("PENDING", "Inasubiri Idhini"),
        ("APPROVED", "Imeidhinishwa"),
        ("REJECTED", "Imekataliwa"),
    ]

    restaurant = models.ForeignKey(Restaurant, on_delete=models.CASCADE, related_name="expenses")
    category = models.ForeignKey(ExpenseCategory, on_delete=models.PROTECT, related_name="expenses")
    description = models.CharField(max_length=255)
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    expense_date = models.DateField()
    payment_method = models.CharField(max_length=30, default="CASH")
    status = models.CharField(max_length=15, choices=STATUS, default="PENDING")
    recorded_by = models.CharField(max_length=150)
    approved_by = models.CharField(max_length=150, blank=True)
    approved_at = models.DateTimeField(null=True, blank=True)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-expense_date", "-created_at"]

    def __str__(self):
        return f"{self.description} – TZS {self.amount}"

# ═══════════════════════════════════════════════════
# CASHIER SHIFTS (Phase D)
# ═══════════════════════════════════════════════════
class CashierShift(models.Model):
    STATUS = [
        ("OPEN", "Wazi"),
        ("CLOSED", "Imefungwa"),
    ]

    restaurant = models.ForeignKey(Restaurant, on_delete=models.CASCADE, related_name="cashier_shifts")
    cashier = models.ForeignKey(User, on_delete=models.PROTECT, related_name="cashier_shifts")
    status = models.CharField(max_length=10, choices=STATUS, default="OPEN")
    opening_cash = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    closing_cash_declared = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    expected_cash = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    variance = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    notes = models.TextField(blank=True)
    opened_at = models.DateTimeField(auto_now_add=True)
    closed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-opened_at"]
        indexes = [models.Index(fields=["restaurant", "status"])]

    def __str__(self):
        return f"Shift {self.cashier.full_name} @ {self.opened_at:%d/%m %H:%M}"

    @property
    def cash_received(self):
        from django.db.models import Sum
        total = Payment.objects.filter(
            restaurant=self.restaurant,
            method="CASH",
            status="PAID",
            confirmed_at__gte=self.opened_at,
            confirmed_at__lte=self.closed_at or timezone.now(),
        ).aggregate(s=Sum("amount"))["s"] or 0
        return total


class CashMovement(models.Model):
    TYPES = [
        ("IN", "Pesa Imewekwa"),
        ("OUT", "Pesa Imetolewa"),
    ]

    shift = models.ForeignKey(CashierShift, on_delete=models.CASCADE, related_name="movements")
    type = models.CharField(max_length=5, choices=TYPES)
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    reason = models.CharField(max_length=255)
    created_by = models.CharField(max_length=150)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]


# ═══════════════════════════════════════════════════
# PAYMENT PROVIDER CONFIG (Phase D)
# ═══════════════════════════════════════════════════
class PaymentProviderConfig(models.Model):
    restaurant = models.ForeignKey(Restaurant, on_delete=models.CASCADE, related_name="payment_configs")
    method = models.CharField(max_length=20)
    enabled = models.BooleanField(default=False)
    api_key = models.CharField(max_length=255, blank=True)
    api_secret = models.CharField(max_length=255, blank=True)
    merchant_id = models.CharField(max_length=120, blank=True)
    callback_url = models.URLField(blank=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = [("restaurant", "method")]

    def __str__(self):
        return f"{self.restaurant.name} – {self.method}"

# ═══════════════════════════════════════════════════
# CUSTOMER SESSION (Phase G) – mteja mmoja kwenye meza
# ═══════════════════════════════════════════════════
class CustomerSession(models.Model):
    """Mteja mmoja (browser mmoja) kwenye meza. Inaruhusu kuagiza mara nyingi."""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    token = models.UUIDField(default=uuid.uuid4, unique=True, editable=False)
    dining_session = models.ForeignKey(
        DiningSession, on_delete=models.CASCADE, related_name="customer_sessions"
    )
    table = models.ForeignKey(RestaurantTable, on_delete=models.CASCADE, related_name="customer_sessions")
    status = models.CharField(max_length=20, default="ACTIVE")  # ACTIVE | CLOSED
    created_at = models.DateTimeField(auto_now_add=True)
    closed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["dining_session", "status"]),
            models.Index(fields=["token"]),
        ]

    def __str__(self):
        return f"CS {self.token.hex[:8]} @ {self.table.label}"

# ═══════════════════════════════════════════════════
# SMARTPHONE KDS & DEVICES (Spec §6, §13)
# ═══════════════════════════════════════════════════
class Device(models.Model):
    """Registered smartphone/tablet kwa ajili ya KDS, waiter, manager, cashier."""
    TYPES = [
        ("KITCHEN", "Kitchen Display"),
        ("WAITER", "Waiter"),
        ("MANAGER", "Manager"),
        ("CASHIER", "Cashier"),
        ("RECEPTION", "Reception"),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    restaurant = models.ForeignKey(Restaurant, on_delete=models.CASCADE, related_name="devices")
    name = models.CharField(max_length=100, help_text="Mfano: Kitchen Phone 01")
    device_type = models.CharField(max_length=15, choices=TYPES, default="KITCHEN")
    kitchen_station = models.ForeignKey("KitchenStation", on_delete=models.SET_NULL,
                                         null=True, blank=True, related_name="devices")
    assigned_employee = models.ForeignKey(Employee, on_delete=models.SET_NULL,
                                           null=True, blank=True, related_name="devices")
    token = models.UUIDField(default=uuid.uuid4, unique=True, editable=False)
    active = models.BooleanField(default=True)
    sound_enabled = models.BooleanField(default=True)
    dark_mode = models.BooleanField(default=False)
    last_active = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["device_type", "name"]
        indexes = [
            models.Index(fields=["restaurant", "device_type", "active"]),
        ]

    def __str__(self):
        return f"{self.name} ({self.get_device_type_display()})"


class DeviceActivityLog(models.Model):
    """Audit ya kila kifaa kinachogusa mfumo."""
    ACTIONS = [
        ("CONNECT", "Connect"),
        ("HEARTBEAT", "Heartbeat"),
        ("ORDER_ADVANCE", "Order Advance"),
        ("ORDER_VIEW", "Order View"),
        ("DISCONNECT", "Disconnect"),
    ]

    device = models.ForeignKey(Device, on_delete=models.CASCADE, related_name="activity_logs")
    action = models.CharField(max_length=20, choices=ACTIONS)
    order = models.ForeignKey("Order", on_delete=models.SET_NULL, null=True, blank=True)
    metadata = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["device", "-created_at"]),
        ]


class OrderItemStatus(models.Model):
    """Per-item status kwa multi-station kitchen (Spec §3)."""
    STATUS = [
        ("PENDING", "Pending"),
        ("PREPARING", "Preparing"),
        ("READY", "Ready"),
    ]

    order_item = models.OneToOneField("OrderItem", on_delete=models.CASCADE, related_name="station_status")
    status = models.CharField(max_length=15, choices=STATUS, default="PENDING")
    updated_by = models.CharField(max_length=150, blank=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.order_item.name_snapshot}: {self.status}"

# ═══════════════════════════════════════════════════════════════
# LOYALTY & PWA (Customer App Features)
# ═══════════════════════════════════════════════════════════════

class LoyaltyAccount(models.Model):
    restaurant = models.ForeignKey(Restaurant, on_delete=models.CASCADE, related_name="loyalty_accounts")
    customer = models.OneToOneField(Customer, on_delete=models.CASCADE, null=True, blank=True, related_name="loyalty_account")
    phone_number = models.CharField(max_length=20, db_index=True)
    points_balance = models.IntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = [("restaurant", "phone_number")]
        ordering = ["-updated_at"]

    def __str__(self):
        return f"{self.phone_number} ({self.points_balance} pts)"


class LoyaltyTransaction(models.Model):
    TYPES = [("EARNED", "Earned"), ("REDEEMED", "Redeemed"), ("ADJUSTED", "Adjusted")]
    
    account = models.ForeignKey(LoyaltyAccount, on_delete=models.CASCADE, related_name="transactions")
    order = models.ForeignKey(Order, on_delete=models.SET_NULL, null=True, blank=True)
    points = models.IntegerField()  # Positive for earned, negative for redeemed
    transaction_type = models.CharField(max_length=15, choices=TYPES)
    description = models.CharField(max_length=255)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        # Kinga: Kuzuia points kuongezwa mara mbili kwa order moja
        unique_together = [("account", "order", "transaction_type")]

    def __str__(self):
        return f"{self.account.phone_number}: {self.transaction_type} {self.points}"


class PWASubscription(models.Model):
    restaurant = models.ForeignKey(Restaurant, on_delete=models.CASCADE)
    phone_number = models.CharField(max_length=20, db_index=True, blank=True)
    endpoint = models.URLField(max_length=500)
    p256dh = models.CharField(max_length=255)
    auth = models.CharField(max_length=255)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = [("restaurant", "endpoint")]

# ═══════════════════════════════════════════════════════════════
# CUSTOMER ACCOUNT (Mteja — global across restaurants)
# ═══════════════════════════════════════════════════════════════

class CustomerAccountManager(BaseUserManager):
    def create_customer(self, phone, password, full_name, **extra):
        if not phone:
            raise ValueError("Phone required")
        acc = self.model(phone=phone, full_name=full_name, **extra)
        acc.set_password(password)
        acc.save(using=self._db)
        return acc


class CustomerAccount(AbstractBaseUser):
    """Global customer account (across all restaurants)."""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    username = models.CharField(max_length=150, unique=True, null=True, blank=True, db_index=True)
    phone = models.CharField(max_length=20, unique=True, blank=True, null=True, db_index=True)
    email = models.EmailField(blank=True)
    full_name = models.CharField(max_length=150)
    is_active = models.BooleanField(default=True)
    is_verified = models.BooleanField(default=False)
    birthday = models.DateField(null=True, blank=True)
    profile_image = models.ImageField(upload_to="customers/", blank=True, null=True)
    language = models.CharField(max_length=5, default="sw", choices=[("sw","Kiswahili"),("en","English")])
    notif_transactional = models.BooleanField(default=True)
    notif_marketing = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    objects = CustomerAccountManager()

    USERNAME_FIELD = "username"
    REQUIRED_FIELDS = ["full_name"]

    def __str__(self):
        return f"{self.full_name} <{self.phone}>"

# ═══════════════════════════════════════════════════════════════
# CUSTOMER PREFERENCE (Bila auth — session-based)
# ═══════════════════════════════════════════════════════════════

class CustomerPreference(models.Model):
    """Inahifadhi maswai ya mteja kwa session ya browser (bila akaunti)."""
    MEAL_CHOICES = [
        ("BREAKFAST", "Breakfast"),
        ("LUNCH", "Lunch"),
        ("DINNER", "Dinner"),
    ]

    session_key = models.CharField(max_length=64, unique=True, db_index=True)
    device_id = models.CharField(max_length=64, blank=True, db_index=True)
    full_name = models.CharField(max_length=150, blank=True)
    phone = models.CharField(max_length=20, blank=True)
    preferred_meal_type = models.CharField(max_length=20, choices=MEAL_CHOICES, default="LUNCH")
    preferred_eat_time = models.TimeField(null=True, blank=True)
    daily_budget = models.DecimalField(max_digits=12, decimal_places=2, default=0, help_text="Bajeti ya kila siku (TZS)")
    saved_address = models.TextField(blank=True, default="", help_text="Anwani ya nyumbani (mfano: Tanzania, Arusha, Ngarenaro, Kituo cha Polisi)")
    saved_latitude = models.DecimalField(max_digits=10, decimal_places=7, null=True, blank=True)
    saved_longitude = models.DecimalField(max_digits=10, decimal_places=7, null=True, blank=True)
    language = models.CharField(
        max_length=5, default="sw",
        choices=[("sw", "Kiswahili"), ("en", "English")],
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-updated_at"]

    def __str__(self):
        return f"{self.full_name or 'Mgeni'} ({self.phone or 'no phone'})"

# ═══════════════════════════════════════════════════════════════
# SERVICE AREAS / QUEUE / DELIVERY (Awamu B+)
# ═══════════════════════════════════════════════════════════════

class ServiceArea(models.Model):
    """Eneo maarufu la delivery (Mikocheni, Masaki, Kariakoo...)."""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=100, unique=True)
    latitude = models.DecimalField(max_digits=10, decimal_places=7)
    longitude = models.DecimalField(max_digits=10, decimal_places=7)
    radius_km = models.DecimalField(max_digits=5, decimal_places=2, default=3)
    active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name


class QueueTicket(models.Model):
    """Nafasi ya mteja kwenye foleni (dakika 15 hold)."""
    STATUS_CHOICES = [
        ("HOLDING", "Inashikilia"),
        ("CONVERTED", "Imegeuzwa oda"),
        ("EXPIRED", "Imeisha muda"),
        ("CANCELLED", "Imeachwa"),
    ]
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    restaurant = models.ForeignKey(Restaurant, on_delete=models.CASCADE, related_name="queue_tickets")
    phone = models.CharField(max_length=20)
    customer_name = models.CharField(max_length=150, blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="HOLDING")
    expires_at = models.DateTimeField()
    customer_session = models.CharField(max_length=64, blank=True, db_index=True)
    points_awarded = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    @property
    def is_active(self):
        return self.status == "HOLDING" and self.expires_at > timezone.now()

    @property
    def seconds_remaining(self):
        delta = self.expires_at - timezone.now()
        return max(0, int(delta.total_seconds()))


class DeliveryRequest(models.Model):
    """Ombi la delivery — lina GPS na eneo maarufu."""
    STATUS_CHOICES = [
        ("PENDING", "Inasubiri"),
        ("ACCEPTED", "Imekubaliwa"),
        ("EXPIRED", "Imeisha muda"),
        ("CANCELLED", "Imeachwa"),
    ]
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    restaurant = models.ForeignKey(Restaurant, on_delete=models.CASCADE, related_name="delivery_requests")
    phone = models.CharField(max_length=20)
    customer_name = models.CharField(max_length=150, blank=True)
    address_text = models.TextField()
    latitude = models.DecimalField(max_digits=10, decimal_places=7, null=True, blank=True)
    longitude = models.DecimalField(max_digits=10, decimal_places=7, null=True, blank=True)
    service_area = models.ForeignKey(ServiceArea, on_delete=models.SET_NULL, null=True, blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="PENDING")
    expires_at = models.DateTimeField()
    customer_session = models.CharField(max_length=64, blank=True, db_index=True)
    points_awarded = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

# ═══════════════════════════════════════════════════════════════
# VERIFIED CREDIBILITY & STAFF REWARDS
# ═══════════════════════════════════════════════════════════════

class Rating(models.Model):
    """Verified customer rating (only after COMPLETED order)."""
    order = models.OneToOneField(Order, on_delete=models.CASCADE, related_name="rating")
    restaurant = models.ForeignKey(Restaurant, on_delete=models.CASCADE, related_name="ratings")
    customer_phone = models.CharField(max_length=20, blank=True, db_index=True)
    employee = models.ForeignKey("Employee", on_delete=models.SET_NULL, null=True, blank=True, related_name="ratings_received")

    food_quality = models.PositiveSmallIntegerField(choices=[(i, i) for i in range(1, 6)])
    cleanliness = models.PositiveSmallIntegerField(choices=[(i, i) for i in range(1, 6)])
    staff_service = models.PositiveSmallIntegerField(choices=[(i, i) for i in range(1, 6)])
    comment = models.TextField(blank=True, max_length=500)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["restaurant", "-created_at"]),
            models.Index(fields=["employee", "-created_at"]),
        ]

    @property
    def avg_score(self):
        return round((self.food_quality + self.cleanliness + self.staff_service) / 3, 2)

    def __str__(self):
        return f"Rating for {self.order.order_number}: {self.avg_score}/5"


class RestaurantCredibility(models.Model):
    """Aggregated credibility per restaurant."""
    restaurant = models.OneToOneField(Restaurant, on_delete=models.CASCADE, related_name="credibility")
    total_reviews = models.PositiveIntegerField(default=0)
    avg_food_quality = models.DecimalField(max_digits=3, decimal_places=2, default=0)
    avg_cleanliness = models.DecimalField(max_digits=3, decimal_places=2, default=0)
    avg_staff_service = models.DecimalField(max_digits=3, decimal_places=2, default=0)
    overall_score = models.DecimalField(max_digits=3, decimal_places=2, default=0)
    badges = models.JSONField(default=list, blank=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.restaurant.name}: {self.overall_score}/5 ({self.total_reviews} reviews)"


class StaffPerformance(models.Model):
    """Periodic staff performance (weekly/monthly/quarterly)."""
    PERIOD_TYPES = [("WEEK", "Wiki"), ("MONTH", "Mwezi"), ("QUARTER", "Robo Mwaka")]

    employee = models.ForeignKey("Employee", on_delete=models.CASCADE, related_name="performance_records")
    restaurant = models.ForeignKey(Restaurant, on_delete=models.CASCADE, related_name="staff_performances")
    period_type = models.CharField(max_length=20, choices=PERIOD_TYPES)
    period_start = models.DateField()
    period_end = models.DateField()

    total_ratings = models.PositiveIntegerField(default=0)
    avg_staff_service = models.DecimalField(max_digits=3, decimal_places=2, default=0)
    badges = models.JSONField(default=list, blank=True)
    reward_issued = models.CharField(max_length=200, blank=True, help_text="Mfano: TZS 50,000 bonus")
    reward_issued_at = models.DateTimeField(null=True, blank=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-period_start", "-avg_staff_service"]
        unique_together = [("employee", "period_type", "period_start")]

    def __str__(self):
        return f"{self.employee.user.full_name} ({self.period_type}): {self.avg_staff_service}/5"


# ═══════════════════════════════════════════════════════════════
# LANDING PAGE & INSTALLATION REQUESTS
# ═══════════════════════════════════════════════════════════════

class InstallationRequest(models.Model):
    BUSINESS_TYPES = [
        ("RESTAURANT", "Restaurant"),
        ("CAFE", "Cafe"),
        ("HOTEL_RESTAURANT", "Hotel Restaurant"),
        ("FAST_FOOD", "Fast Food"),
        ("BAR_RESTAURANT", "Bar & Restaurant"),
        ("BAKERY", "Bakery"),
        ("OTHER", "Other"),
    ]
    TABLE_RANGES = [
        ("1-10", "1-10 tables"),
        ("11-20", "11-20 tables"),
        ("21-40", "21-40 tables"),
        ("41-60", "41-60 tables"),
        ("61-100", "61-100 tables"),
        ("100+", "More than 100 tables"),
    ]
    BRANCH_RANGES = [
        ("SINGLE", "Single branch"),
        ("2-5", "2-5 branches"),
        ("5+", "More than 5 branches"),
    ]
    POSITIONS = [
        ("OWNER", "Owner"),
        ("MANAGER", "Manager"),
        ("DIRECTOR", "Director"),
        ("REPRESENTATIVE", "Authorized Representative"),
        ("OTHER", "Other"),
    ]
    CONTACT_METHODS = [
        ("PHONE", "Phone Call"),
        ("WHATSAPP", "WhatsApp"),
        ("EMAIL", "Email"),
    ]
    PACKAGES = [
        ("STARTER", "Starter"),
        ("PROFESSIONAL", "Professional"),
        ("PREMIUM", "Premium"),
        ("NOT_SURE", "Not Sure - Recommend"),
    ]
    EQUIPMENT_PREFS = [
        ("SUPPLY", "TanzaTech Supplies Equipment"),
        ("EXISTING", "I Have Equipment"),
        ("ADVICE", "Need Advice"),
    ]
    CONTACT_TIMES = [
        ("MORNING", "Morning"),
        ("AFTERNOON", "Afternoon"),
        ("EVENING", "Evening"),
        ("FLEXIBLE", "Flexible"),
    ]
    STATUSES = [
        ("PENDING_REVIEW", "Pending Review"),
        ("UNDER_REVIEW", "Under Review"),
        ("CONTACTED", "Contacted"),
        ("SITE_VISIT", "Site Visit Scheduled"),
        ("QUOTATION_PREP", "Quotation Preparation"),
        ("QUOTATION_SENT", "Quotation Sent"),
        ("AWAITING_APPROVAL", "Awaiting Customer Approval"),
        ("APPROVED", "Approved"),
        ("INSTALLATION_SCHEDULED", "Installation Scheduled"),
        ("INSTALLATION_PROGRESS", "Installation in Progress"),
        ("INSTALLED", "Installed"),
        ("REJECTED", "Rejected"),
        ("CANCELLED", "Cancelled"),
    ]

    request_reference = models.CharField(max_length=30, unique=True, db_index=True)
    business_name = models.CharField(max_length=200)
    business_type = models.CharField(max_length=30, choices=BUSINESS_TYPES)
    country = models.CharField(max_length=100, default="Tanzania")
    number_of_tables_range = models.CharField(max_length=30, choices=TABLE_RANGES)
    number_of_branches = models.CharField(max_length=30, choices=BRANCH_RANGES)
    requested_services = models.TextField(blank=True)
    region = models.CharField(max_length=100)
    city = models.CharField(max_length=100)
    district = models.CharField(max_length=100, blank=True)
    ward = models.CharField(max_length=100, blank=True)
    street = models.CharField(max_length=200)
    building_or_plot_number = models.CharField(max_length=100, blank=True)
    physical_address = models.TextField()
    nearby_landmark = models.CharField(max_length=200)
    google_maps_url = models.URLField(blank=True)
    contact_full_name = models.CharField(max_length=200)
    contact_position = models.CharField(max_length=30, choices=POSITIONS)
    primary_phone = models.CharField(max_length=30)
    whatsapp_phone = models.CharField(max_length=30, blank=True)
    whatsapp_same_as_primary = models.BooleanField(default=False)
    email = models.EmailField()
    alternative_phone = models.CharField(max_length=30, blank=True)
    preferred_contact_method = models.CharField(max_length=20, choices=CONTACT_METHODS)
    preferred_package = models.CharField(max_length=30, choices=PACKAGES)
    equipment_preference = models.CharField(max_length=30, choices=EQUIPMENT_PREFS)
    preferred_installation_date = models.DateField(null=True, blank=True)
    preferred_contact_time = models.CharField(max_length=20, choices=CONTACT_TIMES, blank=True)
    additional_requirements = models.TextField(blank=True)
    status = models.CharField(max_length=30, choices=STATUSES, default="PENDING_REVIEW", db_index=True)
    assigned_admin = models.ForeignKey("User", null=True, blank=True, on_delete=models.SET_NULL, related_name="assigned_requests")
    converted_restaurant = models.ForeignKey("Restaurant", null=True, blank=True, on_delete=models.SET_NULL, related_name="source_request")
    submitted_at = models.DateTimeField(auto_now_add=True, db_index=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-submitted_at"]

    def __str__(self):
        return self.request_reference + " - " + self.business_name

    def save(self, *args, **kwargs):
        if not self.request_reference:
            from django.utils import timezone
            year = timezone.now().year
            last = InstallationRequest.objects.filter(
                request_reference__startswith="INST-" + str(year) + "-"
            ).count()
            self.request_reference = "INST-" + str(year) + "-" + str(last + 1).zfill(5)
        super().save(*args, **kwargs)


class InstallationRequestConsent(models.Model):
    request = models.OneToOneField(InstallationRequest, on_delete=models.CASCADE, related_name="consent")
    terms_accepted = models.BooleanField(default=False)
    privacy_acknowledged = models.BooleanField(default=False)
    marketing_consent = models.BooleanField(default=False)
    consent_timestamp = models.DateTimeField(auto_now_add=True)
    terms_version = models.CharField(max_length=20, default="1.0")
    privacy_version = models.CharField(max_length=20, default="1.0")


class InstallationRequestNote(models.Model):
    request = models.ForeignKey(InstallationRequest, on_delete=models.CASCADE, related_name="notes")
    admin = models.ForeignKey("User", on_delete=models.SET_NULL, null=True)
    note = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]


class InstallationRequestStatusHistory(models.Model):
    request = models.ForeignKey(InstallationRequest, on_delete=models.CASCADE, related_name="status_history")
    previous_status = models.CharField(max_length=30, blank=True)
    new_status = models.CharField(max_length=30)
    changed_by = models.ForeignKey("User", on_delete=models.SET_NULL, null=True)
    change_reason = models.TextField(blank=True)
    changed_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-changed_at"]


class DemoRequest(models.Model):
    DEMO_METHODS = [
        ("ONLINE", "Online Demo"),
        ("PHYSICAL", "Physical Demo"),
        ("PHONE", "Phone Consultation"),
    ]
    STATUSES = [
        ("NEW", "New"),
        ("CONTACTED", "Contacted"),
        ("SCHEDULED", "Scheduled"),
        ("COMPLETED", "Completed"),
        ("CANCELLED", "Cancelled"),
    ]
    request_reference = models.CharField(max_length=30, unique=True, db_index=True)
    full_name = models.CharField(max_length=200)
    business_name = models.CharField(max_length=200)
    country = models.CharField(max_length=100, default="Tanzania")
    phone = models.CharField(max_length=30)
    email = models.EmailField()
    preferred_demo_method = models.CharField(max_length=20, choices=DEMO_METHODS)
    preferred_date = models.DateField(null=True, blank=True)
    additional_message = models.TextField(blank=True)
    status = models.CharField(max_length=20, choices=STATUSES, default="NEW")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return self.request_reference + " - " + self.business_name

    def save(self, *args, **kwargs):
        if not self.request_reference:
            from django.utils import timezone
            year = timezone.now().year
            last = DemoRequest.objects.filter(
                request_reference__startswith="DEMO-" + str(year) + "-"
            ).count()
            self.request_reference = "DEMO-" + str(year) + "-" + str(last + 1).zfill(5)
        super().save(*args, **kwargs)


class LandingPageSettings(models.Model):
    brand_logo = models.ImageField(upload_to="landing/", blank=True, null=True)
    hero_title = models.CharField(max_length=200, default="Run Your Restaurant Smarter. Serve Your Customers Better.")
    hero_description = models.TextField(default="Manage your restaurant operations from one powerful digital platform.")
    contact_email = models.EmailField(default="info@tanzatech.app")
    contact_phone = models.CharField(max_length=30, blank=True, default="")
    whatsapp_number = models.CharField(max_length=30, blank=True, default="")
    business_address = models.CharField(max_length=300, default="Tanzania")
    pricing_visibility = models.BooleanField(default=True)
    starter_setup_fee = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    starter_monthly_fee = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    starter_features = models.TextField(blank=True, default="Digital menu\nQR ordering\nBasic reports")
    professional_setup_fee = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    professional_monthly_fee = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    professional_features = models.TextField(blank=True, default="Everything in Starter\nKitchen Display\nPOS & Cashier\nInventory\nStaff management")
    premium_setup_fee = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    premium_monthly_fee = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    premium_features = models.TextField(blank=True, default="Everything in Professional\nMulti-branch\nAdvanced reports\nPriority support")
    updated_at = models.DateTimeField(auto_now=True)

    def save(self, *args, **kwargs):
        self.pk = 1
        super().save(*args, **kwargs)

# ═══════════════════════════════════════════════════════════════
# MATCH DAY MODE (AFCON / Sports Viewing)
# ═══════════════════════════════════════════════════════════════