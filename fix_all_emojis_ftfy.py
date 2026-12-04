import ftfy
from pathlib import Path

folders = ["core", "templates", "config"]
extensions = [".py", ".html", ".css", ".js"]
total_fixed = 0

print("Inatafuta na kurekebisha mojibake kwenye mfumo mzima...")

for folder in folders:
    for p in Path(folder).rglob("*"):
        if p.suffix in extensions and p.is_file():
            try:
                original = p.read_text(encoding="utf-8")
                # ftfy.fix_text inagundua mojibake yoyote na kuirekebisha
                fixed = ftfy.fix_text(original)
                
                if fixed != original:
                    p.write_text(fixed, encoding="utf-8")
                    print(f"[FIXED] {p}")
                    total_fixed += 1
            except Exception as e:
                print(f"[SKIP] {p}: {e}")

print(f"\nJumla ya files zilizorekebishwa: {total_fixed}")
if total_fixed > 0:
    print("Sasa unaweza ku-push kwenda GitHub.")
else:
    print("Hakuna mojibake iliyopatikana. Labda emojis zilikuwa kwenye database au unahitaji kurefresh browser.")
