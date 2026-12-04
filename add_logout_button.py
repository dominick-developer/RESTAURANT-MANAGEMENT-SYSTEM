from pathlib import Path
import shutil
from datetime import datetime

path = Path("templates/core/customer_app/settings.html")
content = path.read_text(encoding="utf-8")

# Backup
backup = Path("backups") / ("settings_" + datetime.now().strftime("%Y%m%d_%H%M%S") + ".html")
Path("backups").mkdir(exist_ok=True)
shutil.copy(path, backup)
print(f"[BACKUP] {backup}")

# Anchor: line 88 - "</form>" baada ya form ya mwisho (Account)
# Tunatumia unique context: "</form>\n\n    <p class=\"text-center text-sm text-gray-400 py-4\">"
anchor = '''    </form>

    <p class="text-center text-sm text-gray-400 py-4">© 2026 TanzaTech Restaurant Manager</p>'''

logout_block = '''    </form>

    <!-- ═══ LOGOUT SECTION ═══ -->
    <div class="bg-white rounded-3xl shadow-lg p-6 lg:p-8 mb-6 border-2 border-red-100">
      <div class="flex items-start gap-3 mb-4">
        <div class="w-12 h-12 rounded-xl bg-red-50 flex items-center justify-center flex-shrink-0">
          <span class="text-2xl">&#128682;</span>
        </div>
        <div>
          <h2 class="text-xl lg:text-2xl font-black text-gray-900">Toka kwenye Akaunti</h2>
          <p class="text-sm text-gray-500 mt-1">Utatolewa kwenye akaunti yako. Unaweza kuingia tena wakati wowote.</p>
        </div>
      </div>

      <form method="post" action="{% url 'customer_app:customer_logout' %}" onsubmit="return confirm('Una uhakika unataka kutoka?');">
        {% csrf_token %}
        <button type="submit" class="w-full bg-red-500 hover:bg-red-600 text-white font-black py-4 rounded-xl text-lg shadow-lg transition flex items-center justify-center gap-3">
          <span>&#128682;</span>
          <span>Toka Sasa</span>
        </button>
      </form>
    </div>

    <p class="text-center text-sm text-gray-400 py-4">© 2026 TanzaTech Restaurant Manager</p>'''

if anchor not in content:
    print("[ERROR] Anchor haipatikani – angalia muundo wa file")
    print("  Tafuta: '</form>' ikifuatiwa na '<p class=\"text-center text-sm text-gray-400...'")
    exit(1)

if "Toka Sasa" in content or "Toka kwenye Akaunti" in content:
    print("[SKIP] Logout button tayari ipo")
else:
    content = content.replace(anchor, logout_block, 1)
    path.write_text(content, encoding="utf-8")
    print("[OK] Logout button imeongezwa kwenye settings.html")