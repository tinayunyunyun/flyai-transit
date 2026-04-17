#!/usr/bin/env python3
"""
Inject base64 images from transit-demo.html / delay-demo.html into
transit-demoV3.html / delay-demoV3.html by replacing placeholder strings.
"""
import re
import os

DIR = os.path.dirname(os.path.abspath(__file__))


def extract_base64_images(html: str) -> list[str]:
    """Extract all data:image/... base64 strings from HTML."""
    return re.findall(r'data:image/[^"\')\s]+', html)


def read(name: str) -> str:
    with open(os.path.join(DIR, name), "r", encoding="utf-8") as f:
        return f.read()


def write(name: str, content: str):
    with open(os.path.join(DIR, name), "w", encoding="utf-8") as f:
        f.write(content)


def inject_transit():
    """
    transit-demo.html has 21 base64 images in order:
     0: hero background
     1: A350 airplane
     2-5: normal step images (arrivals, security, corridor, gate)
     6-9: rush step images (same 4 images)
    10: immigration background
    11-15: airport entertainment (orchard, lounge, shopping, dining, rest)
    16-19: local attractions (souq, museum, pearl, corniche)
    Plus 1 cloud image = total ~21

    But we need to check. The alt text ordering we found:
     0: 哈马德国际机场 (hero bg)
     1: A350-900 (plane)
     2: 机场到达区实景 (step 1)
     3: 转机安检区域实景 (step 2)
     4: 候机楼通道实景 (step 3)
     5: 登机口候机区实景 (step 4)
     6: 机场到达区实景 (rush step 1)
     7: 转机安检区域实景 (rush step 2)
     8: 候机楼通道实景 (rush step 3)
     9: 登机口候机区实景 (rush step 4)
    10: "" (immigration bg)
    11: 热带花园 (ent 1)
    12: Al Mourjan (ent 2)
    13: 免税购物区 (ent 3)
    14: 餐饮美食 (ent 4)
    15: 休息/睡眠 (ent 5)
    16: 瓦其夫集市 (local 1)
    17: 伊斯兰艺术博物馆 (local 2)
    18: 珍珠岛 (local 3)
    19: 滨海大道 (local 4)

    Some images may also appear in CSS (cloud bg images).
    We'll use alt-text ordering for <img> and style="" for bg images.
    """
    src_html = read("transit-demo.html")
    images = extract_base64_images(src_html)
    print(f"  transit-demo.html: found {len(images)} base64 images")

    v3 = read("transit-demoV3.html")

    # Index 0 is the CSS grain SVG — skip it. Real images start at 1.
    # 1: hero bg, 2: airplane, 3-6: normal steps, 7-10: rush steps,
    # 11: immigration bg, 12-16: airport ent, 17-20: local attractions
    mapping = {
        "IMG_HERO_BG": images[1],
        "IMG_PLANE": images[2],
        "IMG_STEP_1": images[3],   # normal step 1 (reused for rush)
        "IMG_STEP_2": images[4],
        "IMG_STEP_3": images[5],
        "IMG_STEP_4": images[6],
        "IMG_IMM_BG": images[11] if len(images) > 11 else "",
        "IMG_ENT_1": images[12] if len(images) > 12 else "",
        "IMG_ENT_2": images[13] if len(images) > 13 else "",
        "IMG_ENT_3": images[14] if len(images) > 14 else "",
        "IMG_ENT_4": images[15] if len(images) > 15 else "",
        "IMG_ENT_5": images[16] if len(images) > 16 else "",
        "IMG_LOCAL_1": images[17] if len(images) > 17 else "",
        "IMG_LOCAL_2": images[18] if len(images) > 18 else "",
        "IMG_LOCAL_3": images[19] if len(images) > 19 else "",
        "IMG_LOCAL_4": images[20] if len(images) > 20 else "",
    }

    for placeholder, data_uri in mapping.items():
        count = v3.count(placeholder)
        if count == 0:
            print(f"  WARNING: {placeholder} not found in V3")
        v3 = v3.replace(placeholder, data_uri)
        print(f"  {placeholder}: replaced {count} occurrence(s)")

    write("transit-demoV3.html", v3)
    print(f"  -> transit-demoV3.html written ({len(v3):,} bytes)")


def inject_delay():
    """
    delay-demo.html has 7 base64 images:
     0: hero background
     1: A350 airplane
     2: step 1 image
     3: step 2 image
     4: step 3 image
     5: step 4 image
     (6 might be cloud, or there might be only 6 total)
    """
    src_html = read("delay-demo.html")
    images = extract_base64_images(src_html)
    print(f"  delay-demo.html: found {len(images)} base64 images")

    v3 = read("delay-demoV3.html")

    # Index 0 is the CSS grain SVG — skip it. Real images start at 1.
    # 1: hero bg, 2: airplane, 3-6: step images
    mapping = {
        "IMG_HERO_BG": images[1],
        "IMG_PLANE": images[2],
        "IMG_STEP_1": images[3],
        "IMG_STEP_2": images[4],
        "IMG_STEP_3": images[5],
        "IMG_STEP_4": images[6],
    }

    for placeholder, data_uri in mapping.items():
        count = v3.count(placeholder)
        if count == 0:
            print(f"  WARNING: {placeholder} not found in V3")
        v3 = v3.replace(placeholder, data_uri)
        print(f"  {placeholder}: replaced {count} occurrence(s)")

    write("delay-demoV3.html", v3)
    print(f"  -> delay-demoV3.html written ({len(v3):,} bytes)")


if __name__ == "__main__":
    print("=== Injecting images into transit-demoV3 ===")
    inject_transit()
    print()
    print("=== Injecting images into delay-demoV3 ===")
    inject_delay()
    print()
    print("Done!")
