"""Ongeza chaguo la Pay Now na Pay Later kwenye order_cart.html."""
from pathlib import Path
import re

p = Path("templates/core/order_cart.html")
c = p.read_text(encoding="utf-8")

# Tafuta eneo la form ya checkout na uingize vitufe vipya
# Tunatafuta <button type="submit" ...> ndani ya form ya checkout
checkout_btn_pattern = re.compile(r'<button[^>]*type="submit"[^>]*>.*?Kamilisha.*?</button>', re.IGNORECASE | re.DOTALL)

if not checkout_btn_pattern.search(c):
    # Kama hatujaipata kwa jina "Kamilisha", tafuta button yoyote ya submit kwenye form
    checkout_btn_pattern = re.compile(r'<button[^>]*type="submit"[^>]*>.*?</button>', re.IGNORECASE | re.DOTALL)

new_buttons = """
<div class="grid grid-cols-1 md:grid-cols-2 gap-4 mt-6">
    <!-- Pay Now Button -->
    <button type="submit" name="payment_option" value="PAY_NOW" class="w-full bg-orange-500 text-white font-extrabold px-6 py-4 rounded-xl hover:bg-orange-600 transition shadow-lg text-lg flex justify-center items-center gap-2">
        💳 LIPA SASA (Pay Now)
    </button>
    
    <!-- Pay Later Button -->
    <button type="submit" name="payment_option" value="PAY_LATER" class="w-full bg-gray-800 text-white font-extrabold px-6 py-4 rounded-xl hover:bg-gray-900 transition shadow-lg text-lg flex justify-center items-center gap-2">
        🕒 LIPA BAADAYE (Pay Later)
    </button>
</div>
"""

if "name=\"payment_option\"" not in c:
    # Badilisha kitufe cha zamani na hivi vipya
    c = checkout_btn_pattern.sub(new_buttons, c, count=1)
    
    # Hakikisha kuna input ya jina na simu (kama ilikuwa haipo, tunaiongeza kwa usalama)
    if 'name="customer_name"' not in c:
        customer_fields = """
        <div class="mb-4">
            <label class="block text-gray-700 font-bold mb-2">Jina Lako</label>
            <input type="text" name="customer_name" class="w-full border-2 border-gray-300 rounded-lg px-4 py-3 focus:outline-none focus:border-orange-500" placeholder="Mfano: Juma Ali">
        </div>
        <div class="mb-4">
            <label class="block text-gray-700 font-bold mb-2">Namba ya Simu</label>
            <input type="text" name="customer_phone" class="w-full border-2 border-gray-300 rounded-lg px-4 py-3 focus:outline-none focus:border-orange-500" placeholder="Mfano: 0712345678">
        </div>
        """
        c = c.replace("<form", customer_fields + "\n<form", 1)
        
    p.write_text(c, encoding="utf-8")
    print("[OK] order_cart.html imeongezwa Pay Now na Pay Later.")
else:
    print("[SKIP] order_cart.html tayari ina mabadiliko haya.")
