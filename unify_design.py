from pathlib import Path
from datetime import datetime

ts = datetime.now().strftime("%Y%m%d_%H%M%S")

# ═══════════════════════════════════════════════════════════════
# HELPER: Backup
# ═══════════════════════════════════════════════════════════════
def backup(path):
    p = Path(path)
    b = p.with_suffix(f".bak_{ts}.html")
    b.write_text(p.read_text(encoding="utf-8"), encoding="utf-8")
    print(f"[OK] Backup: {b.name}")

# ═══════════════════════════════════════════════════════════════
# 1. preorder_menu.html — Badilisha header tu
# ═══════════════════════════════════════════════════════════════
p = Path("templates/core/customer_app/preorder_menu.html")
backup(p)
c = p.read_text(encoding="utf-8")

# Body bg
c = c.replace(
    '<body class="bg-gray-50 pb-20">',
    '<body class="pb-24" style="background:#f9fafb">',
    1
)

# Header — replace entire block
old_header = '''<header class="bg-white shadow-sm sticky top-0 z-40">
    <div class="max-w-2xl mx-auto p-4 flex justify-between items-center">
        <a href="{% url 'customer_app:dashboard' %}" class="text-orange-600 font-bold">← Nyumbani</a>
        <h1 class="font-extrabold text-gray-900">{{ restaurant.name }}</h1>
        <a href="{% url 'customer_app:preorder_cart' restaurant_id=restaurant.id %}" class="bg-orange-500 text-white px-3 py-1.5 rounded-lg text-sm font-bold">
            🛒 {{ cart|length }}
        </a>
    </div>
</header>'''

new_header = '''<header class="bg-gradient-to-r from-orange-500 to-red-600 text-white shadow-lg sticky top-0 z-40">
    <div class="max-w-2xl mx-auto px-4 py-3 flex justify-between items-center">
        <a href="{% url 'customer_app:dashboard' %}" class="bg-white/20 backdrop-blur-sm p-2 rounded-full hover:bg-white/30 transition">
            <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M15 19l-7-7 7-7"/>
            </svg>
        </a>
        <h1 class="font-black text-lg truncate flex-1 text-center px-3">{{ restaurant.name }}</h1>
        <a href="{% url 'customer_app:preorder_cart' restaurant_id=restaurant.id %}" class="bg-white/20 backdrop-blur-sm px-3 py-2 rounded-full text-sm font-bold hover:bg-white/30 transition whitespace-nowrap">
            🛒 {{ cart|length }}
        </a>
    </div>
</header>'''

if old_header in c:
    c = c.replace(old_header, new_header, 1)
    print("[OK] preorder_menu.html: header imebadilishwa")
else:
    print("[WARN] preorder_menu.html: header block haipo — angalia manually")

p.write_text(c, encoding="utf-8")

# ═══════════════════════════════════════════════════════════════
# 2. preorder_cart.html — Badilisha header tu
# ═══════════════════════════════════════════════════════════════
p = Path("templates/core/customer_app/preorder_cart.html")
backup(p)
c = p.read_text(encoding="utf-8")

c = c.replace(
    '<body class="bg-gray-50 pb-20">',
    '<body class="pb-24" style="background:#f9fafb">',
    1
)

old_header = '''<header class="bg-white shadow-sm sticky top-0 z-40">
    <div class="max-w-2xl mx-auto p-4 flex items-center gap-3">
        <a href="{% url 'customer_app:preorder_menu' restaurant_id=restaurant.id %}" class="text-orange-600 font-bold">←</a>
        <h1 class="font-extrabold text-gray-900">Cart Yako</h1>
    </div>
</header>'''

new_header = '''<header class="bg-gradient-to-r from-orange-500 to-red-600 text-white shadow-lg sticky top-0 z-40">
    <div class="max-w-2xl mx-auto px-4 py-3 flex items-center gap-3">
        <a href="{% url 'customer_app:preorder_menu' restaurant_id=restaurant.id %}" class="bg-white/20 backdrop-blur-sm p-2 rounded-full hover:bg-white/30 transition">
            <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M15 19l-7-7 7-7"/>
            </svg>
        </a>
        <h1 class="font-black text-lg">Cart Yako</h1>
    </div>
</header>'''

