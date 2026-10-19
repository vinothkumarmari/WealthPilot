from PIL import Image, ImageDraw, ImageFont
import os

# ===== 1. Feature Graphic (1024x500) =====
width, height = 1024, 500
img = Image.new('RGB', (width, height), '#6C5CE7')
draw = ImageDraw.Draw(img)

# Gradient effect - draw horizontal bands
for y in range(height):
    r = int(108 + (26 - 108) * y / height)  # 6C -> 1A
    g = int(92 + (26 - 92) * y / height)    # 5C -> 1A
    b = int(231 + (46 - 231) * y / height)  # E7 -> 2E
    draw.line([(0, y), (width, y)], fill=(r, g, b))

# Decorative circles
for cx, cy, radius, alpha in [(150, 100, 120, 30), (900, 400, 80, 25), (500, 450, 60, 20), (800, 80, 50, 35)]:
    overlay = Image.new('RGBA', (width, height), (0, 0, 0, 0))
    overlay_draw = ImageDraw.Draw(overlay)
    overlay_draw.ellipse([cx-radius, cy-radius, cx+radius, cy+radius], fill=(255, 255, 255, alpha))
    img = Image.alpha_composite(img.convert('RGBA'), overlay).convert('RGB')
    draw = ImageDraw.Draw(img)

# Load app icon and paste
icon_path = r"D:\vinoth\money_manager\app\static\icons\icon-192x192.png"
if os.path.exists(icon_path):
    icon = Image.open(icon_path).convert('RGBA')
    icon = icon.resize((100, 100), Image.LANCZOS)
    # White circle background for icon
    circle_bg = Image.new('RGBA', (120, 120), (0, 0, 0, 0))
    circle_draw = ImageDraw.Draw(circle_bg)
    circle_draw.ellipse([0, 0, 119, 119], fill=(255, 255, 255, 200))
    img_rgba = img.convert('RGBA')
    img_rgba.paste(circle_bg, (80, 190), circle_bg)
    img_rgba.paste(icon, (90, 200), icon)
    img = img_rgba.convert('RGB')
    draw = ImageDraw.Draw(img)

# Text
try:
    font_title = ImageFont.truetype("C:/Windows/Fonts/segoeui.ttf", 52)
    font_sub = ImageFont.truetype("C:/Windows/Fonts/segoeui.ttf", 22)
    font_tag = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 18)
except:
    font_title = ImageFont.load_default()
    font_sub = ImageFont.load_default()
    font_tag = ImageFont.load_default()

# Title
draw.text((220, 195), "MyWealthPilot", fill='white', font=font_title)

# Subtitle
draw.text((220, 260), "AI-Powered Personal Finance Manager", fill=(200, 200, 255), font=font_sub)

# Feature pills
pills = ["Track", "Plan", "Invest", "Grow"]
x_start = 220
for i, pill in enumerate(pills):
    px = x_start + i * 110
    py = 310
    pw = 90
    draw.rounded_rectangle([px, py, px+pw, py+32], radius=16, fill=(255, 255, 255, 50), outline=(255, 255, 255, 100))
    bbox = draw.textbbox((0, 0), pill, font=font_tag)
    tw = bbox[2] - bbox[0]
    draw.text((px + (pw - tw) // 2, py + 5), pill, fill='white', font=font_tag)

# Bottom tagline
draw.text((220, 370), "For Indian Families  •  4 Languages  •  40+ Features", fill=(180, 180, 230), font=font_sub)

feature_path = r"D:\vinoth\money_manager\android\release\feature_graphic_1024x500.png"
img.save(feature_path, 'PNG')
print(f"Feature graphic saved: {feature_path}")

# ===== 2. Verify icon exists =====
icon_512 = r"D:\vinoth\money_manager\app\static\icons\icon-512x512.png"
if os.path.exists(icon_512):
    i = Image.open(icon_512)
    print(f"App icon ready: {icon_512} ({i.size[0]}x{i.size[1]})")
else:
    print("ERROR: icon-512x512.png not found!")
