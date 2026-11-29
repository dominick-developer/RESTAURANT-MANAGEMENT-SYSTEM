"""Awamu 2 - settings.py hardening. Idempotent."""
from pathlib import Path

p = Path("config/settings.py")
c = p.read_text(encoding="utf-8")
orig = c
changes = []

# --- 2.1: Remove duplicate SESSION_COOKIE_AGE = 7200 (keep 604800) ---
if "SESSION_COOKIE_AGE = 7200\n" in c:
    c = c.replace("SESSION_COOKIE_AGE = 7200\n", "", 1)
    changes.append("removed duplicate SESSION_COOKIE_AGE=7200")

# --- 2.2: Extend SECURE_* block ---
old_secure = (
    'if not DEBUG:\n'
    '    SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")\n'
    '    SESSION_COOKIE_SECURE = True\n'
    '    CSRF_COOKIE_SECURE = True\n'
    '    SECURE_BROWSER_XSS_FILTER = True\n'
    '    SECURE_CONTENT_TYPE_NOSNIFF = True'
)
new_secure = (
    'if not DEBUG:\n'
    '    SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")\n'
    '    SECURE_SSL_REDIRECT = True\n'
    '    SESSION_COOKIE_SECURE = True\n'
    '    CSRF_COOKIE_SECURE = True\n'
    '    SECURE_BROWSER_XSS_FILTER = True\n'
    '    SECURE_CONTENT_TYPE_NOSNIFF = True\n'
    '    SECURE_REFERRER_POLICY = "same-origin"\n'
    '    SECURE_HSTS_SECONDS = 31536000\n'
    '    SECURE_HSTS_INCLUDE_SUBDOMAINS = True\n'
    '    SECURE_HSTS_PRELOAD = True\n'
    '    SESSION_COOKIE_HTTPONLY = True\n'
    '    CSRF_COOKIE_HTTPONLY = False'
)
if "SECURE_HSTS_SECONDS" not in c and old_secure in c:
    c = c.replace(old_secure, new_secure, 1)
    changes.append("added SECURE_HSTS_*, SSL_REDIRECT, REFERRER_POLICY, HTTPONLY")

# --- 2.3: Password validators (add Common + Numeric) ---
old_pw = (
    'AUTH_PASSWORD_VALIDATORS = [\n'
    '    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator"},\n'
    ']'
)
new_pw = (
    'AUTH_PASSWORD_VALIDATORS = [\n'
    '    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},\n'
    '    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator",\n'
    '     "OPTIONS": {"min_length": 10}},\n'
    '    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},\n'
    '    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},\n'
    ']'
)
if old_pw in c and "CommonPasswordValidator" not in c:
    c = c.replace(old_pw, new_pw, 1)
    changes.append("added Common/Numeric/UserAttribute password validators")

# --- 2.4: ADMIN_PATH (configurable admin URL) ---
if "ADMIN_PATH" not in c:
    anchor = 'ROOT_URLCONF = "config.urls"'
    c = c.replace(anchor, anchor + '\n\nADMIN_PATH = os.getenv("ADMIN_PATH", "admin/")', 1)
    changes.append("added ADMIN_PATH env var")

# --- 2.5: LOGGING block ---
if "LOGGING = {" not in c:
    c = c.rstrip() + (
        "\n\n\n"
        "# ── LOGGING (production-safe: console only) ──\n"
        "LOGGING = {\n"
        '    "version": 1,\n'
        '    "disable_existing_loggers": False,\n'
        '    "formatters": {\n'
        '        "verbose": {"format": "{levelname} {asctime} {name} {message}", "style": "{"},\n'
        '    },\n'
        '    "handlers": {\n'
        '        "console": {"class": "logging.StreamHandler", "formatter": "verbose"},\n'
        '    },\n'
        '    "root": {"handlers": ["console"], "level": "INFO"},\n'
        '    "loggers": {\n'
        '        "django": {"handlers": ["console"], "level": "INFO", "propagate": False},\n'
        '        "django.request": {"handlers": ["console"], "level": "WARNING", "propagate": False},\n'
        '        "core": {"handlers": ["console"], "level": "INFO", "propagate": False},\n'
        '    },\n'
        '}\n'
    )
    changes.append("added LOGGING")

if c != orig:
    p.write_text(c, encoding="utf-8")
    print("[OK] settings.py updated:")
    for ch in changes:
        print("     -", ch)
else:
    print("[SKIP] settings.py already up-to-date")
