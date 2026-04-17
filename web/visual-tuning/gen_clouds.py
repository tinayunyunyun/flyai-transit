#!/usr/bin/env python3
"""
Generate procedural cloud textures as PNG using Perlin-like noise,
then embed them as base64 into both transit-demo.html and delay-demo.html.
"""
import base64, io, math, random, re
from pathlib import Path
from PIL import Image, ImageFilter

VT = Path(__file__).resolve().parent

def generate_cloud_texture(width, height, seed, scale=0.008, octaves=5, brightness=1.3):
    """Generate a cloud-like texture using value noise with multiple octaves."""
    random.seed(seed)

    # Generate grid of random values for interpolation
    grid_size = 64
    grid = [[random.random() for _ in range(grid_size + 1)] for _ in range(grid_size + 1)]

    def lerp(a, b, t):
        t = t * t * (3 - 2 * t)  # smoothstep
        return a + (b - a) * t

    def noise2d(x, y):
        ix = int(x) % grid_size
        iy = int(y) % grid_size
        fx = x - int(x)
        fy = y - int(y)
        v00 = grid[iy][ix]
        v10 = grid[iy][(ix + 1) % grid_size]
        v01 = grid[(iy + 1) % grid_size][ix]
        v11 = grid[(iy + 1) % grid_size][(ix + 1) % grid_size]
        vx0 = lerp(v00, v10, fx)
        vx1 = lerp(v01, v11, fx)
        return lerp(vx0, vx1, fy)

    img = Image.new('L', (width, height))
    pixels = img.load()

    for y in range(height):
        for x in range(width):
            val = 0
            amp = 1.0
            freq = scale
            total_amp = 0
            for _ in range(octaves):
                # Regenerate grid for each octave with different seed offset
                val += noise2d(x * freq, y * freq) * amp
                total_amp += amp
                amp *= 0.5
                freq *= 2.0
            val /= total_amp
            val = min(1.0, val * brightness)

            # Apply radial fade (elliptical mask to simulate cloud shape)
            cx = (x / width - 0.5) * 2
            cy = (y / height - 0.5) * 2
            dist = math.sqrt(cx * cx * 0.7 + cy * cy * 1.3)
            fade = max(0, 1.0 - dist * 0.8)
            fade = fade * fade  # quadratic falloff

            pixels[x, y] = int(val * fade * 255)

    # Apply gaussian blur for softness
    img = img.filter(ImageFilter.GaussianBlur(radius=8))
    return img

print("Generating cloud textures...")

# Bottom cloud - larger, denser
cloud_bottom = generate_cloud_texture(800, 400, seed=42, scale=0.012, octaves=5, brightness=1.5)
print(f"  cloud_bottom: {cloud_bottom.size}")

# Top cloud - smaller, subtler, different pattern
cloud_top = generate_cloud_texture(600, 300, seed=117, scale=0.015, octaves=4, brightness=1.2)
print(f"  cloud_top: {cloud_top.size}")

# Convert to base64 PNG data URIs
def img_to_data_uri(img):
    buf = io.BytesIO()
    img.save(buf, format='PNG', optimize=True)
    b64 = base64.b64encode(buf.getvalue()).decode()
    return f"data:image/png;base64,{b64}"

cloud_bottom_uri = img_to_data_uri(cloud_bottom)
cloud_top_uri = img_to_data_uri(cloud_top)
print(f"  cloud_bottom base64: {len(cloud_bottom_uri)//1024}KB")
print(f"  cloud_top base64: {len(cloud_top_uri)//1024}KB")

# ===== Fix transit-demo.html =====
print("\n=== Fixing transit-demo.html ===")
html = (VT / "transit-demo.html").read_text("utf-8")

pattern_bottom = re.compile(r'(<img\s+class="hero-cloud-bottom"\s+src=")([^"]+)(")')
match = pattern_bottom.search(html)
if match:
    html = html[:match.start(2)] + cloud_bottom_uri + html[match.end(2):]
    print("  Replaced cloud-bottom")

pattern_top = re.compile(r'(<img\s+class="hero-cloud-top"\s+src=")([^"]+)(")')
match = pattern_top.search(html)
if match:
    html = html[:match.start(2)] + cloud_top_uri + html[match.end(2):]
    print("  Replaced cloud-top")

(VT / "transit-demo.html").write_text(html, "utf-8")
print("  Saved!")

# ===== Fix delay-demo.html =====
print("\n=== Fixing delay-demo.html ===")
html2 = (VT / "delay-demo.html").read_text("utf-8")

match2 = pattern_bottom.search(html2)
if match2:
    html2 = html2[:match2.start(2)] + cloud_bottom_uri + html2[match2.end(2):]
    print("  Replaced cloud-bottom")

match3 = pattern_top.search(html2)
if match3:
    html2 = html2[:match3.start(2)] + cloud_top_uri + html2[match3.end(2):]
    print("  Replaced cloud-top")

(VT / "delay-demo.html").write_text(html2, "utf-8")
print("  Saved!")

print("\nDone!")
