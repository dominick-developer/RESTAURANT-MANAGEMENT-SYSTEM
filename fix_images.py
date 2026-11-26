"""
Download real food photos for all menu items.
Uses Wikimedia Commons search + TheMealDB + Foodish fallbacks.
"""
import os
import time
import requests
import django

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
django.setup()

from django.core.files.base import ContentFile
from core.models import MenuItem


HEADERS = {"User-Agent": "MDS-Restaurant-Manager/1.0 (educational project)"}


# ═══════════════════════════════════════════════════
# SOURCE 1: Wikimedia Commons Search
# ═══════════════════════════════════════════════════
def wikimedia_search(query, timeout=10):
    api = "https://commons.wikimedia.org/w/api.php"
    params = {
        "action": "query",
        "generator": "search",
        "gsrsearch": f"file: {query} food",
        "gsrnamespace": "6",
        "gsrlimit": "8",
        "prop": "imageinfo",
        "iiprop": "url|size|mime",
        "iiurlwidth": "800",
        "format": "json",
    }
    try:
        r = requests.get(api, params=params, timeout=timeout, headers=HEADERS)
        data = r.json()
        pages = data.get("query", {}).get("pages", {})
        for page_id, page in pages.items():
            infos = page.get("imageinfo", [])
            if not infos:
                continue
            info = infos[0]
            url = info.get("thumburl") or info.get("url")
            mime = info.get("mime", "")
            size = info.get("size", 0)
            if url and "image" in mime and size > 5000:
                return url
    except Exception as e:
        print(f"      [wiki err] {e}")
    return None


# ═══════════════════════════════════════════════════
# SOURCE 2: TheMealDB (English food names)
# ═══════════════════════════════════════════════════
def themealdb_search(query, timeout=10):
    url = "https://www.themealdb.com/api/json/v1/1/search.php"
    try:
        r = requests.get(url, params={"s": query}, timeout=timeout, headers=HEADERS)
        data = r.json()
        meals = data.get("meals") or []
        if meals:
            return meals[0].get("strMealThumb")
    except Exception as e:
        print(f"      [mealdb err] {e}")
    return None


# ═══════════════════════════════════════════════════
# SOURCE 3: Foodish API (random food images)
# ═══════════════════════════════════════════════════
def foodish_fallback(timeout=10):
    try:
        r = requests.get("https://foodish-api.com/api/", timeout=timeout, headers=HEADERS)
        data = r.json()
        return data.get("image")
    except Exception as e:
        print(f"      [foodish err] {e}")
    return None


# ═══════════════════════════════════════════════════
# DOWNLOAD + SAVE
# ═══════════════════════════════════════════════════
def download_bytes(url, timeout=15):
    try:
        r = requests.get(url, timeout=timeout, headers=HEADERS)
        if r.status_code == 200 and len(r.content) > 3000:
            return r.content
    except Exception as e:
        print(f"      [dl err] {e}")
    return None


def attach_image(item, search_queries):
    """
    Jaribu queries kadhaa. Kwa kila query, jaribu sources kadhaa.
    search_queries: list ya dicts {wiki: ..., mealdb: ...}
    """
    for q in search_queries:
        # 1. Wikimedia
        if q.get("wiki"):
            url = wikimedia_search(q["wiki"])
            if url:
                print(f"      ✓ Wikimedia: {q['wiki']}")
                data = download_bytes(url)
                if data:
                    save_to_item(item, data)
                    return True

        # 2. TheMealDB
        if q.get("mealdb"):
            url = themealdb_search(q["mealdb"])
            if url:
                print(f"      ✓ TheMealDB: {q['mealdb']}")
                data = download_bytes(url)
                if data:
                    save_to_item(item, data)
                    return True

        time.sleep(0.3)  # polite rate limit

    # 3. Foodish fallback
    url = foodish_fallback()
    if url:
        print(f"      ✓ Foodish fallback")
        data = download_bytes(url)
        if data:
            save_to_item(item, data)
            return True

    print(f"      ✗ No image found")
    return False


def save_to_item(item, data):
    filename = item.name_en.lower().replace(" ", "_").replace("/", "-").replace("&", "and").replace("(", "").replace(")", "") + ".jpg"
    item.image.save(filename, ContentFile(data), save=True)


