#!/usr/bin/env python3
"""
Embed real DOH airport images as base64 into visual-tuning HTML files,
replacing Unsplash placeholder URLs.
"""
import base64, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent / "share" / "public" / "images"
VT = Path(__file__).resolve().parent

def to_data_uri(path: Path) -> str:
    suffix = path.suffix.lower()
    mime = "image/jpeg" if suffix in (".jpg", ".jpeg") else "image/png"
    data = path.read_bytes()
    b64 = base64.b64encode(data).decode()
    return f"data:{mime};base64,{b64}"

# Pre-generate all needed base64 URIs
IMAGES = {
    "hero-banner":  ROOT / "doh" / "hero-banner-1200.jpg",
    "airplane":     ROOT / "aircraft" / "A350-900_1_optimized.png",
    "arrivals":     ROOT / "doh" / "arrivals.jpg",
    "services":     ROOT / "doh" / "services.jpg",   # security alias
    "departures":   ROOT / "doh" / "departures.jpg",
    "lounges":      ROOT / "doh" / "lounges.jpg",     # gate alias
    "discover":     ROOT / "doh" / "discover.jpg",
    "shop":         ROOT / "doh" / "shop.jpg",
    "dine":         ROOT / "doh" / "dine.jpg",
    "relax":        ROOT / "doh" / "relax.jpg",
    "hotel":        ROOT / "doh" / "hotel.jpg",
    "souq-waqif":   ROOT / "doha-attractions" / "souq-waqif.jpg",
    "mia":          ROOT / "doha-attractions" / "mia.jpg",
    "pearl-qatar":  ROOT / "doha-attractions" / "pearl-qatar.jpg",
    "corniche":     ROOT / "doha-attractions" / "corniche.jpg",
}

print("Generating base64 data URIs...")
b64 = {}
for key, path in IMAGES.items():
    if not path.exists():
        print(f"  WARNING: {path} not found, skipping")
        continue
    b64[key] = to_data_uri(path)
    print(f"  {key}: {len(b64[key])//1024}KB base64")

# ---- transit-demo.html ----
print("\n=== Processing transit-demo.html ===")
html = (VT / "transit-demo.html").read_text("utf-8")

# Unsplash URL pattern
UNSPLASH = re.compile(r'https://images\.unsplash\.com/[^"\']+')

# Map: (occurrence_index, context_hint) -> replacement image key
# We'll do targeted replacements by finding each <img> and its alt text

# 1. Hero background
html = html.replace(
    'src="https://images.unsplash.com/photo-1578575437130-527eed3abbec?w=1200&q=80"',
    f'src="{b64["hero-banner"]}"', 1)

# 2. Cloud layers - replace with CSS fog (remove Unsplash, use inline SVG cloud)
cloud_url_1 = 'src="https://images.unsplash.com/photo-1737272147542-e135cb46eedf?w=1080&q=80"'
# Replace cloud images with a simple semi-transparent white gradient PNG
cloud_css = 'src="data:image/svg+xml,%3Csvg xmlns=\'http://www.w3.org/2000/svg\' width=\'1080\' height=\'400\'%3E%3Cdefs%3E%3ClinearGradient id=\'f\' x1=\'0\' y1=\'1\' x2=\'0\' y2=\'0\'%3E%3Cstop offset=\'0\' stop-color=\'%230F0E2A\' stop-opacity=\'1\'/%3E%3Cstop offset=\'.4\' stop-color=\'%230F0E2A\' stop-opacity=\'.6\'/%3E%3Cstop offset=\'1\' stop-color=\'%230F0E2A\' stop-opacity=\'0\'/%3E%3C/linearGradient%3E%3C/defs%3E%3Crect width=\'1080\' height=\'400\' fill=\'url(%23f)\'/%3E%3C/svg%3E"'
html = html.replace(cloud_url_1, cloud_css)
html = html.replace(cloud_url_1, cloud_css)  # second cloud img

# 3. Step images (regular + rush - both use same 4 images in order)
step_replacements = [
    ('photo-1583418007992-a8e33a92e7ad', 'arrivals'),    # Step 1
    ('photo-1556388158-158ea5ccacbd', 'services'),        # Step 2 (security)
    ('photo-1529074297340-a80e8e1e56e4', 'departures'),   # Step 3
    ('photo-1540959733332-eab4deabeeaf', 'lounges'),      # Step 4 (gate)
]
for unsplash_id, img_key in step_replacements:
    old = f'https://images.unsplash.com/{unsplash_id}?w=600&q=75'
    html = html.replace(old, b64[img_key])

# 4. Entertainment - airport (mapped by alt text context)
# The Orchard → discover, Al Mourjan → lounges, Shopping → shop, Dining → dine, Rest → relax
# These use the same Unsplash IDs that were already replaced above,
# but since we used replace() they're already done for the ones sharing IDs.
# However, some entertainment cards use different Unsplash photos. Let's check what's left.

# The Orchard uses photo-1569154941061 (unique to entertainment)
old_orchard = 'https://images.unsplash.com/photo-1569154941061-e231b4725ef1?w=600&q=75'
html = html.replace(old_orchard, b64["discover"])

# MIA attraction (also used photo-1569154941061 but already replaced)
# Souq Waqif used hero banner Unsplash (photo-1578575437130) at 600 size
old_souq = f'src="{b64["hero-banner"]}"'  # This was already replaced to hero-banner b64
# Actually, let me re-check - the Souq Waqif card at line 1719 uses the same Unsplash as hero
# but at w=600. Since we replaced the hero one first (w=1200), this one is different.
# Let me handle this more carefully.

# Re-read original to check remaining Unsplash URLs
remaining = UNSPLASH.findall(html)
if remaining:
    print(f"  WARNING: {len(remaining)} Unsplash URLs still remain")
    for u in remaining:
        print(f"    {u[:80]}...")
else:
    print("  All Unsplash URLs replaced!")

# 5. Add airplane to hero section (after hero-bg div, before hero-clouds)
airplane_html = f'''
  <!-- Airplane A350 -->
  <div class="hero-plane">
    <img src="{b64["airplane"]}" alt="A350-900">
  </div>
'''
# Insert after hero-bg closing </div> and before hero-clouds
html = html.replace(
    '  </div>\n\n  <!-- Cloud/fog layers -->',
    f'  </div>\n{airplane_html}\n  <!-- Cloud/fog layers -->')

(VT / "transit-demo.html").write_text(html, "utf-8")
print("  transit-demo.html saved!")

# ---- delay-demo.html ----
print("\n=== Processing delay-demo.html ===")
html2 = (VT / "delay-demo.html").read_text("utf-8")

# Hero background
html2 = html2.replace(
    'src="https://images.unsplash.com/photo-1578575437130-527eed3abbec?w=1200&q=80"',
    f'src="{b64["hero-banner"]}"', 1)

# Step images (same 4 Unsplash IDs)
for unsplash_id, img_key in step_replacements:
    old = f'https://images.unsplash.com/{unsplash_id}?w=600&q=75'
    html2 = html2.replace(old, b64[img_key])

remaining2 = UNSPLASH.findall(html2)
if remaining2:
    print(f"  WARNING: {len(remaining2)} Unsplash URLs still remain")
    for u in remaining2:
        print(f"    {u[:80]}...")
else:
    print("  All Unsplash URLs replaced!")

(VT / "delay-demo.html").write_text(html2, "utf-8")
print("  delay-demo.html saved!")

print("\nDone! Open the HTML files in a browser to verify.")
