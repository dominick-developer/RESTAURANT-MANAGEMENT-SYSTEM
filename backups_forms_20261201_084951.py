from django import forms
from .models import (
    Restaurant, RestaurantSettings, RestaurantTable, MenuItem, DiningArea, KitchenStation,
)

INPUT_CLASS = "w-full border rounded-lg px-3 py-2 focus:ring-2 focus:ring-orange-400 outline-none"


def _style(fields):
    for f in fields.values():
        existing = f.widget.attrs.get("class", "")
        f.widget.attrs["class"] = f"{existing} {INPUT_CLASS}".strip()


class RestaurantForm(forms.ModelForm):
    class Meta:
        model = Restaurant
        fields = ["name", "description", "address", "region", "district", "phone", "email"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        _style(self.fields)


class SettingsForm(forms.ModelForm):
    class Meta:
        model = RestaurantSettings
        fields = ["tax_pct", "service_charge_pct", "require_payment_first", "allow_guest_checkout"]
        widgets = {
            "tax_pct": forms.NumberInput(attrs={"step": "0.01"}),
            "service_charge_pct": forms.NumberInput(attrs={"step": "0.01"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        _style(self.fields)


class TableForm(forms.ModelForm):
    class Meta:
        model = RestaurantTable
        fields = ["label", "capacity", "area", "status"]

    def __init__(self, *args, restaurant=None, **kwargs):
        super().__init__(*args, **kwargs)
        if restaurant:
            self.fields["area"].queryset = restaurant.areas.all()
        _style(self.fields)


class MenuItemForm(forms.ModelForm):
    class Meta:
        model = MenuItem
        fields = [
            "category",
            "name_en", "name_sw",
            "description_en", "description_sw",
            "image",
            "price", "prep_minutes", "station",
            "availability", "active",
        , 'ingredients', 'nutrition_info']
        widgets = {
            "description_en": forms.Textarea(attrs={"rows": 3, "placeholder": "Short description in English..."}),
            "description_sw": forms.Textarea(attrs={"rows": 3, "placeholder": "Maelezo mafupi kwa Kiswahili..."}),
            "image": forms.FileInput(attrs={"accept": "image/*"}),
            "price": forms.NumberInput(attrs={"step": "0.01", "min": "0"}),
            "prep_minutes": forms.NumberInput(attrs={"min": "1", "max": "240"}),
        }
        labels = {
            "name_en": "Jina (English)",
            "name_sw": "Jina (Kiswahili)",
            "description_en": "Maelezo (English)",
            "description_sw": "Maelezo (Kiswahili)",
            "image": "Picha ya Chakula",
            "price": "Bei (TZS)",
            "prep_minutes": "Muda wa Kupika (dakika)",
            "station": "Jiko / Station",
            "availability": "Upatikanaji",
            "active": "Inaonekana kwenye Menyu",
        }

    def __init__(self, *args, restaurant=None, **kwargs):
        super().__init__(*args, **kwargs)
        if restaurant:
            self.fields["category"].queryset = restaurant.categories.all().order_by("sort_order", "name_en")
            self.fields["station"].queryset = restaurant.kitchen_stations.all()
            if not self.fields["category"].queryset.exists():
                self.fields["category"].empty_label = "⚠️ Ongeza kundi kwanza"
        _style(self.fields)

    def clean_image(self):
        image = self.cleaned_data.get("image")
        if image and hasattr(image, "size"):
            if image.size > 5 * 1024 * 1024:
                raise forms.ValidationError("Picha ni kubwa sana. Ukubwa wa juu ni 5MB.")
            if hasattr(image, "content_type") and not image.content_type.startswith("image/"):
                raise forms.ValidationError("Faili lazima liwe picha (JPG, PNG, WEBP).")
        return image
# ═══════════════════════════════════════════════════
# PHASE C FORMS
# ═══════════════════════════════════════════════════
from .models import (
    InventoryItem, InventoryTransaction, Recipe, RecipeIngredient,
    Supplier, PurchaseOrder, PurchaseOrderItem, Expense, ExpenseCategory,
)


class InventoryItemForm(forms.ModelForm):
    class Meta:
        model = InventoryItem
        fields = ["category", "name", "unit", "current_stock", "reorder_level", "unit_cost", "active"]

    def __init__(self, *args, restaurant=None, **kwargs):
        super().__init__(*args, **kwargs)
        if restaurant:
            self.fields["category"].queryset = restaurant.inventory_categories.all()
        _style(self.fields)


class InventoryTransactionForm(forms.ModelForm):
    class Meta:
        model = InventoryTransaction
        fields = ["item", "type", "quantity", "unit_cost", "reference", "notes"]
        widgets = {
            "notes": forms.Textarea(attrs={"rows": 2}),
        }
        help_texts = {
            "quantity": "Chanya (+)= ongeza, Hasi (−)= punguza",
        }

    def __init__(self, *args, restaurant=None, **kwargs):
        super().__init__(*args, **kwargs)
        if restaurant:
            self.fields["item"].queryset = restaurant.inventory_items.filter(active=True)
        _style(self.fields)


class SupplierForm(forms.ModelForm):
    class Meta:
        model = Supplier
        fields = ["name", "contact_person", "phone", "email", "address", "payment_terms", "active"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        _style(self.fields)


class ExpenseForm(forms.ModelForm):
    class Meta:
        model = Expense
        fields = ["category", "description", "amount", "expense_date", "payment_method", "notes"]
        widgets = {
            "expense_date": forms.DateInput(attrs={"type": "date"}),
            "notes": forms.Textarea(attrs={"rows": 2}),
        }

    def __init__(self, *args, restaurant=None, **kwargs):
        super().__init__(*args, **kwargs)
        if restaurant:
            self.fields["category"].queryset = restaurant.expense_categories.all()
        _style(self.fields)


class RecipeIngredientForm(forms.ModelForm):
    class Meta:
        model = RecipeIngredient
        fields = ["inventory_item", "quantity"]

    def __init__(self, *args, restaurant=None, **kwargs):
        super().__init__(*args, **kwargs)
        if restaurant:
            self.fields["inventory_item"].queryset = restaurant.inventory_items.filter(active=True)
        _style(self.fields)


RecipeIngredientFormSet = forms.inlineformset_factory(
    Recipe, RecipeIngredient,
    form=RecipeIngredientForm,
    extra=3, can_delete=True,
)

# ═══════════════════════════════════════════════════
# PHASE D FORMS
# ═══════════════════════════════════════════════════
from django.contrib.auth import get_user_model
from .models import CashierShift, CashMovement, Employee

User = get_user_model()


class EmployeeCreateForm(forms.Form):
    email = forms.EmailField(label="Barua Pepe")
    full_name = forms.CharField(max_length=150, label="Jina Kamili")
    phone = forms.CharField(max_length=20, required=False, label="Simu")
    role = forms.ChoiceField(choices=Employee.ROLES, label="Cheo")
    password = forms.CharField(widget=forms.PasswordInput, min_length=8, label="Neno la Siri")

    def __init__(self, *args, restaurant=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.restaurant = restaurant
        _style(self.fields)

    def clean_email(self):
        email = self.cleaned_data["email"].lower()
        if User.objects.filter(email=email).exists():
            raise forms.ValidationError("Barua pepe hii tayari imetumika.")
        return email


class EmployeeEditForm(forms.Form):
    full_name = forms.CharField(max_length=150, label="Jina Kamili")
    phone = forms.CharField(max_length=20, required=False, label="Simu")
    role = forms.ChoiceField(choices=Employee.ROLES, label="Cheo")
    status = forms.ChoiceField(choices=[("ACTIVE", "Active"), ("INACTIVE", "Inactive")], label="Hali")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        _style(self.fields)


class ShiftOpenForm(forms.Form):
    opening_cash = forms.DecimalField(max_digits=12, decimal_places=2, min_value=0, label="Pesa ya Kuanzia (TZS)")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        _style(self.fields)


class ShiftCloseForm(forms.Form):
    closing_cash_declared = forms.DecimalField(max_digits=12, decimal_places=2, min_value=0, label="Pesa Uliyohesabu (TZS)")
    notes = forms.CharField(widget=forms.Textarea(attrs={"rows": 2}), required=False, label="Maelezo (si lazima)")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        _style(self.fields)


class CashMovementForm(forms.Form):
    type = forms.ChoiceField(choices=CashMovement.TYPES, label="Aina")
    amount = forms.DecimalField(max_digits=12, decimal_places=2, min_value=0.01, label="Kiasi (TZS)")
    reason = forms.CharField(max_length=255, label="Sababu")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        _style(self.fields)

class MenuCategoryForm(forms.ModelForm):
    class Meta:
        model = MenuCategory
        fields = ["name_en", "name_sw", "sort_order"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        _style(self.fields)
