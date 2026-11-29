from pathlib import Path
p = Path("core/context_processors.py")
c = p.read_text(encoding="utf-8") if p.exists() else ""

if "def user_role" in c:
    print("[SKIP] user_role processor already exists")
    raise SystemExit(0)

addition = '''

def user_role(request):
    """Inarudisha role ya mtumiaji (OWNER, MANAGER, WAITER...) na flags."""
    user = getattr(request, "user", None)
    if not user or not user.is_authenticated:
        return {"user_role": None, "is_platform_admin": False, "employee": None}

    role = None
    employee = None
    try:
        employee = user.employee
        role = employee.role
    except Exception:
        pass

    return {
        "user_role": role,
        "is_platform_admin": getattr(user, "is_platform_admin", False),
        "employee": employee,
    }
'''

c = c.rstrip() + addition
p.write_text(c, encoding="utf-8")
print("[OK] user_role context processor added")
