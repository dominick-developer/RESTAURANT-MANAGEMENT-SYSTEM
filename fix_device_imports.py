"""
Add local import of log_action kwa views zote za devices.
Hii ni safety net – hata kama global import haikufanya kazi.
"""
path = "core/views.py"
with open(path, encoding="utf-8") as f:
    content = f.read()

DEVICE_FUNCTIONS = [
    "device_create",
    "device_edit",
    "device_toggle",
    "device_delete",
]

for func_name in DEVICE_FUNCTIONS:
    # Find "def func_name(request..."
    marker = f"def {func_name}("
    if marker not in content:
        print(f"SKIP: {func_name} haipo")
        continue
    
    # Find the position
    start = content.find(marker)
    if start == -1:
        print(f"SKIP: {func_name} haipo")
        continue
    
    # Check kama tayari ina import ndani ya function
    func_body_start = content.find("\n", start) + 1
    func_body_end = content.find("\ndef ", func_body_start)
    if func_body_end == -1:
        func_body_end = len(content)
    func_body = content[func_body_start:func_body_end]
    
    if "from .audit import log_action" in func_body:
        print(f"OK: {func_name} tayari ina import")
        continue
    
    # Tafuta line ya kwanza baada ya docstring au def line
    # Insert "from .audit import log_action" kwenye mstari wa kwanza wa function body
    lines = content[start:func_body_end].split("\n")
    
    # Find the def line index (line 0)
    # Next non-empty, non-docstring line – insert before it
    
    # Simplest: find first line with "from .models" or first line with 4-space indent
    insert_at = 1
    for i, line in enumerate(lines[1:], 1):
        stripped = line.strip()
        if stripped and not stripped.startswith('"""') and not stripped.startswith("'''"):
            # Stop at first real code line
            if stripped.startswith("from ") or stripped.startswith("import "):
                # Already has imports – insert before them
                insert_at = i
                break
            elif len(line) - len(line.lstrip()) >= 4:  # has indent (in function)
                insert_at = i
                break
    
    # Insert import line
    lines.insert(insert_at, "    from .audit import log_action")
    new_func = "\n".join(lines)
    
    # Replace in content
    content = content[:start] + new_func + content[func_body_end:]
    print(f"OK: {func_name} – import imeongezwa")

# Write back
with open(path, "w", encoding="utf-8") as f:
    f.write(content)

print("\nDONE: All device views have log_action import")