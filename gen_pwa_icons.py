from PIL import Image, ImageDraw, ImageFont
import os

BASE = "static/pwa/icons"
os.makedirs(BASE, exist_ok=True)

SIZES = [72, 96, 128, 192, 512]

def make_icon(size, maskable=False):
    img = Image.new("RGB", (size, size), color="#142B45")
    draw = ImageDraw.Draw(img)

    # Gradient-ish (top lighter)
    for y in range(size):
        ratio = y / size
        r = int(20 + (30 - 20) * ratio)
        g = int(43 + (58 - 43) * ratio)
        b = int(69 + (95 - 69) * ratio)
        draw.line([(0, y), (size, y)], fill=(r, g, b))

    # Orange circle behind M
    circle_r = int(size * 0.32) if maskable else int(size * 0.4)
    cx, cy = size // 2, size // 2
    draw.ellipse(
        [cx - circle_r, cy - circle_r, cx + circle_r, cy + circle_r],
        fill="#F47721",
    )

    # M letter
    try:
        font = ImageFont.truetype("arialbd.ttf", int(size * 0.5))
    except:
        try:
            font = ImageFont.truetype("arial.ttf", int(size * 0.5))
        except:
            font = ImageFont.load_default()

    text = "M"
    bbox = draw.textbbox((0, 0), text, font=font)
    w = bbox[2] - bbox[0]
    h = bbox[3] - bbox[1]
    draw.text(
        ((size - w) // 2, (size - h) // 2 - bbox[1]),
        text, fill="white", font=font,
    )

    return img

for size in SIZES:
    img = make_icon(size)
    path = f"{BASE}/icon-{size}.png"
    img.save(path, "PNG")
    print(f"OK {path}")

# Maskable version (with safe area padding)
img = make_icon(512, maskable=True)
img.save(f"{BASE}/icon-maskable-512.png", "PNG")
print(f"OK {BASE}/icon-maskable-512.png")

print("\nDONE: All icons generated")