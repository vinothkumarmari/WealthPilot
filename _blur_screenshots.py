from PIL import Image, ImageFilter
import os

screenshots_dir = r"D:\vinoth\money_manager\screenshots"
output_dir = r"D:\vinoth\money_manager\screenshots\blurred"
os.makedirs(output_dir, exist_ok=True)

def blur_region(img, box, radius=30):
    """Blur a rectangular region (left, top, right, bottom)."""
    region = img.crop(box)
    blurred = region.filter(ImageFilter.GaussianBlur(radius=radius))
    img.paste(blurred, box)
    return img

# Define blur regions for each screenshot
# Format: (left, top, right, bottom) — coordinates based on viewing the images
blur_map = {
    "1780066990961_temp.jpg": [
        # WealthCard name "Vinoth – Founder & CEO" + "The Explorer"
        (40, 1020, 900, 1210),
        # WealthCard ID "WP-99F365" 
        (750, 970, 1020, 1030),
        # Top-right profile photo
        (870, 80, 1080, 250),
        # Status bar
        (0, 0, 1080, 85),
    ],
    "Screenshot_20260529_202002.jpg": [
        # "Welcome back, Vinoth – Founder & CEO!" subtitle text - full width, generous height
        (0, 350, 900, 470),
        # Top-right profile photo
        (900, 80, 1080, 250),
        # Status bar
        (0, 0, 1080, 85),
    ],
    "Screenshot_20260529_190100.jpg": [
        # Top-right profile name + icon ("Vinoth - Founder & CEO")
        (520, 100, 1080, 230),
        # Status bar (time, carrier, battery)
        (0, 0, 1080, 85),
    ],
    "Screenshot_20260529_202019.jpg": [
        # Sidebar: profile photo + name "Vinoth – Founder & CEO" + "Starter"
        (0, 250, 770, 490),
        # Top-right profile photo (small circular)
        (920, 100, 1080, 250),
        # Status bar
        (0, 0, 1080, 85),
    ],
    "Screenshot_20260529_202030.jpg": [
        # Top-right profile photo
        (930, 100, 1080, 240),
        # Status bar
        (0, 0, 1080, 85),
    ],
    "Screenshot_20260529_202040.jpg": [
        # Top-right profile photo
        (930, 100, 1080, 240),
        # Status bar
        (0, 0, 1080, 85),
    ],
    "Screenshot_20260529_202053.jpg": [
        # Top-right profile photo
        (930, 100, 1080, 240),
        # Status bar
        (0, 0, 1080, 85),
    ],
}

for filename, regions in blur_map.items():
    filepath = os.path.join(screenshots_dir, filename)
    if not os.path.exists(filepath):
        print(f"SKIP: {filename} not found")
        continue
    
    img = Image.open(filepath)
    w, h = img.size
    print(f"\n{filename}: {w}x{h}")
    
    for box in regions:
        # Clamp coordinates to image bounds
        clamped = (
            max(0, box[0]),
            max(0, box[1]),
            min(w, box[2]),
            min(h, box[3]),
        )
        print(f"  Blurring region: {clamped}")
        img = blur_region(img, clamped, radius=40)
    
    out_path = os.path.join(output_dir, filename)
    img.save(out_path, quality=95)
    print(f"  Saved: {out_path}")

print(f"\nDone! Blurred screenshots in: {output_dir}")