# ═══════════════════════════════════════════════════
# SEARCH MAP (item name → [queries])
# ═══════════════════════════════════════════════════
SEARCH_MAP = {
    "Chapati & Beans": [
        {"wiki": "Chapati", "mealdb": "Chapati"},
        {"wiki": "Roti"},
    ],
    "Mandazi (3pcs)": [
        {"wiki": "Mandazi"},
        {"wiki": "Doughnut"},
    ],
    "Millet Porridge": [
        {"wiki": "Millet porridge"},
        {"wiki": "Uji (food)"},
    ],
    "Egg Sandwich": [
        {"mealdb": "Egg Sandwich"},
        {"wiki": "Egg sandwich"},
    ],
    "Milk Tea": [
        {"wiki": "Milk tea"},
        {"wiki": "Chai"},
    ],
    "Chicken & Rice": [
        {"mealdb": "Chicken"},
        {"wiki": "Chicken and rice"},
        {"wiki": "Wali"},
    ],
    "Ugali & Fish": [
        {"wiki": "Ugali"},
        {"wiki": "Tilapia"},
    ],
    "Beef Stew & Rice": [
        {"mealdb": "Beef"},
        {"wiki": "Beef stew"},
    ],
    "Chicken Pilau": [
        {"wiki": "Pilau"},
        {"mealdb": "Pilau"},
    ],
    "Rice & Beans": [
        {"mealdb": "Beans"},
        {"wiki": "Rice and beans"},
    ],
    "Chips Mayai": [
        {"wiki": "Chips mayai"},
        {"wiki": "Omelette"},
    ],
    "Nyama Choma & Ugali": [
        {"wiki": "Nyama choma"},
        {"wiki": "Grilled meat"},
    ],
    "Wali Samaki": [
        {"wiki": "Fried fish"},
        {"wiki": "Fish and rice"},
    ],
    "Beef Burger": [
        {"mealdb": "Beef Burger"},
        {"wiki": "Hamburger"},
    ],
    "Chicken Burger": [
        {"mealdb": "Chicken Burger"},
        {"mealdb": "Chicken"},
    ],
    "Pizza Margherita": [
        {"mealdb": "Pizza"},
        {"wiki": "Pizza Margherita"},
    ],
    "French Fries": [
        {"mealdb": "Fries"},
        {"wiki": "French fries"},
    ],
    "Samosa (2pcs)": [
        {"wiki": "Samosa"},
        {"mealdb": "Samosa"},
    ],
    "Fresh Orange Juice": [
        {"wiki": "Orange juice"},
        {"mealdb": "Orange"},
    ],
    "Fresh Mango Juice": [
        {"wiki": "Mango juice"},
        {"wiki": "Mango"},
    ],
    "Soda": [
        {"wiki": "Soft drink"},
        {"wiki": "Cola"},
    ],
    "Bottled Water": [
        {"wiki": "Bottled water"},
        {"wiki": "Mineral water"},
    ],
    "Coffee": [
        {"wiki": "Coffee cup"},
        {"mealdb": "Coffee"},
    ],
    "Banana Smoothie": [
        {"wiki": "Banana smoothie"},
        {"wiki": "Smoothie"},
    ],
    "Ice Cream": [
        {"wiki": "Ice cream"},
        {"mealdb": "Ice cream"},
    ],
    "Cake Slice": [
        {"wiki": "Chocolate cake"},
        {"mealdb": "Chocolate Cake"},
    ],
    "Fruit Salad": [
        {"wiki": "Fruit salad"},
        {"mealdb": "Fruit Salad"},
    ],
    "Kachori": [
        {"wiki": "Kachori"},
        {"mealdb": "Kachori"},
    ],
    "Bhajia": [
        {"wiki": "Bhajji"},
        {"wiki": "Pakora"},
    ],
    "Roasted Maize": [
        {"wiki": "Roasted corn"},
        {"wiki": "Maize"},
    ],
}


# ═══════════════════════════════════════════════════
# MAIN
# ═══════════════════════════════════════════════════
def main():
    items = MenuItem.objects.filter(image="").order_by("category__sort_order", "name_en")
    total = items.count()

    if total == 0:
        print("Hakuna items zenye image=''. Tayari zote zina picha.")
        return

    print("=" * 70)
    print(f"DOWNLOADING IMAGES for {total} items")
    print("=" * 70)

    success = 0
    failed = 0

    for i, item in enumerate(items, 1):
        print(f"\n[{i}/{total}] {item.name_en}")

        queries = SEARCH_MAP.get(item.name_en)
        if not queries:
            # Fallback kwa items zisizojulikana – tumia jina la item
            queries = [{"wiki": item.name_en, "mealdb": item.name_en}]

        try:
            if attach_image(item, queries):
                success += 1
            else:
                failed += 1
        except Exception as e:
            print(f"      ✗ ERROR: {e}")
            failed += 1

        time.sleep(0.5)  # polite rate limit

    print("\n" + "=" * 70)
    print(f"DONE: {success} zimefanikiwa, {failed} zimeshindikana")
    print("=" * 70)


if __name__ == "__main__":
    main()