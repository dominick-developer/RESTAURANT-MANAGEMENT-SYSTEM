from pathlib import Path

p = Path("templates/core/customer_app/scan_qr.html")
p.parent.mkdir(parents=True, exist_ok=True)

template = """{% load static %}<!DOCTYPE html>
<html lang="sw">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<meta name="theme-color" content="#f97316">
<title>Scan QR — MDS App</title>
<script src="https://cdn.tailwindcss.com"></script>
<script src="https://unpkg.com/html5-qrcode@2.3.8/html5-qrcode.min.js"></script>
<style>
  body { background: #0f172a; color: white; font-family: system-ui, -apple-system, sans-serif; -webkit-tap-highlight-color: transparent; }
  #reader { border-radius: 1.5rem; overflow: hidden; }
  #reader video { border-radius: 1.5rem; }
  .scan-frame {
    position: absolute; inset: 12%; border: 3px solid rgba(249,115,22,0.9);
    border-radius: 1rem; pointer-events: none; z-index: 10;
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
<body class="min-h-screen flex flex-col">

<header class="px-5 pt-6 pb-4">
  <div class="max-w-md mx-auto flex items-center justify-between">
    <a href="{% url 'customer_app:dashboard' %}" class="bg-white/10 backdrop-blur-sm p-2 rounded-full hover:bg-white/20 transition">
      <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
        <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M15 19l-7-7 7-7"/>
      </svg>
    </a>
    <span class="text-xs font-bold text-gray-400 uppercase tracking-wider">MDS App</span>
  </div>
</header>

<main class="flex-1 px-5 max-w-md mx-auto w-full flex flex-col">

  <div class="text-center mb-5">
    <h1 class="text-2xl font-black">📷 Scan QR ya Meza</h1>
    <p class="text-sm text-gray-400 mt-1">Weka QR code ya meza ndani ya fremu</p>
  </div>

  {% if messages %}{% for m in messages %}
  <div class="p-3 rounded-xl mb-4 text-sm font-medium
              {% if m.tags == 'error' %}bg-red-500/20 text-red-200 border border-red-500/30{% else %}bg-green-500/20 text-green-200 border border-green-500/30{% endif %}">
    {{ m }}
  </div>
  {% endfor %}{% endif %}

  <!-- CAMERA AREA -->
  <div class="relative bg-black rounded-3xl overflow-hidden aspect-square mb-4">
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
          class="w-full bg-gray-700 hover:bg-gray-600 text-white font-bold py-3 rounded-2xl transition mb-4 hidden">
    ✕ Simamisha Camera
  </button>

  <!-- MANUAL ENTRY -->
  <div class="bg-white/5 backdrop-blur-sm rounded-2xl p-4 border border-white/10">
    <p class="text-xs font-bold text-gray-300 uppercase tracking-wider mb-2">Au ingiza code kwa mkono</p>
    <form method="POST" action="{% url 'customer_app:scan_qr_process' %}" class="flex gap-2">
      {% csrf_token %}
      <input type="text" name="token" required placeholder="Weka code ya meza..."
             class="flex-1 bg-black/30 border border-white/20 rounded-xl px-3 py-2.5 text-sm text-white placeholder-gray-500 focus:outline-none focus:ring-2 focus:ring-orange-500 font-mono">
      <button type="submit"
              class="bg-orange-500 hover:bg-orange-600 text-white font-bold px-4 py-2.5 rounded-xl transition text-sm">
        →
      </button>
    </form>
    <p class="text-[10px] text-gray-500 mt-2">Code ipo kwenye QR ya meza yako au mwambie mhudumu.</p>
  </div>

  <p class="text-center text-[11px] text-gray-600 mt-4 mb-4">© 2026 MDS Restaurant Manager</p>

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
      // Ipatikane!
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
  // Tengeneza form na u-submit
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
"""

p.write_text(template, encoding="utf-8")
print(f"[OK] Template imeundwa: {p}")
