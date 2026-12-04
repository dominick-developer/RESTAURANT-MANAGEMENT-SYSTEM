from pathlib import Path

# Exact strings kutoka kwenye picha uliyotuma
FIXES = {
    "ðŸ‘‹": "👋",
    "Â·": "·",
    "ðŸ’°": "💰",
    "â†‘": "↑",
    "ðŸ§¾": "🧾",
    "ðŸª‘": "🪑",
    "ðŸ“Š": "📊",
    "ðŸ“‹": "📋",
    "ðŸ½ï¸": "🍽️",
    "ðŸ‘¨â€ðŸ³": "👨‍🍳",
    "ðŸ“ˆ": "📈",
    # Zingine za kawaida
    "âœ“": "✓",
    "âœ”": "✔",
    "âŒ": "❌",
    "âš ï¸": "⚠️",
    "ðŸš€": "🚀",
    "ðŸ›’": "🛒",
    "ðŸ“¦": "📦",
    "ðŸ“…": "📅",
    "ðŸ’³": "💳",
    "ðŸ”": "🔑"
}

folders = ["core", "templates", "config"]
extensions = [".py", ".html"]
total_fixed = 0

print("Inatafuta na kubadilisha mojibake strings...")

for folder in folders:
    for p in Path(folder).rglob("*"):
        if p.suffix in extensions and p.is_file():
            try:
                original = p.read_text(encoding="utf-8")
                fixed = original
                for bad, good in FIXES.items():
                    if bad in fixed:
                        fixed = fixed.replace(bad, good)
                
                if fixed != original:
                    p.write_text(fixed, encoding="utf-8")
                    print(f"[FIXED] {p}")
                    total_fixed += 1
            except Exception as e:
                pass

print(f"\nJumla ya files zilizorekebishwa: {total_fixed}")
