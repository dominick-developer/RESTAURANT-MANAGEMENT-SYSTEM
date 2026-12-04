from pathlib import Path
import re

p = Path("core/views_customer_app.py")
c = p.read_text(encoding="utf-8")

# ─── 1. Update preorder_checkout: require authentication ───
old_checkout = re.compile(
    r'@require_http_methods\(\["POST"\]\)\ndef preorder_checkout\(request, restaurant_id\):.*?(?=\ndef |@require_http_methods|@login_required|\Z)',
    re.DOTALL
)

new_checkout = '''@require_http_methods(["POST"])
def preorder_checkout(request, restaurant_id):
    from .models import CustomerAccount
    from django.urls import reverse

    # ── STEP 1: Require login (CustomerAccount) ──
    if not request.user.is_authenticated or not isinstance(request.user, CustomerAccount):
        messages.info(request, "Tafadhali jisajili au ingia ili kuweka oda yako.")
        next_url = reverse("customer_app:preorder_cart", kwargs={"restaurant_id": restaurant_id})
        return redirect(f"/signup/customer/?next={next_url}")

    pref = _get_preference(request)
    restaurant = get_object_or_404(Restaurant, id=restaurant_id)
    cart_key = f"cart_app_{restaurant_id}"
    cart = request.session.get(cart_key, {})

    if not cart:
        messages.warning(request, "Cart yako ni tupu.")
        return redirect("customer_app:preorder_menu", restaurant_id=restaurant_id)

    # ── STEP 2: Parse schedule ──
    scheduled_for = None
    sched_str = request.POST.get("scheduled_for", "").strip()
    if sched_str:
        try:
            dt = datetime.strptime(sched_str, "%Y-%m-%dT%H:%M")
            scheduled_for = timezone.make_aware(dt)
        except Exception:
            pass

    order_type = request.POST.get("order_type", "TAKEAWAY")
    if order_type not in ("DINE_IN", "TAKEAWAY"):
        order_type = "TAKEAWAY"

    # ── STEP 3: Build order lines ──
    with transaction.atomic():
        subtotal = Decimal("0")
        lines = []
        for line in cart.values():
            item = MenuItem.objects.filter(id=line["item_id"], restaurant=restaurant).first()
            if not item:
                continue
            unit_price = item.price
            line_total = unit_price * line["quantity"]
            subtotal += line_total
            lines.append({
                "item": item,
                "name": line["name"],
                "unit_price": unit_price,
                "quantity": line["quantity"],
                "line_total": line_total,
            })

        if not lines:
            messages.error(request, "Bidhaa hazipatikani sasa.")
            return redirect("customer_app:preorder_menu", restaurant_id=restaurant_id)

        settings_obj = getattr(restaurant, "settings", None)
        tax = (subtotal * (settings_obj.tax_pct if settings_obj else 0) / 100) if settings_obj else Decimal("0")
        total = subtotal + tax

        # ── STEP 4: Customer name/phone from ACCOUNT (not preference) ──
        customer_name = request.user.full_name or (pref.full_name if pref else "Mteja")
        customer_phone = request.user.phone or (pref.phone if pref else "")

        order = Order.objects.create(
            order_number=Order.next_order_number(restaurant),
            restaurant=restaurant,
            type=order_type,
            status="SUBMITTED",
            payment_status="PENDING",
            subtotal=subtotal,
            tax_amount=tax,
            service_charge=Decimal("0"),
            total_amount=total,
            customer_name=customer_name,
            customer_phone=customer_phone,
            scheduled_for=scheduled_for,
            notes=request.POST.get("notes", ""),
        )

        for l in lines:
            OrderItem.objects.create(
                order=order,
                item=l["item"],
                name_snapshot=l["name"],
                unit_price=l["unit_price"],
                quantity=l["quantity"],
                line_total=l["line_total"],
            )

        OrderStatusHistory.objects.create(
            order=order, to_status="SUBMITTED", changed_by="APP_CUSTOMER"
        )

    request.session[cart_key] = {}
    return redirect("customer_app:order_success", order_id=order.id)


'''

c2 = old_checkout.sub(new_checkout, c, count=1)
if c2 != c:
    c = c2
    print("[OK] preorder_checkout now requires login")
else:
    print("[WARN] preorder_checkout not matched - check manually")

# ─── 2. Update preorder_cart view to pass is_authenticated ───
old_cart = 'return render(request, "core/customer_app/preorder_cart.html", {\n        "preference": pref,\n        "restaurant": restaurant,\n        "cart": cart,\n        "subtotal": subtotal,\n        "tax": tax,\n        "total": total,\n    })'

new_cart = '''from .models import CustomerAccount
    is_logged_in = request.user.is_authenticated and isinstance(request.user, CustomerAccount)

    return render(request, "core/customer_app/preorder_cart.html", {
        "preference": pref,
        "restaurant": restaurant,
        "cart": cart,
        "subtotal": subtotal,
        "tax": tax,
        "total": total,
        "is_logged_in": is_logged_in,
    })'''

if old_cart in c:
    c = c.replace(old_cart, new_cart, 1)
    print("[OK] preorder_cart passes is_logged_in")

p.write_text(c, encoding="utf-8")
print("[OK] views_customer_app.py saved")
