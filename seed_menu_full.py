import os
import urllib.request
import django
from io import BytesIO
from decimal import Decimal

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
django.setup()

from django.core.files.base import ContentFile
from core.models import (
    Restaurant, MenuCategory, MenuItem, MenuItemVariant, KitchenStation,
)


# ═══════════════════════════════════════════════════
# IMAGE DOWNLOAD
# ═══════════════════════════════════════════════════
def download_image(keyword, timeout=8):
    url = f"https://loremflickr.com/600/600/{keyword.replace(' ', ',')},food"
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            data = resp.read()
            if len(data) > 2000:
                return data
    except Exception as e:
        print(f"     [WARN] download failed: {e}")
    return None


def fallback_image(text):
    """Pillow-generated placeholder kama download inashindikana."""
    try:
        from PIL import Image, ImageDraw, ImageFont
    except ImportError:
        return None

    img = Image.new("RGB", (800, 800), color="#142B45")
    draw = ImageDraw.Draw(img)

    # Gradient
    for y in range(800):
        r = int(20 + (244 - 20) * (y / 800) * 0.3)
        g = int(43 + (119 - 43) * (y / 800) * 0.3)
        b = int(69 + (33 - 69) * (y / 800) * 0.3)
        draw.line([(0, y), (800, y)], fill=(r, g, b))

    font = None
    for fname in ["arial.ttf", "segoeui.ttf", "calibri.ttf"]:
        try:
            font = ImageFont.truetype(fname, 64)
            break
        except Exception:
            continue
    if not font:
        font = ImageFont.load_default()

    # Wrap text
    words = text.split()
    lines = []
    current = ""
    for w in words:
        test = (current + " " + w).strip()
        try:
            bbox = draw.textbbox((0, 0), test, font=font)
            if bbox[2] > 700:
                lines.append(current)
                current = w
            else:
                current = test
        except Exception:
            current = test
    if current:
        lines.append(current)

    total_h = len(lines) * 80
    start_y = (800 - total_h) // 2
    for i, line in enumerate(lines):
        try:
            bbox = draw.textbbox((0, 0), line, font=font)
            w = bbox[2] - bbox[0]
        except Exception:
            w = len(line) * 30
        draw.text(((800 - w) // 2, start_y + i * 80), line, fill="#F47721", font=font)

    buffer = BytesIO()
    img.save(buffer, format="JPEG", quality=85)
    return buffer.getvalue()


def save_image(item, keyword):
    data = download_image(keyword)
    if not data:
        print(f"     [FALLBACK] Generating placeholder image")
        data = fallback_image(item.name_en)
    if not data:
        print(f"     [SKIP] No image available")
        return False

    filename = item.name_en.lower().replace(" ", "_").replace("/", "-").replace("&", "and") + ".jpg"
    item.image.save(filename, ContentFile(data), save=True)
    print(f"     [IMG] {filename}")
    return True


# ═══════════════════════════════════════════════════
# MENU DATA – 31 items, 6 categories
# ═══════════════════════════════════════════════════
MENU = {
    "Breakfast": {
        "sw": "Kiamsha Kinywa", "sort": 1, "station": "kitchen",
        "items": [
            {"name_en": "Chapati & Beans", "name_sw": "Chapati na Maharage",
             "desc_en": "Soft chapati served with beans stew",
             "desc_sw": "Chapati laini na maharage ya kupikwa",
             "price": 3000, "prep": 10, "keyword": "chapati beans"},
            {"name_en": "Mandazi (3pcs)", "name_sw": "Mandazi (vipande 3)",
             "desc_en": "Sweet fried dough, 3 pieces",
             "desc_sw": "Mandazi matamu ya kukaanga, vipande 3",
             "price": 1500, "prep": 5, "keyword": "mandazi"},
            {"name_en": "Millet Porridge", "name_sw": "Uji wa Wimbi",
             "desc_en": "Traditional millet porridge with milk",
             "desc_sw": "Uji wa wimbi wa asili na maziwa",
             "price": 2000, "prep": 5, "keyword": "porridge"},
            {"name_en": "Egg Sandwich", "name_sw": "Sandwich ya Mayai",
             "desc_en": "Toasted bread with egg and vegetables",
             "desc_sw": "Mkate uliokaushwa na mayai na mboga",
             "price": 4000, "prep": 8, "keyword": "egg sandwich"},
            {"name_en": "Milk Tea", "name_sw": "Chai ya Maziwa",
             "desc_en": "Hot tea with milk and sugar",
             "desc_sw": "Chai moto na maziwa na sukari",
             "price": 1500, "prep": 3, "keyword": "milk tea"},
        ],
    },
    "Main Dishes": {
        "sw": "Vyakula Vikuu", "sort": 2, "station": "kitchen",
        "items": [
            {"name_en": "Chicken & Rice", "name_sw": "Kuku na Wali",
             "desc_en": "Grilled chicken with steamed rice",
             "desc_sw": "Kuku wa kuchoma na wali wa kupikwa",
             "price": 8000, "prep": 20, "keyword": "grilled chicken rice",
             "variants": [
                 {"name": "Small", "delta": 0},
                 {"name": "Medium", "delta": 1500},
                 {"name": "Large", "delta": 3000},
             ]},
            {"name_en": "Ugali & Fish", "name_sw": "Ugali na Samaki",
             "desc_en": "Fresh tilapia fish with ugali",
             "desc_sw": "Samaki fresh wa tilapia na ugali",
             "price": 7000, "prep": 15, "keyword": "fish ugali"},
            {"name_en": "Beef Stew & Rice", "name_sw": "Nyama ya Ng'ombe na Wali",
             "desc_en": "Slow-cooked beef stew with rice",
             "desc_sw": "Nyama ya ng'ombe iliyopikwa polepole na wali",
             "price": 9000, "prep": 18, "keyword": "beef stew rice",
             "variants": [
                 {"name": "Half", "delta": 0},
                 {"name": "Full", "delta": 2500},
             ]},
            {"name_en": "Chicken Pilau", "name_sw": "Pilau ya Kuku",
             "desc_en": "Spiced rice with chicken pieces",
             "desc_sw": "Wali wa viungo na vipande vya kuku",
             "price": 8500, "prep": 25, "keyword": "chicken pilau"},
            {"name_en": "Rice & Beans", "name_sw": "Wali Maharage",
             "desc_en": "Steamed rice with bean stew",
             "desc_sw": "Wali wa kupikwa na maharage",
             "price": 5000, "prep": 12, "keyword": "rice beans"},
            {"name_en": "Chips Mayai", "name_sw": "Chipsi Mayai",
             "desc_en": "French fries mixed with egg omelette",
             "desc_sw": "Chipsi zilizochanganywa na mayai ya omelette",
             "price": 4500, "prep": 10, "keyword": "chips mayai"},
            {"name_en": "Nyama Choma & Ugali", "name_sw": "Nyama Choma na Ugali",
             "desc_en": "Grilled beef with ugali and kachumbari",
             "desc_sw": "Nyama ya kuchoma na ugali na kachumbari",
             "price": 12000, "prep": 30, "keyword": "nyama choma"},
            {"name_en": "Wali Samaki", "name_sw": "Wali Samaki",
             "desc_en": "Rice with fried fish and vegetables",
             "desc_sw": "Wali na samaki wa kukaanga na mboga",
             "price": 7500, "prep": 20, "keyword": "fried fish rice"},
        ],
    },
    "Fast Food": {
        "sw": "Chakula cha Haraka", "sort": 3, "station": "kitchen",
        "items": [
            {"name_en": "Beef Burger", "name_sw": "Burger ya Nyama",
             "desc_en": "Beef patty, lettuce, tomato, cheese",
             "desc_sw": "Nyama ya ng'ombe, lettuce, nyanya, jibini",
             "price": 8000, "prep": 12, "keyword": "beef burger"},
            {"name_en": "Chicken Burger", "name_sw": "Burger ya Kuku",
             "desc_en": "Crispy chicken fillet with fresh vegetables",
             "desc_sw": "Kuku wa kukaanga na mboga fresh",
             "price": 7500, "prep": 12, "keyword": "chicken burger"},
            {"name_en": "Pizza Margherita", "name_sw": "Pizza Margherita",
             "desc_en": "Classic pizza with tomato and cheese",
             "desc_sw": "Pizza ya asili na nyanya na jibini",
             "price": 12000, "prep": 25, "keyword": "pizza margherita",
             "variants": [
                 {"name": "Small (8\")", "delta": 0},
                 {"name": "Medium (10\")", "delta": 3000},
                 {"name": "Large (12\")", "delta": 6000},
             ]},
            {"name_en": "French Fries", "name_sw": "Chipsi",
             "desc_en": "Crispy potato fries",
             "desc_sw": "Chipsi za viazi zilizokaangwa",
             "price": 3000, "prep": 8, "keyword": "french fries",
             "variants": [
                 {"name": "Regular", "delta": 0},
                 {"name": "Large", "delta": 1500},
             ]},
            {"name_en": "Samosa (2pcs)", "name_sw": "Samosa (vipande 2)",
             "desc_en": "Crispy triangles with beef filling",
             "desc_sw": "Pembe tatu za kukaanga zenye nyama",
             "price": 1000, "prep": 5, "keyword": "samosa"},
        ],
    },
    "Beverages": {
        "sw": "Vinywaji", "sort": 4, "station": "beverages",
        "items": [
            {"name_en": "Fresh Orange Juice", "name_sw": "Juice ya Chungwa",
             "desc_en": "Freshly squeezed orange juice",
             "desc_sw": "Juice ya chungwa iliyokamuliwa fresh",
             "price": 2500, "prep": 3, "keyword": "orange juice"},
            {"name_en": "Fresh Mango Juice", "name_sw": "Juice ya Embe",
             "desc_en": "Fresh mango juice",
             "desc_sw": "Juice ya embe fresh",
             "price": 2500, "prep": 3, "keyword": "mango juice"},
            {"name_en": "Soda", "name_sw": "Soda",
             "desc_en": "Coke, Fanta, Sprite, Krest",
             "desc_sw": "Coke, Fanta, Sprite, Krest",
             "price": 1500, "prep": 1, "keyword": "soda bottle",
             "variants": [
                 {"name": "300ml", "delta": 0},
                 {"name": "500ml", "delta": 500},
                 {"name": "1.5L", "delta": 2000},
             ]},
            {"name_en": "Bottled Water", "name_sw": "Maji ya Chupa",
             "desc_en": "Chilled mineral water 500ml",
             "desc_sw": "Maji ya chupa ya baridi 500ml",
             "price": 1000, "prep": 1, "keyword": "water bottle"},
            {"name_en": "Coffee", "name_sw": "Kahawa",
             "desc_en": "Hot black coffee",
             "desc_sw": "Kahawa moto nyeusi",
             "price": 2000, "prep": 4, "keyword": "coffee cup"},
            {"name_en": "Banana Smoothie", "name_sw": "Smoothie ya Ndizi",
             "desc_en": "Creamy banana smoothie",
             "desc_sw": "Smoothie ya ndizi yenye krimu",
             "price": 3500, "prep": 5, "keyword": "banana smoothie"},
        ],
    },
    "Desserts": {
        "sw": "Vitindamlo", "sort": 5, "station": "kitchen",
        "items": [
            {"name_en": "Ice Cream", "name_sw": "Ice Cream",
             "desc_en": "Vanilla or chocolate ice cream",
             "desc_sw": "Ice cream ya vanila au chokoleti",
             "price": 3000, "prep": 2, "keyword": "ice cream"},
            {"name_en": "Cake Slice", "name_sw": "Kipande cha Keki",
             "desc_en": "Chocolate or vanilla cake slice",
             "desc_sw": "Kipande cha keki ya chokoleti au vanila",
             "price": 2500, "prep": 1, "keyword": "cake slice"},
            {"name_en": "Fruit Salad", "name_sw": "Saladi ya Matunda",
             "desc_en": "Fresh seasonal fruits",
             "desc_sw": "Matunda fresh ya msimu",
             "price": 3000, "prep": 5, "keyword": "fruit salad"},
        ],
    },
    "Snacks": {
        "sw": "Vitafunio", "sort": 6, "station": "kitchen",
        "items": [
            {"name_en": "Kachori", "name_sw": "Kachori",
             "desc_en": "Spiced lentil balls, 4 pieces",
             "desc_sw": "Mipira ya dengu ya viungo, vipande 4",
             "price": 1500, "prep": 8, "keyword": "kachori"},
            {"name_en": "Bhajia", "name_sw": "Bhajia",
             "desc_en": "Spiced potato fritters",
             "desc_sw": "Viazi vya viungo vilivyokaangwa",
             "price": 2000, "prep": 10, "keyword": "bhajia"},
            {"name_en": "Roasted Maize", "name_sw": "Mahindi ya Kuchoma",
             "desc_en": "Grilled corn on the cob",
             "desc_sw": "Mahindi ya kuchoma",
             "price": 2000, "prep": 8, "keyword": "roasted corn"},
        ],
    },
}


# ═══════════════════════════════════════════════════
# MAIN
# ═══════════════════════════════════════════════════
def main():
    restaurant = Restaurant.objects.first()
    if not restaurant:
        print("ERROR: Hakuna restaurant. Run seed ya msingi kwanza.")
        return

    # Get/create stations
    main_kitchen = KitchenStation.objects.filter(
        restaurant=restaurant, name__icontains="main"
    ).first()
    if not main_kitchen:
        main_kitchen = KitchenStation.objects.create(restaurant=restaurant, name="Main Kitchen")
    beverages = KitchenStation.objects.filter(
        restaurant=restaurant, name__icontains="bever"
    ).first()
    if not beverages:
        beverages = KitchenStation.objects.create(restaurant=restaurant, name="Beverages")

    print("=" * 70)
    print(f"SEED MENU – {restaurant.name}")
    print("=" * 70)

    total_new = 0
    total_images = 0
    total_existing = 0

    for cat_name, cat_data in MENU.items():
        category, cat_created = MenuCategory.objects.get_or_create(
            restaurant=restaurant,
            name_en=cat_name,
            defaults={"name_sw": cat_data["sw"], "sort_order": cat_data["sort"]},
        )
        if cat_created:
            print(f"\n[CATEGORY] {cat_name} / {cat_data['sw']} (NEW)")
        else:
            print(f"\n[CATEGORY] {cat_name} / {cat_data['sw']}")

        for item_data in cat_data["items"]:
            station = main_kitchen if cat_data["station"] == "kitchen" else beverages

            item, created = MenuItem.objects.get_or_create(
                restaurant=restaurant,
                name_en=item_data["name_en"],
                defaults={
                    "category": category,
                    "name_sw": item_data["name_sw"],
                    "description_en": item_data["desc_en"],
                    "description_sw": item_data["desc_sw"],
                    "price": Decimal(str(item_data["price"])),
                    "prep_minutes": item_data["prep"],
                    "station": station,
                    "availability": "AVAILABLE",
                    "active": True,
                },
            )

            if created:
                total_new += 1
                print(f"  [NEW]   {item.name_en:30} TZS {item.price:>7}")
            else:
                total_existing += 1
                print(f"  [EXISTS] {item.name_en}")

            # Image
            if not item.image:
                if save_image(item, item_data["keyword"]):
                    total_images += 1

            # Variants
            if item_data.get("variants") and not item.variants.exists():
                for v in item_data["variants"]:
                    MenuItemVariant.objects.create(
                        item=item, name=v["name"],
                        price_delta=Decimal(str(v["delta"])),
                    )
                print(f"     [VAR] {len(item_data['variants'])} variants added")

    print("\n" + "=" * 70)
    print(f"DONE!")
    print(f"  Bidhaa mpya: {total_new}")
    print(f"  Bidhaa zilizokuwepo: {total_existing}")
    print(f"  Picha zilizopakuliwa: {total_images}")
    print(f"  Jumla ya categories: {MenuCategory.objects.filter(restaurant=restaurant).count()}")
    print(f"  Jumla ya menu items: {MenuItem.objects.filter(restaurant=restaurant).count()}")
    print("=" * 70)
    print("\nSasa unaweza ku-scan QR code! Pata link:")
    from core.models import TableQrToken
    for qr in TableQrToken.objects.select_related("table")[:3]:
        print(f"  {qr.table.label}: http://127.0.0.1:8000/order/{qr.token}/")


if __name__ == "__main__":
    main()