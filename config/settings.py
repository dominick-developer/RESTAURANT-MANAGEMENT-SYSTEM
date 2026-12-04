from pathlib import Path
import dj_database_url
from dotenv import load_dotenv
import os

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")

SECRET_KEY = os.getenv("SECRET_KEY", "dev-only-key")
DEBUG = os.getenv("DEBUG", "False").lower() == "true"
ALLOWED_HOSTS = os.getenv("ALLOWED_HOSTS", "").split(",")

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "django_ratelimit",
    "core",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "whitenoise.middleware.WhiteNoiseMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "core.auth_backends.MultiModelAuthMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
    "core.middleware_dashboard.DashboardRedirectMiddleware",
]

ROOT_URLCONF = "config.urls"

ADMIN_PATH = os.getenv("ADMIN_PATH", "admin/")

TEMPLATES = [{
    "BACKEND": "django.template.backends.django.DjangoTemplates",
    "DIRS": [BASE_DIR / "templates"],
    "APP_DIRS": True,
    "OPTIONS": {
        "context_processors": [
            "django.template.context_processors.request",
            "django.contrib.auth.context_processors.auth",
            "django.contrib.messages.context_processors.messages",
                "core.context_processors.notifications",
                "core.context_processors.user_role",
        ],
    },
}]

WSGI_APPLICATION = "config.wsgi.application"

# â”€â”€ SQLite kwa maendeleo (Postgres baadaye kwa production) â”€â”€
# Database: Tumia DATABASE_URL kama ipo (production), la sivyo SQLite (local)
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
    print(f"[DB] Using SQLite (local dev)")

AUTH_USER_MODEL = "core.User"
LOGIN_URL = "/login/"
LOGIN_REDIRECT_URL = "/dashboard/"
LOGOUT_REDIRECT_URL = "/login/"

AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator",
     "OPTIONS": {"min_length": 10}},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]

LANGUAGE_CODE = "en-us"
TIME_ZONE = "Africa/Dar_es_Salaam"
USE_I18N = True
USE_TZ = True

STATIC_URL = "static/"
STATIC_ROOT = BASE_DIR / "staticfiles"
STATICFILES_DIRS = [BASE_DIR / "static"]

MEDIA_URL = "media/"
MEDIA_ROOT = BASE_DIR / "media"



# Rate limit cache (per-worker; free tier friendly)
CACHES = {
    "default": {
        "BACKEND": "django.core.cache.backends.locmem.LocMemCache",
        "LOCATION": "ratelimit",
    }
}

# django-ratelimit W001: LocMemCache is not shared across workers.
# Acceptable for free tier (2 workers). Switch to Redis for production scale.
SILENCED_SYSTEM_CHECKS = [
    "django_ratelimit.W001",  # LocMemCache not shared across workers
    "django_ratelimit.E003",  # atomic increment â€” acceptable for free tier
]

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

# â”€â”€ CSRF for local dev (localhost na 127.0.0.1 zote) â”€â”€
CSRF_TRUSTED_ORIGINS = [
    "http://localhost:8000",
    "http://127.0.0.1:8000",
]

# Dev: session iwe siku 7 ili usilogout kila mara
SESSION_COOKIE_AGE = 604800

# â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•
# PWA SETTINGS
# â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•
# Allow Service Worker and manifest to load from /static/
# (Django dev server serves them automatically when DEBUG=True)

# Security headers (production only, lakini tunaziweka tayari)
X_FRAME_OPTIONS = "DENY"

# CSRF trusted origins kwa mobile testing (badilisha IP kwa production)
# Ongeza IP ya network kama unatumia simu:
# Mfano: CSRF_TRUSTED_ORIGINS += ["http://192.168.1.100:8000"]


# â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•
# PRODUCTION SETTINGS (Render / VPS)
# â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•

# HTTPS (Render inatoa)
if not DEBUG:
    SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
    SECURE_SSL_REDIRECT = True
    SESSION_COOKIE_SECURE = True
    CSRF_COOKIE_SECURE = True
    SECURE_BROWSER_XSS_FILTER = True
    SECURE_CONTENT_TYPE_NOSNIFF = True
    SECURE_REFERRER_POLICY = "same-origin"
    SECURE_HSTS_SECONDS = 31536000
    SECURE_HSTS_INCLUDE_SUBDOMAINS = True
    SECURE_HSTS_PRELOAD = True
    SESSION_COOKIE_HTTPONLY = True
    CSRF_COOKIE_HTTPONLY = False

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
STORAGES = {
    "default": {"BACKEND": "django.core.files.storage.FileSystemStorage"},
    "staticfiles": {"BACKEND": "whitenoise.storage.CompressedManifestStaticFilesStorage"},
}


# â”€â”€ LOGGING (production-safe: console only) â”€â”€
LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "formatters": {
        "verbose": {"format": "{levelname} {asctime} {name} {message}", "style": "{"},
    },
    "handlers": {
        "console": {"class": "logging.StreamHandler", "formatter": "verbose"},
    },
    "root": {"handlers": ["console"], "level": "INFO"},
    "loggers": {
        "django": {"handlers": ["console"], "level": "INFO", "propagate": False},
        "django.request": {"handlers": ["console"], "level": "WARNING", "propagate": False},
        "core": {"handlers": ["console"], "level": "INFO", "propagate": False},
    },
}

# Customer + Staff authentication
AUTHENTICATION_BACKENDS = [
    "core.auth_backends.MultiModelBackend",
]
# â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•
# AZAMPAY PAYMENT INTEGRATION
# â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•
AZAMPAY_CLIENT_ID = os.getenv("AZAMPAY_CLIENT_ID", "")
AZAMPAY_CLIENT_SECRET = os.getenv("AZAMPAY_CLIENT_SECRET", "")
AZAMPAY_ENV = os.getenv("AZAMPAY_ENV", "sandbox")  # "sandbox" au "production"
AZAMPAY_WEBHOOK_SECRET = os.getenv("AZAMPAY_WEBHOOK_SECRET", "")
# â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•
# SHIM: django-ratelimit v4+ module name compatibility
# â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•
# django-ratelimit v4.0+ ilibadilisha module name kutoka
# 'ratelimit' kwenda 'django_ratelimit'. Shim hii inaruhusu
# code ya zamani (from ratelimit.decorators import ratelimit)
# ifanye kazi bila kubadilisha imports.
try:
    import ratelimit  # noqa: F401
except ImportError:
    import sys as _sys
    try:
        import django_ratelimit as _dj_ratelimit
        _sys.modules['ratelimit'] = _dj_ratelimit
        # Submodules
        for _sub in ('decorators', 'core', 'exceptions', 'middleware', 'apps', 'checks'):
            try:
                _mod = __import__(f'django_ratelimit.{_sub}', fromlist=[_sub])
                _sys.modules[f'ratelimit.{_sub}'] = _mod
            except ImportError:
                pass
    except ImportError:
        pass


