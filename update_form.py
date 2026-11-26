import re

path = "core/forms.py"
content = open(path, encoding="utf-8").read()

# Find and replace the MenuItemForm class
old_form = '''class MenuItemForm(forms.ModelForm):
    class Meta:
        model = MenuItem
        fields = [
            "category", "name_en", "name_sw", "description_en", "description_sw",
            "price", "prep_minutes", "station", "availability", "active",
        ]

    def __init__(self, *args, restaurant=None, **kwargs):
        super().__init__(*args, **kwargs)
        if restaurant:
            self.fields["category"].queryset = restaurant.categories.all()
            self.fields["station"].queryset = restaurant.kitchen_stations.all()
        _style(self.fields)'''

new_form = '''class MenuItemForm(forms.ModelForm):
    class Meta:
        model = MenuItem
        fields = [
            "category",
            "name_en", "name_sw",
            "description_en", "description_sw",
            "image",
            "price", "prep_minutes", "station",
            "availability", "active",
        ]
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
        return image'''

if old_form in content:
    content = content.replace(old_form, new_form)
    open(path, "w", encoding="utf-8").write(content)
    print("OK: MenuItemForm imesasishwa (image + validation)")
else:
    print("WARN: MenuItemForm haikupatikana kwa exact match – angalia manually")