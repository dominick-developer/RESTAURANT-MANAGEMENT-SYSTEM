"""
Apply surgical fixes to existing files.
Uses marker-based replacement for safety.
"""
from pathlib import Path
import re

print("=" * 70)
print("APPLYING FIXES")
print("=" * 70)

# ═══════════════════════════════════════════════
# FIX 1: views_customer.py (order_checkout + pay_now)
# ═══════════════════════════════════════════════
path = Path("core/views_customer.py")
content = path.read_text(encoding="utf-8")
original = content

# ── Fix 1a: order_checkout — remove old adapter block, add pay_now redirect
start_marker = '    # Clear cart\n    request.session[f"cart_{token}"] = {}\n    messages.success(request, f"Oda {order.order_number} imepokelewa!")\n    return redirect("order_confirmation", order_id=order.id)'
new_block = '''    # Clear cart
    request.session[f"cart_{token}"] = {}
    messages.success(request, f"Oda {order.order_number} imepokelewa!")

    # PAY_NOW: redirect kwa pay_now ili kuanzisha USSD prompt
    if payment_choice == "PAY_NOW" and payment_method != "CASH":
        return redirect("pay_now", order_id=order.id)

    return redirect("order_confirmation", order_id=order.id)'''

if start_marker in content:
    content = content.replace(start_marker, new_block, 1)
    print("[OK] order_checkout redirect imesahihishwa")
else:
    print("[WARN] order_checkout marker haipatikani - angalia manually")

# ── Fix 1b: Remove old adapter block (between "PAY NOW" comment and "# Clear cart")
# Find "# Clear cart" position
clear_cart_pos = content.find("    # Clear cart\n    request.session[f\"cart_{token}\"] = {}\n    messages.success(request, f\"Oda {order.order_number} imepokelewa!\")")
if clear_cart_pos != -1:
    # Find the block start - look for "if payment_choice == PAY_NOW and payment_method != CASH:" before it
    before = content[:clear_cart_pos]
    block_start = before.rfind('    if payment_choice == "PAY_NOW" and payment_method != "CASH":')
    if block_start != -1:
        # Remove from block_start to clear_cart_pos
        content = content[:block_start] + content[clear_cart_pos:]
        print("[OK] Old adapter block imeondolewa")

# ── Fix 1c: Replace pay_now function entirely
pay_now_start = content.find("def pay_now(request, order_id):")
azampay_cb_start = content.find("@csrf_exempt\n@require_http_methods([\"POST\"])\ndef azampay_callback")

if pay_now_start != -1 and azampay_cb_start != -1 and azampay_cb_start > pay_now_start:
    new_pay_now = '''def pay_now(request, order_id):
    """Anzisha malipo ya AzamPay kwa order iliyochagua 'Pay Now'."""
    import uuid
    from .payments.azampay import AzampayAdapter
    from .models import Order, Payment

    order = get_object_or_404(Order, id=order_id)
    phone = request.POST.get("phone", "").strip()
    provider = request.POST.get("provider", "Mpesa").strip()

    if not phone:
        messages.error(request, "Tafadhali ingiza namba ya simu.")
        return redirect("order_confirmation", order_id=order.id)

    external_id = str(uuid.uuid4())
    method_map = {
        "mpesa": "M_PESA", "airtel": "AIRTEL",
        "mixx": "MIXX", "tigo": "MIXX", "halopesa": "HALOPESA",
    }
    payment_method = method_map.get(provider.lower(), "M_PESA")

    payment = Payment.objects.create(
        order=order, restaurant=order.restaurant,
        method=payment_method, amount=order.total_amount,
        status="PENDING", azampay_external_id=external_id,
    )

    try:
        adapter = AzampayAdapter()
        result = adapter.initiate(
            order=order, phone=phone,
            external_id=external_id, method=payment_method,
        )

        if result.success:
            payment.provider_ref = result.reference
            payment.save()
            messages.success(request, "Ombi la malipo limetumwa kwenye simu yako. Tafadhali thibitisha.")
        else:
            payment.status = "FAILED"
            payment.save()
            messages.error(request, f"Malipo hayakuanza: {result.message}")

    except Exception as e:
        payment.status = "FAILED"
        payment.save()
        messages.error(request, f"Hitilafu: {str(e)}")

    return redirect("payment_waiting", order_id=order.id)


'''
    content = content[:pay_now_start] + new_pay_now + content[azampay_cb_start:]
    print("[OK] pay_now function imeandikwa upya")

