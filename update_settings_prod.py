"""
Add production-safe settings to config/settings.py.
"""
from pathlib import Path

path = Path("config/settings.py")
content = path.read_text(encoding="utf-8")

# Check kama tayari imesasishwa
if "dj_database_url" in content:
    print("SKIP: settings.py tayari ina production config")
else:
    # 1. Ongeza dj_database_url kwenye imports (juu)
    content = content.replace(
        "from dotenv import load_dotenv",
        "import dj_database_url\nfrom dotenv import load_dotenv"
    )

    # 2. Badilisha DATABASES kuwa smart (SQLite locally, Postgres production)
    old_db = """DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": BASE_DIR / "db.sqlite3",
    }
}"""

    new_db = """# Database: Tumia DATABASE_URL kama ipo (production), la sivyo SQLite (local)
DATABASE_URL = os.getenv("DATABASE_URL")

if DATABASE_URL:
    DATABASES = {
        "default": dj_database_url.parse(DATABASE_URL, conn_max_age=600, ssl_require=True)
    }
    print(f"[DB] Using PostgreSQL: {DATABASES['default']['ENGINE']}")
else:
    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.sqlite3",
            "NAME": BASE_DIR / "db.sqlite3",
        }
    }
    print(f"[DB] Using SQLite (local dev)")"""

    content = content.replace(old_db, new_db)

    # 3. Ongeza production settings mwisho
    prod_settings = """

# ═══════════════════════════════════════════════════
# PRODUCTION SETTINGS (Render / VPS)
# ═══════════════════════════════════════════════════

# HTTPS (Render inatoa)
if not DEBUG:
    SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
    SESSION_COOKIE_SECURE = True
    CSRF_COOKIE_SECURE = True
    SECURE_BROWSER_XSS_FILTER = True
    SECURE_CONTENT_TYPE_NOSNIFF = True

# ALLOWED_HOSTS kutoka env var (production)
# Mfano: "myapp.onrender.com,www.myapp.com"
_allowed_hosts_env = os.getenv("ALLOWED_HOSTS", "")
if _allowed_hosts_env and _allowed_hosts_env != "localhost,127.0.0.1":
    ALLOWED_HOSTS = [h.strip() for h in _allowed_hosts_env.split(",") if h.strip()]

# CSRF trusted origins kutoka env var (production)
_csrf_env = os.getenv("CSRF_TRUSTED_ORIGINS", "")
if _csrf_env:
    CSRF_TRUSTED_ORIGINS = [o.strip() for o in _csrf_env.split(",") if o.strip()]

# WhiteNoise: serve static files efficiently
STATICFILES_STORAGE = "whitenoise.storage.CompressedManifestStaticFilesStorage"
"""

    # Ongeza tu kama haipo
    if "PRODUCTION SETTINGS" not in content:
        content += prod_settings

    path.write_text(content, encoding="utf-8")
    print("[OK] settings.py updated for production")
    print()
    print("Changes:")
    print("  - dj_database_url import")
    print("  - DATABASES uses DATABASE_URL if available")
    print("  - HTTPS cookies when DEBUG=False")
    print("  - ALLOWED_HOSTS and CSRF_TRUSTED_ORIGINS from env vars")
    print("  - WhiteNoise compressed static files")