from pathlib import Path
import json

p = Path("static/pwa/manifest.json")
if not p.exists():
    print("[WARN] manifest.json haipo — ruka")
else:
    try:
        data = json.loads(p.read_text(encoding="utf-8"))
    except Exception:
        data = {}

    old_start = data.get("start_url", "")
    data["start_url"] = "/app/dashboard/"
    data["scope"] = "/"
    data.setdefault("display", "standalone")
    data.setdefault("orientation", "portrait")

    p.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"[OK] manifest.json: start_url '{old_start}' -> '/app/dashboard/'")

# Update service worker cache (PWA fetch strategy)
sw = Path("static/pwa/sw.js")
if sw.exists():
    c = sw.read_text(encoding="utf-8")
    if "/app/dashboard/" not in c:
        # Ongeza dashboard kwenye cache list kama ipo
        if "CACHE_NAME" in c:
            print("[INFO] sw.js ipo; dashboard itacache automatically on first visit")
    else:
        print("[SKIP] sw.js already references dashboard")
