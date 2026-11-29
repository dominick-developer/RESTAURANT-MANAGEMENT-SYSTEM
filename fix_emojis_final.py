from pathlib import Path
FIXES = {"ðŸ‘‹": "👋", "Â·": "·", "ðŸ’°": "💰", "â†‘": "↑", "ðŸ§¾": "🧾", "ðŸª‘": "🪑", "ðŸ“Š": "📊", "ðŸ“‹": "📋", "ðŸ½ï¸": "🍽️", "ðŸ‘¨â€ðŸ³": "👨‍🍳", "ðŸ“ˆ": "📈"}
for p in [Path("templates/core/dashboard.html"), Path("templates/base.html"), Path("templates/core/platform/dashboard.html")]:
    if p.exists():
        c = p.read_text(encoding="utf-8")
        for bad, good in FIXES.items():
            c = c.replace(bad, good)
        p.write_text(c, encoding="utf-8")
        print(f"[OK] Emojis fixed in {p}")
