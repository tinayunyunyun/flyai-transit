#!/usr/bin/env python3
"""
Fix entertainment section images that were incorrectly mapped during global replace.
The same Unsplash IDs were used for both steps and entertainment, so global replace
gave entertainment cards the wrong images. This fixes them by targeting specific
alt text contexts.
"""
import base64, re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent / "share" / "public" / "images"
VT = Path(__file__).resolve().parent

def to_data_uri(path: Path) -> str:
    suffix = path.suffix.lower()
    mime = "image/jpeg" if suffix in (".jpg", ".jpeg") else "image/png"
    return f"data:{mime};base64,{base64.b64encode(path.read_bytes()).decode()}"

# Correct mappings for entertainment cards
ENT_AIRPORT = {
    # alt text -> correct image file
    "免税购物区": ROOT / "doh" / "shop.jpg",
    "餐饮美食": ROOT / "doh" / "dine.jpg",
    "休息/睡眠": ROOT / "doh" / "relax.jpg",
    # The Orchard → discover.jpg (already correct from unique Unsplash ID)
    # Al Mourjan → lounges.jpg (coincidentally correct)
}

ENT_ATTRACTIONS = {
    "伊斯兰艺术博物馆": ROOT / "doha-attractions" / "mia.jpg",
    "珍珠岛 The Pearl": ROOT / "doha-attractions" / "pearl-qatar.jpg",
    "滨海大道 Corniche": ROOT / "doha-attractions" / "corniche.jpg",
    # 瓦其夫集市 → souq-waqif.jpg (already correct, fixed separately)
}

ALL_FIXES = {**ENT_AIRPORT, **ENT_ATTRACTIONS}

print("Generating correct base64 URIs...")
b64_fixes = {}
for alt_text, path in ALL_FIXES.items():
    b64_fixes[alt_text] = to_data_uri(path)
    print(f"  {alt_text}: {path.name} ({len(b64_fixes[alt_text])//1024}KB)")

print("\n=== Fixing transit-demo.html ===")
html = (VT / "transit-demo.html").read_text("utf-8")

# Pattern: find <img class="ent-bg" src="..." alt="ALT_TEXT">
# and replace the src with the correct base64
for alt_text, correct_b64 in b64_fixes.items():
    # Match the img tag with this specific alt text
    pattern = re.compile(
        r'(<img\s+class="ent-bg"\s+src=")([^"]+)("\s+alt="' + re.escape(alt_text) + r'")'
    )
    match = pattern.search(html)
    if match:
        old = match.group(0)
        new = match.group(1) + correct_b64 + match.group(3)
        html = html.replace(old, new, 1)
        print(f"  Fixed: {alt_text}")
    else:
        print(f"  WARNING: Could not find card with alt='{alt_text}'")

(VT / "transit-demo.html").write_text(html, "utf-8")
print("  Saved!")

# Verify no Unsplash remains
remaining = re.findall(r'unsplash', html, re.IGNORECASE)
print(f"\n  Remaining unsplash refs: {len(remaining)}")
