from pathlib import Path
import re

p = Path("core/views_customer_app.py")
c = p.read_text(encoding="utf-8")

# Update checkout redirect (signup badala ya login)
old_checkout = re.compile(
    r'(if not request\.user\.is_authenticated or not isinstance\(request\.user, CustomerAccount\):\s*\n\s*messages\.info\([^\n]*\)\s*\n\s*next_url = reverse\([^\n]*\)\s*\n\s*return redirect\(f"/signup/customer/\?next=\{next_url\}"\))'
)

# Actually let's just check kama tayari ipo
if "/signup/customer/?next=" in c:
    print("[OK] Checkout already redirects to signup with next")
else:
    # Fallback kama redirect ni ya login
    old = 'return redirect(f"/login/?next={next_url}")'
    new = 'return redirect(f"/signup/customer/?next={next_url}")'
    if old in c:
        c = c.replace(old, new, 1)
        p.write_text(c, encoding="utf-8")
        print("[OK] Checkout redirect changed to signup")
    else:
        print("[SKIP] Checkout redirect already correct")
