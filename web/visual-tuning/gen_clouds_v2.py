#!/usr/bin/env python3
"""
Generate high-contrast cloud textures using Pillow.
Key insight: screen blend mode needs HIGH contrast (bright white blobs on black)
to create visible cloud/fog effects over a dark hero image.
"""
import base64, io, math, random, re
from pathlib import Path
from PIL import Image, ImageFilter, ImageEnhance

VT = Path(__file__).resolve().parent

def make_cloud(width, height, seed, num_blobs=25, min_r=40, max_r=160):
    """
    Create a cloud texture by layering soft white blobs.
    This mimics real cloud photography better than uniform noise.
    """
    random.seed(seed)
    img = Image.new('L', (width, height), 0)  # start black

    for _ in range(num_blobs):
        # Random blob position and size
        cx = random.randint(-max_r, width + max_r)
        cy = random.randint(-max_r, height + max_r)
        r = random.randint(min_r, max_r)
        brightness = random.randint(120, 255)

        # Draw soft radial gradient blob
        blob = Image.new('L', (r * 2, r * 2), 0)
        blob_px = blob.load()
        for y in range(r * 2):
            for x in range(r * 2):
                dx = (x - r) / r
                dy = (y - r) / r
                dist = math.sqrt(dx * dx + dy * dy)
                if dist < 1.0:
                    # Smooth falloff
                    val = (1.0 - dist * dist) ** 2
                    blob_px[x, y] = int(val * brightness)

        # Paste blob using lighten (max) compositing
        # Place at position
        x1 = cx - r
        y1 = cy - r
        # Crop to fit canvas
        paste_box = (max(0, x1), max(0, y1))
        crop_x1 = max(0, -x1)
        crop_y1 = max(0, -y1)
        crop_x2 = min(r * 2, width - x1)
        crop_y2 = min(r * 2, height - y1)
        if crop_x2 > crop_x1 and crop_y2 > crop_y1:
            region = blob.crop((crop_x1, crop_y1, crop_x2, crop_y2))
            # Use lighten composite
            existing = img.crop((paste_box[0], paste_box[1],
                                 paste_box[0] + region.width,
                                 paste_box[1] + region.height))
            merged = Image.composite(region, existing,
                                     region)  # region as mask, brighter wins
            # Actually just max the two
            merged_px = merged.load()
            existing_px = existing.load()
            region_px = region.load()
            for py in range(region.height):
                for px in range(region.width):
                    merged_px[px, py] = max(existing_px[px, py], region_px[px, py])
            img.paste(merged, paste_box)

    # Heavy blur for softness
    img = img.filter(ImageFilter.GaussianBlur(radius=20))

    # Boost contrast
    enhancer = ImageEnhance.Contrast(img)
    img = enhancer.enhance(1.5)

    # Another blur pass for ultra-smooth edges
    img = img.filter(ImageFilter.GaussianBlur(radius=10))

    return img


def img_to_data_uri(img):
    buf = io.BytesIO()
    img.save(buf, format='PNG', optimize=True)
    b64 = base64.b64encode(buf.getvalue()).decode()
    return f"data:image/png;base64,{b64}"


print("Generating cloud textures v2...")

# Bottom cloud - larger, denser, more blobs
cloud_bottom = make_cloud(1000, 500, seed=42, num_blobs=35, min_r=60, max_r=200)
print(f"  cloud_bottom: {cloud_bottom.size}")

# Top cloud - subtler
cloud_top = make_cloud(800, 400, seed=117, num_blobs=20, min_r=40, max_r=150)
print(f"  cloud_top: {cloud_top.size}")

# Save debug PNGs to check visually
cloud_bottom.save(VT / "_debug_cloud_bottom.png")
cloud_top.save(VT / "_debug_cloud_top.png")
print("  Debug PNGs saved for visual check")

cloud_bottom_uri = img_to_data_uri(cloud_bottom)
cloud_top_uri = img_to_data_uri(cloud_top)
print(f"  cloud_bottom base64: {len(cloud_bottom_uri)//1024}KB")
print(f"  cloud_top base64: {len(cloud_top_uri)//1024}KB")

# ===== Fix both HTML files =====
for fname in ["transit-demo.html", "delay-demo.html"]:
    print(f"\n=== Fixing {fname} ===")
    html = (VT / fname).read_text("utf-8")

    pattern_bottom = re.compile(r'(<img\s+class="hero-cloud-bottom"\s+src=")([^"]+)(")')
    pattern_top = re.compile(r'(<img\s+class="hero-cloud-top"\s+src=")([^"]+)(")')

    m1 = pattern_bottom.search(html)
    if m1:
        html = html[:m1.start(2)] + cloud_bottom_uri + html[m1.end(2):]
        print("  Replaced cloud-bottom")

    m2 = pattern_top.search(html)
    if m2:
        html = html[:m2.start(2)] + cloud_top_uri + html[m2.end(2):]
        print("  Replaced cloud-top")

    (VT / fname).write_text(html, "utf-8")
    print(f"  Saved!")

print("\nDone!")
