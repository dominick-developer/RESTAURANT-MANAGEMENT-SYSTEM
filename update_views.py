import re

path = "core/views.py"
content = open(path, encoding="utf-8").read()

# 1. Update menu_item_create
old_create = '''    if request.method == "POST":
        form = MenuItemForm(request.POST, restaurant=restaurant)
        if form.is_valid():
            item = form.save(commit=False)
            item.restaurant = restaurant
            item.save()
            log_action(request.user, restaurant, "CREATE", "MenuItem", entity_id=item.id, details=f"Bidhaa {item.name_en}", request=request)
            messages.success(request, f"Bidhaa {item.name_en} imeongezwa.")
            return redirect("menu_view")
    else:
        form = MenuItemForm(restaurant=restaurant)'''

new_create = '''    if request.method == "POST":
        form = MenuItemForm(request.POST, request.FILES, restaurant=restaurant)
        if form.is_valid():
            item = form.save(commit=False)
            item.restaurant = restaurant
            item.save()
            log_action(request.user, restaurant, "CREATE", "MenuItem", entity_id=item.id, details=f"Bidhaa {item.name_en}", request=request)
            messages.success(request, f"✓ Bidhaa '{item.name_en}' imeongezwa kwenye menyu.")
            return redirect("menu_view")
    else:
        form = MenuItemForm(restaurant=restaurant)'''

if old_create in content:
    content = content.replace(old_create, new_create)
    print("OK: menu_item_create imesasishwa")

# 2. Update menu_item_edit
old_edit = '''    if request.method == "POST":
        form = MenuItemForm(request.POST, instance=item, restaurant=restaurant)
        if form.is_valid():
            form.save()
            log_action(request.user, restaurant, "UPDATE", "MenuItem", entity_id=item.id, details=f"Bidhaa {item.name_en} imebadilishwa", request=request)
            messages.success(request, f"Bidhaa {item.name_en} imehifadhiwa.")
            return redirect("menu_view")
    else:
        form = MenuItemForm(instance=item, restaurant=restaurant)'''

new_edit = '''    if request.method == "POST":
        form = MenuItemForm(request.POST, request.FILES, instance=item, restaurant=restaurant)
        if form.is_valid():
            form.save()
            log_action(request.user, restaurant, "UPDATE", "MenuItem", entity_id=item.id, details=f"Bidhaa {item.name_en} imebadilishwa", request=request)
            messages.success(request, f"✓ Bidhaa '{item.name_en}' imehifadhiwa.")
            return redirect("menu_view")
    else:
        form = MenuItemForm(instance=item, restaurant=restaurant)'''

if old_edit in content:
    content = content.replace(old_edit, new_edit)
    print("OK: menu_item_edit imesasishwa")

open(path, "w", encoding="utf-8").write(content)