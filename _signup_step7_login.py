from pathlib import Path
p = Path("templates/core/login.html")
c = p.read_text(encoding="utf-8")

if "signup_choice" in c:
    print("[SKIP] Signup link already on login page")
else:
    # Tafuta mahali pa kuongeza (kabla ya </form> au mwisho wa form)
    # Tutatumia anchor ya "Forgot password" au mwisho wa form
    if "Ukisahau neno la siri" in c:
        anchor = 'Ukisahau neno la siri'
        idx = c.find(anchor)
        # Find end of that paragraph
        end_idx = c.find("</p>", idx)
        if end_idx > 0:
            end_idx += 4
            signup_block = '''

        <div class="text-center pt-4 border-t border-gray-100">
            <p class="text-sm text-gray-500">
                Huna akaunti?
                <a href="{% url 'signup_choice' %}" class="text-orange-600 font-bold hover:underline">Jisajili hapa →</a>
            </p>
        </div>'''
            c = c[:end_idx] + signup_block + c[end_idx:]
            p.write_text(c, encoding="utf-8")
            print("[OK] Signup link added to login page")
        else:
            print("[WARN] Anchor end not found")
    else:
        print("[WARN] Anchor 'Ukisahau' not found — ongeza manually")