if content != original:
    path.write_text(content, encoding="utf-8")
    print("[OK] views_customer.py imehifadhiwa")
else:
    print("[WARN] views_customer.py haikubadilika")

# ═══════════════════════════════════════════════
# FIX 2: order_cart.html (combine two buttons)
# ═══════════════════════════════════════════════
cart_path = Path("templates/core/order_cart.html")
cart_content = cart_path.read_text(encoding="utf-8")
cart_original = cart_content

pay_now_btn_pos = cart_content.find("<!-- Pay Now Button -->")
if pay_now_btn_pos != -1:
    # Find the end of the second button (Pay Later)
    pay_later_btn_pos = cart_content.find("<!-- Pay Later Button -->", pay_now_btn_pos)
    if pay_later_btn_pos != -1:
        second_btn_end = cart_content.find("</button>", pay_later_btn_pos)
        if second_btn_end != -1:
            second_btn_end += len("</button>")
            new_btn = '''<!-- Submit Button -->
    <button type="submit" class="w-full bg-orange-500 hover:bg-orange-600 text-white font-extrabold px-6 py-4 rounded-xl transition shadow-lg text-lg mt-2">
        Tuma Oda - TZS {{ total|floatformat:0 }}
    </button>'''
            cart_content = cart_content[:pay_now_btn_pos] + new_btn + cart_content[second_btn_end:]
            cart_path.write_text(cart_content, encoding="utf-8")
            print("[OK] order_cart.html - buttons zimeunganishwa")
else:
    print("[WARN] 'Pay Now Button' haipatikani kwenye order_cart.html")

# ═══════════════════════════════════════════════
# FIX 3: urls.py (add payment_views import + 2 URLs)
# ═══════════════════════════════════════════════
urls_path = Path("core/urls.py")
urls_content = urls_path.read_text(encoding="utf-8")
urls_original = urls_content

# Add import
if "from . import payment_views" not in urls_content:
    urls_content = urls_content.replace(
        "from . import api_views",
        "from . import api_views\nfrom . import payment_views",
        1,
    )
    print("[OK] urls.py - payment_views import imeongezwa")

# Add URLs before the closing ] of urlpatterns
new_urls = '''    path("payment/waiting/<uuid:order_id>/", payment_views.payment_waiting, name="payment_waiting"),
    path("api/payment/status/<uuid:payment_id>/", payment_views.payment_status, name="payment_status"),
]
'''

if "payment_waiting" not in urls_content:
    # Find last ] on a line by itself after urlpatterns
    # Simplest: find "]\n" that closes urlpatterns - look for last "]\n" near end
    urlpatterns_start = urls_content.find("urlpatterns = [")
    if urlpatterns_start != -1:
        # Find matching closing ] - naively find "]\n" after urlpatterns_start that isn't nested
        # Actually just find last "]" in the whole urlpatterns list
        last_bracket = urls_content.rfind("]")
        if last_bracket != -1 and last_bracket > urlpatterns_start:
            urls_content = urls_content[:last_bracket] + new_urls
            print("[OK] urls.py - payment URLs zimeongezwa")

if urls_content != urls_original:
    urls_path.write_text(urls_content, encoding="utf-8")

# ═══════════════════════════════════════════════
# FIX 4: settings.py (add Azampay env vars)
# ═══════════════════════════════════════════════
settings_path = Path("config/settings.py")
settings_content = settings_path.read_text(encoding="utf-8")

if "AZAMPAY_CLIENT_ID" not in settings_content:
    azampay_settings = """

# ═══════════════════════════════════════════════════
# AZAMPAY PAYMENT INTEGRATION
# ═══════════════════════════════════════════════════
AZAMPAY_CLIENT_ID = os.getenv("AZAMPAY_CLIENT_ID", "")
AZAMPAY_CLIENT_SECRET = os.getenv("AZAMPAY_CLIENT_SECRET", "")
AZAMPAY_ENV = os.getenv("AZAMPAY_ENV", "sandbox")
AZAMPAY_WEBHOOK_SECRET = os.getenv("AZAMPAY_WEBHOOK_SECRET", "")
"""
    settings_content += azampay_settings
    settings_path.write_text(settings_content, encoding="utf-8")
    print("[OK] settings.py - Azampay env vars zimeongezwa")

print()
print("=" * 70)
print("MAREKEBISHO YOTE YAMEKAMILIKA")
print("=" * 70)