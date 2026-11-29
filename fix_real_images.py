"""Sasisha seed_demo ili kuvuta picha halisi kwa nguvu kwa kutumia requests."""
from pathlib import Path

p = Path("core/management/commands/seed_demo.py")
c = p.read_text(encoding="utf-8")

# 1. Badilisha import ya urllib kuwa requests
if "import urllib.request" in c:
    c = c.replace("import urllib.request", "import requests")

# 2. Hakikisha Dictionary ya Picha ipo (Tumia Unsplash links zenye uhakika)
image_dict = '''
IMAGE_URLS = {
    "Ugali Maharage": "https://images.unsplash.com/photo-1546069901-ba9599a7e63c?w=800",
    "Ugali Nyama": "https://images.unsplash.com/photo-1544025162-811114215b2e?w=800",
    "Ugali Samaki": "https://images.unsplash.com/photo-1519708227418-c8fd9a32b7a2?w=800",
    "Wali Maharage": "https://images.unsplash.com/photo-1546069901-ba9599a7e63c?w=800",
    "Wali Nyama": "https://images.unsplash.com/photo-1546069901-ba9599a7e63c?w=800",
    "Pilau ya Kuku": "https://images.unsplash.com/photo-1563379926898-05f4575a45d8?w=800",
    "Biryani ya Nyama": "https://images.unsplash.com/photo-1563379926898-05f4575a45d8?w=800",
    "Chips Mayai": "https://images.unsplash.com/photo-1573080496219-bb080dd4f877?w=800",
    "Chips Plain": "https://images.unsplash.com/photo-1573080496219-bb080dd4f877?w=800",
    "Chips Kuku": "https://images.unsplash.com/photo-1573080496219-bb080dd4f877?w=800",
    "Kuku Kwa Kupaka": "https://images.unsplash.com/photo-1598515214211-89d3c73ae83b?w=800",
    "Nyama Choma (1/2kg)": "https://images.unsplash.com/photo-1544025162-811114215b2e?w=800",
    "Mishkaki wa Ng'ombe": "https://images.unsplash.com/photo-1555939594-58d7cb561ad1?w=800",
    "Mishkaki wa Kuku": "https://images.unsplash.com/photo-1555939594-58d7cb561ad1?w=800",
    "Samosas (3pcs)": "https://images.unsplash.com/photo-1601050690597-df0568f70950?w=800",
    "Coca Cola 500ml": "https://images.unsplash.com/photo-1622483767028-3f66f32aef97?w=800",
    "Fanta 500ml": "https://images.unsplash.com/photo-1622483767028-3f66f32aef97?w=800",
    "Juice ya Embe": "https://images.unsplash.com/photo-1600271886742-f049cd451bba?w=800",
    "Juice ya Machungwa": "https://images.unsplash.com/photo-1600271886742-f049cd451bba?w=800",
}
'''
import re
# Badilisha IMAGE_URLS iliyopo
c = re.sub(r'IMAGE_URLS = \{.*?\}', image_dict.strip(), c, flags=re.DOTALL)

# 3. Badilisha Logic ya Kupakua Picha
old_loop = """                # Pakua na weka picha halisi ikiwa haipo
                if not item.image:
                    img_url = IMAGE_URLS.get(item_name)
                    if img_url:
                        try:
                            req = urllib.request.Request(img_url, headers={'User-Agent': 'Mozilla/5.0'})
                            response = urllib.request.urlopen(req, timeout=10)
                            item.image.save(f"{item.id}.jpg", ContentFile(response.read()), save=False)
                        except Exception as e:
                            self.stdout.write(f"[WARN] Imeshindwa kupakua picha ya {item_name}: {e}")
                
                item.save()"""

new_loop = """                # Pakua na weka picha halisi ikiwa haipo au haijulikani
                if not item.image or not item.image.name:
                    img_url = IMAGE_URLS.get(item_name)
                    if img_url:
                        try:
                            # Tumia requests kwa uhakika zaidi
                            headers = {'User-Agent': 'Mozilla/5.0'}
                            response = requests.get(img_url, headers=headers, timeout=15)
                            response.raise_for_status()
                            
                            # Hifadhi kwenye Cloudinary
                            item.image.save(f"menu_{item.id}.jpg", ContentFile(response.content), save=False)
                            self.stdout.write(f"[OK] Picha imepakuliwa: {item_name}")
                        except Exception as e:
                            self.stdout.write(self.style.WARNING(f"[WARN] Imeshindwa kupakua picha ya {item_name}: {e}"))
                
                item.save()"""

if "response = requests.get(img_url" not in c:
    c = c.replace(old_loop, new_loop, 1)
    p.write_text(c, encoding="utf-8")
    print("[OK] seed_demo.py imebadilishwa kutumia requests kwa nguvu.")
else:
    print("[SKIP] seed_demo.py tayari ina mabadiliko haya.")
