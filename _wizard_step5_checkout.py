from pathlib import Path
p = Path("core/views_customer_app.py")
c = p.read_text(encoding="utf-8")

if "/app/onboarding/?next=" in c:
    print("[SKIP] Already redirects to onboarding")
elif 'return redirect(f"/signup/customer/?next={next_url}")' in c:
    c = c.replace(
        'return redirect(f"/signup/customer/?next={next_url}")',
        'return redirect(f"/app/onboarding/?next={next_url}")',
        1,
    )
    p.write_text(c, encoding="utf-8")
    print("[OK] Checkout → /app/onboarding/?next=...")
else:
    print("[WARN] Checkout redirect pattern not found")
