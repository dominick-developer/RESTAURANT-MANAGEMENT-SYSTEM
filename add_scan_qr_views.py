from pathlib import Path

p = Path("core/views_customer_app.py")
c = p.read_text(encoding="utf-8")

if "def scan_qr(" in c:
    print("[SKIP] scan_qr ipo tayari")
else:
    view_code = '''

# ═══════════════════════════════════════════════════════════════
# SCAN QR — camera + manual entry → redirect to session
# ═══════════════════════════════════════════════════════════════
def scan_qr(request):
    """Ukurasa wa kusoma QR code ya meza."""
    return render(request, "core/customer_app/scan_qr.html")


def scan_qr_process(request):
    """Inapokea token ya QR (POST) na kumpeleka mteja kwenye session."""
    if request.method != "POST":
        return redirect("customer_app:scan_qr")

    token = (request.POST.get("token") or "").strip()
    if not token:
        messages.error(request, "QR code tupu. Jaribu tena.")
        return redirect("customer_app:scan_qr")

    # Kama ni URL kamili, redirect moja kwa moja (baadhi ya QR huwa na URLs)
    if token.startswith("http://") or token.startswith("https://"):
        return redirect(token)

    # Tafuta session model (tofauti kwa jina)
    from core import models as core_models
    session_model = None
    for name in ("OrderSession", "Session", "DiningSession", "TableSession"):
        if hasattr(core_models, name):
            session_model = getattr(core_models, name)
            break

    if not session_model:
        messages.error(
            request,
            "Mfumo haujaandaliwa kwa QR sessions. Mwambie mhudumu wako."
        )
        return redirect("customer_app:scan_qr")

    try:
        session = session_model.objects.get(id=token)
    except Exception:
        messages.error(request, "QR code si sahihi au imepitwa na muda.")
        return redirect("customer_app:scan_qr")

    # Redirect kwenye session menu
    return redirect("order_track", session_token=session.id)
'''
    c = c.rstrip() + view_code
    p.write_text(c, encoding="utf-8")
    print("[OK] scan_qr + scan_qr_process zimeongezwa")
