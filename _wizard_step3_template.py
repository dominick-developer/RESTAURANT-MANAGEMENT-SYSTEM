from pathlib import Path
from datetime import datetime

p = Path("templates/core/customer_app/onboarding.html")

if p.exists():
    backup = p.with_suffix(f".bak_{datetime.now().strftime('%Y%m%d_%H%M%S')}")
    backup.write_text(p.read_text(encoding="utf-8"), encoding="utf-8")
    print(f"[OK] Backup: {backup.name}")

template = '''{% load static %}
<!DOCTYPE html>
<html lang="sw">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<meta name="theme-color" content="#f97316">
<title>Karibu — MDS App</title>
<script src="https://cdn.tailwindcss.com"></script>
<style>
    body { background: linear-gradient(135deg, #f97316 0%, #dc2626 100%); font-family: system-ui, -apple-system, sans-serif; min-height: 100vh; }
    .step { display: none; animation: slideIn 0.3s ease-out; }
    .step.active { display: block; }
    @keyframes slideIn {
        from { opacity: 0; transform: translateX(20px); }
        to { opacity: 1; transform: translateX(0); }
    }
    .progress-bar { transition: width 0.4s cubic-bezier(0.4, 0, 0.2, 1); }
    .option-btn { transition: all 0.15s ease; }
    .option-btn:active { transform: scale(0.98); }
</style>
</head>
<body class="min-h-screen flex items-center justify-center p-4">

<div class="max-w-md w-full">

    <!-- Progress Bar -->
    <div class="mb-6 px-2">
        <div class="flex justify-between text-xs text-white/80 font-bold mb-2">
            <span id="stepLabel">Hatua 1 ya 7</span>
            <span id="percentLabel">14%</span>
        </div>
        <div class="h-2 bg-white/20 rounded-full overflow-hidden">
            <div id="progressFill" class="progress-bar h-full bg-white rounded-full" style="width: 14%"></div>
        </div>
    </div>

    <!-- Card -->
    <div class="bg-white rounded-3xl shadow-2xl p-6 md:p-8">

        <!-- Errors -->
        {% if show_errors and messages %}
        <div class="mb-4 space-y-2">
            {% for m in messages %}
            <div class="p-3 rounded-xl bg-red-50 border border-red-200 text-red-800 text-sm">⚠️ {{ m }}</div>
            {% endfor %}
        </div>
        {% endif %}

        <!-- Form -->
        <form id="wizardForm" method="POST" action="{% url 'customer_app:save_onboarding' %}">
            {% csrf_token %}
            {% if request.GET.next %}
            <input type="hidden" name="next" value="{{ request.GET.next }}">
            {% endif %}

            <!-- ═══ STEP 1: FULL NAME ═══ -->
            <div class="step active" data-step="1">
                <div class="text-center mb-6">
                    <div class="text-5xl mb-3">👋</div>
                    <h2 class="text-2xl font-black text-gray-900">Karibu!</h2>
                    <p class="text-gray-500 text-sm mt-1">Tuanze na jina lako</p>
                </div>
                <label class="block text-sm font-bold text-gray-700 mb-2">Jina lako kamili ni nani?</label>
                <input type="text" name="full_name" id="full_name" required autofocus
                       value="{{ form_data.full_name|default:'' }}"
                       placeholder="Mfano: Juma Ali"
                       class="w-full border-2 border-gray-300 rounded-xl px-4 py-3 text-lg focus:outline-none focus:border-orange-500 transition">
                <button type="button" onclick="nextStep()" class="w-full mt-4 bg-gradient-to-r from-orange-500 to-red-500 text-white font-extrabold py-3.5 rounded-xl shadow-lg text-lg">
                    Endelea →
                </button>
            </div>

            <!-- ═══ STEP 2: PHONE ═══ -->
            <div class="step" data-step="2">
                <div class="text-center mb-6">
                    <div class="text-5xl mb-3">📱</div>
                    <h2 class="text-2xl font-black text-gray-900">Namba yako?</h2>
                    <p class="text-gray-500 text-sm mt-1">Kwa taarifa za oda (si lazima)</p>
                </div>
                <label class="block text-sm font-bold text-gray-700 mb-2">Namba ya simu</label>
                <input type="tel" name="phone" id="phone"
                       value="{{ form_data.phone|default:'' }}"
                       placeholder="0712345678"
                       class="w-full border-2 border-gray-300 rounded-xl px-4 py-3 text-lg focus:outline-none focus:border-orange-500 transition">
                <p class="text-xs text-gray-400 mt-2">Unaweza kuruka hatua hii</p>
                <div class="flex gap-2 mt-4">
                    <button type="button" onclick="prevStep()" class="w-1/3 bg-gray-100 text-gray-700 font-bold py-3.5 rounded-xl">← Rudi</button>
                    <button type="button" onclick="nextStep()" class="w-2/3 bg-gradient-to-r from-orange-500 to-red-500 text-white font-extrabold py-3.5 rounded-xl shadow-lg text-lg">Endelea →</button>
                </div>
            </div>

            <!-- ═══ STEP 3: USERNAME (guests only) ═══ -->
            {% if not is_logged_in %}
            <div class="step" data-step="3">
                <div class="text-center mb-6">
                    <div class="text-5xl mb-3">🔑</div>
                    <h2 class="text-2xl font-black text-gray-900">Jina la kuingia</h2>
                    <p class="text-gray-500 text-sm mt-1">Tumia hii kuingia baadaye</p>
                </div>
                <label class="block text-sm font-bold text-gray-700 mb-2">Username (jina la kuingia)</label>
                <input type="text" name="username" id="username" required
                       value="{{ form_data.username|default:'' }}"
                       placeholder="mfano: juma_ali"
                       class="w-full border-2 border-gray-300 rounded-xl px-4 py-3 text-lg focus:outline-none focus:border-orange-500 transition">
                <p class="text-xs text-gray-400 mt-2">Herufi, namba, dot au underscore tu</p>
                <div class="flex gap-2 mt-4">
                    <button type="button" onclick="prevStep()" class="w-1/3 bg-gray-100 text-gray-700 font-bold py-3.5 rounded-xl">← Rudi</button>
                    <button type="button" onclick="nextStep()" class="w-2/3 bg-gradient-to-r from-orange-500 to-red-500 text-white font-extrabold py-3.5 rounded-xl shadow-lg text-lg">Endelea →</button>
                </div>
            </div>

            <!-- ═══ STEP 4: PASSWORD ═══ -->
            <div class="step" data-step="4">
                <div class="text-center mb-6">
                    <div class="text-5xl mb-3">🔒</div>
                    <h2 class="text-2xl font-black text-gray-900">Neno la siri</h2>
                    <p class="text-gray-500 text-sm mt-1">Liwe salama (angalau herufi 8)</p>
                </div>
                <label class="block text-sm font-bold text-gray-700 mb-2">Neno la siri</label>
                <input type="password" name="password" id="password" required minlength="8"
                       placeholder="Angalau herufi 8"
                       class="w-full border-2 border-gray-300 rounded-xl px-4 py-3 text-lg focus:outline-none focus:border-orange-500 mb-3 transition">
                <label class="block text-sm font-bold text-gray-700 mb-2">Rudia neno la siri</label>
                <input type="password" name="password2" id="password2" required minlength="8"
                       placeholder="Rudia neno la siri"
                       class="w-full border-2 border-gray-300 rounded-xl px-4 py-3 text-lg focus:outline-none focus:border-orange-500 transition">
                <div class="flex gap-2 mt-4">
                    <button type="button" onclick="prevStep()" class="w-1/3 bg-gray-100 text-gray-700 font-bold py-3.5 rounded-xl">← Rudi</button>
                    <button type="button" onclick="nextStep()" class="w-2/3 bg-gradient-to-r from-orange-500 to-red-500 text-white font-extrabold py-3.5 rounded-xl shadow-lg text-lg">Endelea →</button>
                </div>
            </div>
            {% endif %}

            <!-- ═══ STEP 5: MEAL TYPE ═══ -->
            <div class="step" data-step="5">
                <div class="text-center mb-6">
                    <div class="text-5xl mb-3">🍽️</div>
                    <h2 class="text-2xl font-black text-gray-900">Unapendelea kula lini?</h2>
                    <p class="text-gray-500 text-sm mt-1">Tutakukumbusha kila siku</p>
                </div>
                <div class="space-y-2">
                    <label class="option-btn block cursor-pointer">
                        <input type="radio" name="preferred_meal_type" value="BREAKFAST" class="peer sr-only" {% if form_data.preferred_meal_type == "BREAKFAST" %}checked{% endif %}>
                        <div class="p-4 border-2 border-gray-200 rounded-xl peer-checked:border-orange-500 peer-checked:bg-orange-50 transition text-center">
                            <span class="text-2xl">🌅</span>
                            <p class="font-bold text-gray-900 mt-1">Asubuhi (Breakfast)</p>
                        </div>
                    </label>
                    <label class="option-btn block cursor-pointer">
                        <input type="radio" name="preferred_meal_type" value="LUNCH" class="peer sr-only" {% if not form_data.preferred_meal_type or form_data.preferred_meal_type == "LUNCH" %}checked{% endif %}>
                        <div class="p-4 border-2 border-gray-200 rounded-xl peer-checked:border-orange-500 peer-checked:bg-orange-50 transition text-center">
                            <span class="text-2xl">☀️</span>
                            <p class="font-bold text-gray-900 mt-1">Mchana (Lunch)</p>
                        </div>
                    </label>
                    <label class="option-btn block cursor-pointer">
                        <input type="radio" name="preferred_meal_type" value="DINNER" class="peer sr-only" {% if form_data.preferred_meal_type == "DINNER" %}checked{% endif %}>
                        <div class="p-4 border-2 border-gray-200 rounded-xl peer-checked:border-orange-500 peer-checked:bg-orange-50 transition text-center">
                            <span class="text-2xl">🌙</span>
                            <p class="font-bold text-gray-900 mt-1">Jioni (Dinner)</p>
                        </div>
                    </label>
                </div>
                <div class="flex gap-2 mt-4">
                    <button type="button" onclick="prevStep()" class="w-1/3 bg-gray-100 text-gray-700 font-bold py-3.5 rounded-xl">← Rudi</button>
                    <button type="button" onclick="nextStep()" class="w-2/3 bg-gradient-to-r from-orange-500 to-red-500 text-white font-extrabold py-3.5 rounded-xl shadow-lg text-lg">Endelea →</button>
                </div>
            </div>

            <!-- ═══ STEP 6: TIME ═══ -->
            <div class="step" data-step="6">
                <div class="text-center mb-6">
                    <div class="text-5xl mb-3">🕐</div>
                    <h2 class="text-2xl font-black text-gray-900">Saa ngapi?</h2>
                    <p class="text-gray-500 text-sm mt-1">Muda unaopendelea kula</p>
                </div>
                <label class="block text-sm font-bold text-gray-700 mb-2">Chagua muda</label>
                <input type="time" name="preferred_eat_time" id="preferred_eat_time"
                       value="{{ form_data.preferred_eat_time|default:'13:00' }}"
                       class="w-full border-2 border-gray-300 rounded-xl px-4 py-3 text-lg focus:outline-none focus:border-orange-500 transition">
                <div class="flex gap-2 mt-4">
                    <button type="button" onclick="prevStep()" class="w-1/3 bg-gray-100 text-gray-700 font-bold py-3.5 rounded-xl">← Rudi</button>
                    <button type="button" onclick="nextStep()" class="w-2/3 bg-gradient-to-r from-orange-500 to-red-500 text-white font-extrabold py-3.5 rounded-xl shadow-lg text-lg">Endelea →</button>
                </div>
            </div>

            <!-- ═══ STEP 7: LANGUAGE ═══ -->
            <div class="step" data-step="7">
                <div class="text-center mb-6">
                    <div class="text-5xl mb-3">🌍</div>
                    <h2 class="text-2xl font-black text-gray-900">Lugha?</h2>
                    <p class="text-gray-500 text-sm mt-1">Lugha unayopendelea</p>
                </div>
                <div class="space-y-2">
                    <label class="option-btn block cursor-pointer">
                        <input type="radio" name="language" value="sw" class="peer sr-only" {% if not form_data.language or form_data.language == "sw" %}checked{% endif %}>
                        <div class="p-4 border-2 border-gray-200 rounded-xl peer-checked:border-orange-500 peer-checked:bg-orange-50 transition text-center">
                            <p class="font-bold text-gray-900">🇹🇿 Kiswahili</p>
                        </div>
                    </label>
                    <label class="option-btn block cursor-pointer">
                        <input type="radio" name="language" value="en" class="peer sr-only" {% if form_data.language == "en" %}checked{% endif %}>
                        <div class="p-4 border-2 border-gray-200 rounded-xl peer-checked:border-orange-500 peer-checked:bg-orange-50 transition text-center">
                            <p class="font-bold text-gray-900">🇬🇧 English</p>
                        </div>
                    </label>
                </div>
                <div class="flex gap-2 mt-4">
                    <button type="button" onclick="prevStep()" class="w-1/3 bg-gray-100 text-gray-700 font-bold py-3.5 rounded-xl">← Rudi</button>
                    <button type="submit" class="w-2/3 bg-gradient-to-r from-emerald-500 to-green-600 text-white font-extrabold py-3.5 rounded-xl shadow-lg text-lg">
                        Maliza ✓
                    </button>
                </div>
            </div>

        </form>
    </div>

    <p class="text-center text-xs text-white/70 mt-6">
        Una akaunti tayari? <a href="{% url 'customer_login' %}" class="text-white font-bold underline">Ingia →</a>
    </p>
</div>

<script>
const TOTAL_STEPS = 7;
const IS_LOGGED_IN = {{ is_logged_in|yesno:"true,false" }};
let currentStep = 1;

// Steps to skip kama logged-in
const SKIP_STEPS_IF_LOGGED_IN = [3, 4];

function updateUI() {
    document.querySelectorAll(".step").forEach(s => {
        const stepNum = parseInt(s.dataset.step);
        s.classList.toggle("active", stepNum === currentStep);
    });

    const percent = Math.round((currentStep / TOTAL_STEPS) * 100);
    document.getElementById("progressFill").style.width = percent + "%";
    document.getElementById("stepLabel").textContent = `Hatua ${currentStep} ya ${TOTAL_STEPS}`;
    document.getElementById("percentLabel").textContent = percent + "%";

    // Focus first input
    const activeStep = document.querySelector(`.step[data-step="${currentStep}"]`);
    const firstInput = activeStep.querySelector("input:not([type=hidden]):not([type=radio]), select");
    if (firstInput) setTimeout(() => firstInput.focus(), 100);
}

function validateStep(step) {
    const container = document.querySelector(`.step[data-step="${step}"]`);
    const inputs = container.querySelectorAll("input[required], select[required]");

    for (const input of inputs) {
        if (!input.checkValidity()) {
            input.reportValidity();
            return false;
        }
    }

    // Special: password match
    if (step === 4) {
        const p1 = document.getElementById("password");
        const p2 = document.getElementById("password2");
        if (p1.value !== p2.value) {
            alert("Maneno ya siri hayafanani!");
            return false;
        }
        if (p1.value.length < 8) {
            alert("Neno la siri liwe angalau herufi 8.");
            return false;
        }
    }

    return true;
}

function nextStep() {
    if (!validateStep(currentStep)) return;

    let next = currentStep + 1;
    // Skip username/password kama logged-in
    if (IS_LOGGED_IN) {
        while (SKIP_STEPS_IF_LOGGED_IN.includes(next)) next++;
    }
    if (next > TOTAL_STEPS) {
        document.getElementById("wizardForm").submit();
        return;
    }
    currentStep = next;
    updateUI();
}

function prevStep() {
    let prev = currentStep - 1;
    if (IS_LOGGED_IN) {
        while (SKIP_STEPS_IF_LOGGED_IN.includes(prev)) prev--;
    }
    if (prev < 1) return;
    currentStep = prev;
    updateUI();
}

// Init
{% if error_step %}
currentStep = {{ error_step }};
{% endif %}
updateUI();

// Enter key → next
document.getElementById("wizardForm").addEventListener("keydown", (e) => {
    if (e.key === "Enter" && e.target.tagName !== "TEXTAREA") {
        e.preventDefault();
        nextStep();
    }
});
</script>
</body>
</html>'''

p.write_text(template, encoding="utf-8")
print("[OK] onboarding.html imeandikwa (multi-step wizard)")
