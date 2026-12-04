"""Security audit: list every view + its auth/role protection."""
import re
from pathlib import Path

PUBLIC_VIEWS = {
    "login", "home", "order_menu", "order_add", "order_cart",
    "order_checkout", "order_confirmation", "order_receipt", "logout_view",
}

def audit(path):
    src = Path(path).read_text(encoding="utf-8")
    # Find every def (with optional decorators above)
    pattern = re.compile(
        r'((?:^@[^\n]*\n)*)^def\s+(\w+)\s*\([^)]*\)\s*:',
        re.MULTILINE
    )
    results = []
    for m in pattern.finditer(src):
        decorators = m.group(1)
        name = m.group(2)
        line = src[:m.start()].count("\n") + 1
        has_login = "@login_required" in decorators
        has_rl = "ratelimit" in decorators
        # check for _role_required inside function body (next ~20 lines)
        body = src[m.end():m.end() + 2000]
        has_role = "_role_required(" in body
        is_public = name in PUBLIC_VIEWS
        results.append({
            "name": name, "line": line,
            "public": is_public, "login": has_login,
            "role": has_role, "ratelimit": has_rl,
        })
    return results

print("=" * 78)
print(f"{'VIEW':<28} {'LINE':<6} {'TYPE':<10} {'LOGIN':<7} {'ROLE':<7} {'RATE':<6}")
print("=" * 78)

issues = []
for v in audit("core/views.py"):
    vtype = "PUBLIC" if v["public"] else "PRIVATE"
    flag = ""
    if v["public"] and (v["login"] or v["role"]):
        flag = " ⚠️ should be public"
        issues.append(v)
    if not v["public"] and not v["login"]:
        flag = " ❌ MISSING @login_required"
        issues.append(v)
    if not v["public"] and v["login"] and not v["role"]:
        flag = " ⚠️ no role check"
        issues.append(v)
    print(f"{v['name']:<28} {v['line']:<6} {vtype:<10} "
          f"{'YES' if v['login'] else 'no':<7} "
          f"{'YES' if v['role'] else 'no':<7} "
          f"{'YES' if v['ratelimit'] else 'no':<6}{flag}")

print()
if issues:
    print(f"⚠️  {len(issues)} issues to review")
else:
    print("✅ No structural issues detected")