if old_header in c:
    c = c.replace(old_header, new_header, 1)
    print("[OK] preorder_cart.html: header imebadilishwa")
else:
    print("[WARN] preorder_cart.html: header block haipo — angalia manually")

p.write_text(c, encoding="utf-8")

# ═══════════════════════════════════════════════════════════════
# 3. scan_qr.html — Overhaul design (camera JS untouched)
# ═══════════════════════════════════════════════════════════════
p = Path("templates/core/customer_app/scan_qr.html")
backup(p)

new_scan_qr = '''{% load static %}<!DOCTYPE html>
<html lang="sw">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<meta name="theme-color" content="#f97316">
<title>Scan QR — MDS App</title>
<script src="https://cdn.tailwindcss.com"></script>
<script src="https://unpkg.com/html5-qrcode@2.3.8/html5-qrcode.min.js"></script>
<style>
  body { background: #f9fafb; font-family: system-ui, -apple-system, sans-serif; -webkit-tap-highlight-color: transparent; }
  #reader { border-radius: 1rem; overflow: hidden; }
  #reader video { border-radius: 1rem; }
  .scan-frame {
    position: absolute; inset: 12%; border: 3px solid rgba(249,115,22,0.9);
    border-radius: 0.75rem; pointer-events: none; z-index: 10;
    box-shadow: 0 0 0 9999px rgba(0,0,0,0.55);
  }
  .scan-frame::before {
    content: ''; position: absolute; left: 50%; top: 50%;
    width: 2px; height: 40%; background: linear-gradient(to bottom, transparent, #f97316, transparent);
    transform: translate(-50%, -50%); animation: scanline 2s ease-in-out infinite;
  }
  @keyframes scanline {
    0%, 100% { transform: translate(-50%, -80%); opacity: 0.4; }
    50% { transform: translate(-50%, 40%); opacity: 1; }
  }
</style>
</head>
<body class="pb-10">

<!-- HERO HEADER -->
<header class="bg-gradient-to-br from-orange-500 via-orange-600 to-red-600 text-white px-5 pt-6 pb-8 rounded-b-3xl shadow-xl relative overflow-hidden">
  <div class="absolute -top-10 -right-10 w-40 h-40 bg-white/10 rounded-full"></div>
  <div class="max-w-md mx-auto relative z-10">
    <div class="flex items-center justify-between mb-3">
      <a href="{% url 'customer_app:dashboard' %}" class="bg-white/20 backdrop-blur-sm p-2 rounded-full hover:bg-white/30 transition">
        <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M15 19l-7-7 7-7"/>
        </svg>
      </a>
      <span class="text-xs font-bold text-orange-100 uppercase tracking-wider">MDS App</span>
    </div>
    <h1 class="text-2xl font-black">📷 Scan QR ya Meza</h1>
    <p class="text-sm text-orange-100 mt-1">Weka QR code ya meza ndani ya fremu</p>
  </div>
</header>

<main class="max-w-md mx-auto px-4 -mt-4 relative z-10">

  {% if messages %}{% for m in messages %}
  <div class="p-3 rounded-xl mb-3 text-sm font-medium shadow-md
              {% if m.tags == 'error' %}bg-red-50 text-red-800 border-l-4 border-red-500{% else %}bg-green-50 text-green-800 border-l-4 border-green-500{% endif %}">
    {{ m }}
  </div>
  {% endfor %}{% endif %}

  <!-- CAMERA AREA (dark ya camera tu — sawa kwa camera apps) -->
  <div class="relative bg-black rounded-2xl overflow-hidden aspect-square mb-4 shadow-2xl">
    <div id="reader" class="w-full h-full"></div>
    <div id="scanFrame" class="scan-frame hidden"></div>
    <div id="placeholder" class="absolute inset-0 flex flex-col items-center justify-center text-center px-6">
      <div class="text-6xl mb-3">📷</div>
      <p class="text-sm text-gray-300 mb-1">Camera haijawashwa</p>
      <p class="text-xs text-gray-500">Bonyeza "Anza Kuchunguza" chini</p>
    </div>
  </div>

  <button id="startBtn" onclick="startScan()"
          class="w-full bg-orange-500 hover:bg-orange-600 text-white font-extrabold py-4 rounded-2xl shadow-lg transition mb-3">
    📷 Anza Kuchunguza
  </button>

  <button id="stopBtn" onclick="stopScan()"
          class="w-full bg-gray-200 hover:bg-gray-300 text-gray-800 font-bold py-3 rounded-2xl transition mb-4 hidden">
    ✕ Simamisha Camera
  </button>

  <!-- MANUAL ENTRY (light card) -->
  <div class="bg-white rounded-2xl p-4 shadow-md border border-gray-100">
    <p class="text-xs font-bold text-gray-500 uppercase tracking-wider mb-2">Au ingiza code kwa mkono</p>
    <form method="POST" action="{% url 'customer_app:scan_qr_process' %}" class="flex gap-2">
      {% csrf_token %}
      <input type="text" name="token" required placeholder="Weka code ya meza..."
             class="flex-1 bg-gray-50 border border-gray-300 rounded-xl px-3 py-2.5 text-sm text-gray-900 placeholder-gray-400 focus:outline-none focus:ring-2 focus:ring-orange-500 font-mono">
      <button type="submit"
              class="bg-orange-500 hover:bg-orange-600 text-white font-bold px-4 py-2.5 rounded-xl transition text-sm">
        →
      </button>
    </form>
    <p class="text-[10px] text-gray-400 mt-2">Code ipo kwenye QR ya meza yako au mwambie mhudumu.</p>
  </div>

  <p class="text-center text-[11px] text-gray-400 mt-4 mb-4">© 2026 MDS Restaurant Manager</p>

</main>

<script>
let html5QrCode = null;
let isScanning = false;

function startScan() {
  if (isScanning) return;

  if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia) {
    alert("Browser yako haiungi mkono camera. Tumia manual entry.");
    return;
  }

  document.getElementById("placeholder").classList.add("hidden");
  document.getElementById("startBtn").classList.add("hidden");
  document.getElementById("scanFrame").classList.remove("hidden");

  html5QrCode = new Html5Qrcode("reader");

  const config = {
    fps: 10,
    qrbox: { width: 250, height: 250 },
    aspectRatio: 1.0,
  };

  html5QrCode.start(
    { facingMode: "environment" },
    config,
    (decodedText) => {
      if (navigator.vibrate) navigator.vibrate(100);
      stopScan();
      submitToken(decodedText);
    },
    (errorMessage) => {
      // Ignore per-frame errors
    }
  ).then(() => {
    isScanning = true;
    document.getElementById("stopBtn").classList.remove("hidden");
  }).catch((err) => {
    alert("Imeshindwa kuwasha camera: " + err.message);
    document.getElementById("placeholder").classList.remove("hidden");
    document.getElementById("startBtn").classList.remove("hidden");
    document.getElementById("scanFrame").classList.add("hidden");
  });
}

function stopScan() {
  if (!html5QrCode) return;
  html5QrCode.stop().then(() => {
    isScanning = false;
    html5QrCode.clear();
    html5QrCode = null;
    document.getElementById("placeholder").classList.remove("hidden");
    document.getElementById("startBtn").classList.remove("hidden");
    document.getElementById("stopBtn").classList.add("hidden");
    document.getElementById("scanFrame").classList.add("hidden");
  }).catch(() => {});
}

function submitToken(token) {
  const f = document.createElement("form");
  f.method = "POST";
  f.action = "{% url 'customer_app:scan_qr_process' %}";
  const csrf = document.createElement("input");
  csrf.type = "hidden";
  csrf.name = "csrfmiddlewaretoken";
  csrf.value = "{{ csrf_token }}";
  const tk = document.createElement("input");
  tk.type = "hidden";
  tk.name = "token";
  tk.value = token;
  f.appendChild(csrf);
  f.appendChild(tk);
  document.body.appendChild(f);
  f.submit();
}
</script>
</body>
</html>
'''

p.write_text(new_scan_qr, encoding="utf-8")
print("[OK] scan_qr.html: design overhaul (light theme + orange header)")

print("\n[OK] Templates zote 3 zimebadilishwa. Functionality yote ipo palepale.")
