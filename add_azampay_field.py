from pathlib import Path
p = Path("core/models.py")
c = p.read_text(encoding="utf-8")

if "azampay_external_id" not in c:
    # Ongeza field kwenye Payment model (tafuta mstari wa mwisho wa Payment)
    old = '    created_at = models.DateTimeField(auto_now_add=True)'
    # Tunahitaji kuwa makini - kuna created_at nyingi. Tutatafuta ile ya Payment.
    # Njia salama: ongeza field mpya kwenye Payment kwa kubadilisha mstari wa mwisho wa class.
    import re
    # Tafuta Payment class na ongeza field kabla ya class inayofuata
    pattern = re.compile(r'(class Payment\(models\.Model\):.*?)(\n\nclass |\Z)', re.DOTALL)
    def repl(m):
        block = m.group(1)
        if "azampay_external_id" not in block:
            block += '\n    azampay_external_id = models.CharField(max_length=64, blank=True, null=True, db_index=True)'
        return block + m.group(2)
    c = pattern.sub(repl, c, count=1)
    p.write_text(c, encoding="utf-8")
    print("[OK] Payment.azampay_external_id imeongezwa")
else:
    print("[SKIP] Field tayari ipo")
