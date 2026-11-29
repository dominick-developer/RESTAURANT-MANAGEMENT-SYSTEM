"""Awamu 2 - branded error templates (self-contained, no auth needed)."""
from pathlib import Path

TPL = Path("templates")
TPL.mkdir(exist_ok=True)

templates = {
    "404.html": ("404", "Ukurasa Haupatikani",
                 "Ukurasa ulioujaribu kufikia haupo. Labda umebadilisha link au ukurasa umeondolewa."),
    "500.html": ("500", "Hitilafu ya Seva",
                 "Kuna hitilafu ya ndani. Timu yetu imejulishwa. Tafadhali jaribu tena baadaye."),
    "403.html": ("403", "Ruhusa Haijaruhusiwa",
                 "Huna ruhusa kufikia ukurasa huu. Kama unaamini ni kosa, wasiliana na msimamizi."),
    "400.html": ("400", "Ombi Si Sahihi",
                 "Ombi lako halikueleweka. Tafadhali rudi nyuma na ujaribu tena."),
}

for fname, (code, title, msg) in templates.items():
    f = TPL / fname
    if f.exists():
        print(f"[SKIP] {fname} already exists")
        continue
    f.write_text(
        "<!DOCTYPE html>\n"
        "<html lang='sw'>\n"
        "<head>\n"
        "  <meta charset='utf-8'>\n"
        "  <meta name='viewport' content='width=device-width, initial-scale=1'>\n"
        f"  <title>{code} — {title}</title>\n"
        "  <style>\n"
        "    body{font-family:system-ui,sans-serif;margin:0;min-height:100vh;display:flex;"
        "align-items:center;justify-content:center;background:#0f172a;color:#e2e8f0}\n"
        "    .card{max-width:520px;padding:48px 32px;text-align:center}\n"
        "    .code{font-size:96px;font-weight:800;letter-spacing:-4px;color:#f59e0b;margin:0}\n"
        "    h1{margin:8px 0 16px;font-size:24px}\n"
        "    p{color:#94a3b8;line-height:1.6}\n"
        "    a{display:inline-block;margin-top:24px;padding:10px 20px;background:#f59e0b;"
        "color:#0f172a;text-decoration:none;border-radius:8px;font-weight:600}\n"
        "    a:hover{background:#fbbf24}\n"
        "  </style>\n"
        "</head>\n"
        "<body>\n"
        "  <div class='card'>\n"
        f"    <p class='code'>{code}</p>\n"
        f"    <h1>{title}</h1>\n"
        f"    <p>{msg}</p>\n"
        "    <a href='/'>Rudi Nyumbani</a>\n"
        "  </div>\n"
        "</body>\n"
        "</html>\n",
        encoding="utf-8",
    )
    print(f"[OK] Created templates/{fname}")
