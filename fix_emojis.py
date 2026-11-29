"""Scan + fix mojibake emojis. Run: python fix_emojis.py --dry-run"""
import sys
from pathlib import Path

# UTF-8 misdecoded as Windows-1252 → correct emoji
FIXES = {
    # Checks & status
    "âœ“": "✓", "âœ”": "✔", "âœ—": "✗", "âœ…": "✅", "âŒ": "❌",
    "âš ï¸": "⚠️", "â­": "⭐", "âœ¨": "✨", "â¤ï¸": "❤️",
    # Dashes & quotes
    "â€“": "–", "â€”": "—", "â€™": "\u2019", "â€œ": "\u201c",
    "â€\x9d": "\u201d", "â€˜": "\u2018", "â€¦": "…",
    # Arrows & bullets
    "â€¢": "•", "â†’": "→", "â† ": "←", "â†‘": "↑", "â†“": "↓",
    # Symbols
    "Ã—": "×", "Ã·": "÷", "â‰¥": "≥", "â‰¤": "≤", "Â±": "±",
    "Â©": "©", "Â®": "®", "â„¢": "™", "Â°": "°", "Â·": "·",
    "â‚¬": "€", "Â£": "£",
    # Accents
    "Ã©": "é", "Ã¨": "è", "Ã ": "à", "Ã¢": "â", "Ã®": "î",
    "Ã´": "ô", "Ã¹": "ù", "Ã±": "ñ", "Ã§": "ç", "Ã¼": "ü",
    "Ã¶": "ö", "Ã¤": "ä", "Ãœ": "Ü", "Ã„": "Ä", "Ã–": "Ö",
    "ÃŸ": "ß",
    # Food & restaurant
    "ðŸ”“": "🔔", "ðŸ”—": "🔕", "ðŸ’°": "💰", "ðŸ’³": "💳",
    "ðŸ›’": "🛒", "ðŸ“¦": "📦", "ðŸš€": "🚀", "ðŸ“Š": "📊",
    "ðŸ“ˆ": "📈", "ðŸ“‰": "📉", "ðŸ“…": "📅", "ðŸ“‹": "📋",
    "ðŸ“ ": "📝", "ðŸ“„": "📄", "ðŸ“ž": "📞", "ðŸ“§": "📧",
    # People
    "ðŸ‘¤": "👤", "ðŸ‘¥": "👥", "ðŸ’¼": "💼", "ðŸ‘¨â€ðŸ’¼": "👨‍💼",
    # Misc
    "ðŸ”": "🔑", "ðŸšš": "🚪", "ðŸ— ": "🗑️", "ðŸ› ": "🛠️",
    "âš™ï¸": "⚙️", "ðŸ“±": "📱", "ðŸ’»": "💻", "ðŸŒ ": "🌐",
    "ðŸ†": "🏆", "â“": "⏰", "â±ï¸": "⏱️",
    "ðŸ˜€": "😀", "ðŸ˜‚": "😂", "ðŸ˜Ž": "😎", "ðŸ‘ ": "👍",
    "ðŸŽ‰": "🎉", "ðŸ”¥": "🔥", "ðŸ’¯": "💯",
}

MARKERS = ["â€", "Ã¢", "Ã©", "Ã¨", "âœ", "â•", "ðŸ", "Ã¼", "Ã¸", "â”"]


def fix(text):
    """Replace known mojibake. Returns (new_text, changes_count)."""
    n = 0
    for bad, good in FIXES.items():
        if bad in text:
            n += text.count(bad)
            text = text.replace(bad, good)
    return text, n


def main():
    dry = "--dry-run" in sys.argv
    files = []
    for pat in ["core/**/*.py", "config/**/*.py", "templates/**/*.html"]:
        files.extend(Path(".").glob(pat))
    
    total_files = 0
    total_changes = 0
    print("=" * 60)
    print(f"EMOJI MOJIBAKE FIXER {'(DRY RUN)' if dry else ''}")
    print("=" * 60)
    
    for f in sorted(files):
        if not f.is_file():
            continue
        try:
            orig = f.read_text(encoding="utf-8")
        except UnicodeDecodeError as e:
            print(f"[SKIP] {f}: {e}")
            continue
        
        fixed, n = fix(orig)
        if n > 0 and fixed != orig:
            total_files += 1
            total_changes += n
            print(f"[{'CHECK' if dry else 'FIXED'}] {f} ({n} changes)")
            if not dry:
                f.write_text(fixed, encoding="utf-8", newline="\n")
    
    print(f"\nFiles: {total_files} | Changes: {total_changes}")
    if dry:
        print("\n(DRY RUN — remove --dry-run to apply)")
    else:
        print("\nNext: git add -A && git commit -m 'Fix mojibake emojis' && git push")


if __name__ == "__main__":
    main()
