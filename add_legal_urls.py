from pathlib import Path

path = Path("core/urls.py")
content = path.read_text(encoding="utf-8")

# Add import
if "from . import legal_views" not in content:
    if "from . import payment_views" in content:
        content = content.replace(
            "from . import payment_views",
            "from . import payment_views\nfrom . import legal_views",
            1
        )
    else:
        content = content.replace(
            "from . import views",
            "from . import views\nfrom . import legal_views",
            1
        )
    print("[OK] legal_views import imeongezwa")

# Add URLs before the last ]
new_urls = '''    # ═══ LEGAL PAGES ═══
    path("terms/", legal_views.terms_view, name="terms"),
    path("privacy/", legal_views.privacy_view, name="privacy"),
    path("accept-terms/", legal_views.accept_terms_view, name="accept_terms"),
]
'''

if "legal_views.terms_view" not in content:
    last_bracket = content.rfind("]")
    if last_bracket > 0:
        content = content[:last_bracket] + new_urls
        path.write_text(content, encoding='utf-8')
        print("[OK] Legal URLs zimeongezwa")
else:
    print("[SKIP] URLs tayari zipo")