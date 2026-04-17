#!/usr/bin/env python3
"""
1. Generate procedural cloud SVG using feTurbulence (replaces Unsplash cloud images)
2. Replace the simple gradient SVG clouds in transit-demo.html
3. Add airplane + clouds to delay-demo.html (missing both)
4. Add missing plane/cloud CSS to delay-demo.html
"""
import base64, re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent / "share" / "public" / "images"
VT = Path(__file__).resolve().parent

# --- Generate procedural cloud SVGs ---
# Bottom cloud: wider, more opaque, denser noise
CLOUD_BOTTOM_SVG = '''<svg xmlns='http://www.w3.org/2000/svg' width='1200' height='600' viewBox='0 0 1200 600'>
  <defs>
    <filter id='cloud' x='-50%' y='-50%' width='200%' height='200%'>
      <feTurbulence type='fractalNoise' baseFrequency='0.012 0.008' numOctaves='5' seed='42' stitchTiles='stitch' result='noise'/>
      <feColorMatrix type='saturate' values='0' in='noise' result='gray'/>
      <feComponentTransfer in='gray' result='bright'>
        <feFuncR type='linear' slope='1.8' intercept='0.1'/>
        <feFuncG type='linear' slope='1.8' intercept='0.1'/>
        <feFuncB type='linear' slope='1.8' intercept='0.1'/>
        <feFuncA type='linear' slope='2.5' intercept='-0.6'/>
      </feComponentTransfer>
      <feGaussianBlur in='bright' stdDeviation='8'/>
    </filter>
  </defs>
  <rect width='1200' height='600' fill='white' filter='url(#cloud)'/>
</svg>'''

# Top cloud: slightly different seed and frequency for variety
CLOUD_TOP_SVG = '''<svg xmlns='http://www.w3.org/2000/svg' width='1000' height='500' viewBox='0 0 1000 500'>
  <defs>
    <filter id='cloud2' x='-50%' y='-50%' width='200%' height='200%'>
      <feTurbulence type='fractalNoise' baseFrequency='0.015 0.01' numOctaves='4' seed='117' stitchTiles='stitch' result='noise'/>
      <feColorMatrix type='saturate' values='0' in='noise' result='gray'/>
      <feComponentTransfer in='gray' result='bright'>
        <feFuncR type='linear' slope='1.6' intercept='0.15'/>
        <feFuncG type='linear' slope='1.6' intercept='0.15'/>
        <feFuncB type='linear' slope='1.6' intercept='0.15'/>
        <feFuncA type='linear' slope='2.0' intercept='-0.5'/>
      </feComponentTransfer>
      <feGaussianBlur in='bright' stdDeviation='6'/>
    </filter>
  </defs>
  <rect width='1000' height='500' fill='white' filter='url(#cloud2)'/>
</svg>'''

import urllib.parse
cloud_bottom_uri = "data:image/svg+xml," + urllib.parse.quote(CLOUD_BOTTOM_SVG.strip(), safe="=/:;,!@#$%^*(){}[]|\\<>?`~+")
cloud_top_uri = "data:image/svg+xml," + urllib.parse.quote(CLOUD_TOP_SVG.strip(), safe="=/:;,!@#$%^*(){}[]|\\<>?`~+")

# Airplane base64
airplane_path = ROOT / "aircraft" / "A350-900_1_optimized.png"
airplane_b64 = f"data:image/png;base64,{base64.b64encode(airplane_path.read_bytes()).decode()}"

# ===== TRANSIT-DEMO.HTML =====
print("=== Fixing transit-demo.html ===")
html = (VT / "transit-demo.html").read_text("utf-8")

# Find and replace the two cloud img src attributes
# Current: data:image/svg+xml,%3Csvg xmlns=... (the simple gradient)
old_cloud_pattern = re.compile(
    r'(<img\s+class="hero-cloud-bottom"\s+src=")([^"]+)(")'
)
match = old_cloud_pattern.search(html)
if match:
    html = html[:match.start(2)] + cloud_bottom_uri + html[match.end(2):]
    print("  Replaced cloud-bottom SVG")
else:
    print("  WARNING: cloud-bottom not found")

old_cloud_top_pattern = re.compile(
    r'(<img\s+class="hero-cloud-top"\s+src=")([^"]+)(")'
)
match2 = old_cloud_top_pattern.search(html)
if match2:
    html = html[:match2.start(2)] + cloud_top_uri + html[match2.end(2):]
    print("  Replaced cloud-top SVG")
else:
    print("  WARNING: cloud-top not found")

(VT / "transit-demo.html").write_text(html, "utf-8")
print("  transit-demo.html saved!")

# ===== DELAY-DEMO.HTML =====
print("\n=== Fixing delay-demo.html ===")
html2 = (VT / "delay-demo.html").read_text("utf-8")

# 1. Add plane + cloud CSS (before .hero-content)
plane_cloud_css = """
/* A350 plane */
.hero-plane {
  position: absolute; top: 160px; right: 8%; z-index: 2; pointer-events: none;
  width: 100%; max-width: 520px;
  animation: planeLand 3.2s cubic-bezier(.22,.68,.36,1) forwards, planeFloat 6s ease-in-out 3.2s infinite;
  opacity: 0;
}
@keyframes planeLand {
  0% { transform: translateX(100vw) translateY(-250px) scale(.4) rotate(-10deg); opacity: 0; filter: blur(3px); }
  60% { filter: blur(0); }
  100% { transform: translateX(0%) translateY(0px) scale(1) rotate(-2deg); opacity: 1; filter: blur(0); }
}
@keyframes planeFloat {
  0%, 100% { transform: translateX(0%) translateY(0px) scale(1) rotate(-2deg); }
  50% { transform: translateX(0%) translateY(-18px) scale(1) rotate(-1.5deg); }
}
.hero-plane img {
  width: 100%; height: auto;
  filter: drop-shadow(0 40px 80px rgba(0,0,0,.7)) drop-shadow(0 10px 20px rgba(79,70,229,.2));
  transform: scaleX(-1);
}

/* Cloud layers */
.hero-clouds {
  position: absolute; inset: 0; z-index: 4; pointer-events: none; overflow: hidden;
  mix-blend-mode: screen;
}
.hero-cloud-bottom {
  position: absolute; bottom: 10px; z-index: 4;
  width: 90vw; height: 55vh; object-fit: cover;
  filter: blur(4px) grayscale(1) brightness(1.2);
  mix-blend-mode: screen;
  -webkit-mask-image: radial-gradient(ellipse at center, black 20%, transparent 60%);
  mask-image: radial-gradient(ellipse at center, black 20%, transparent 60%);
  animation: cloudDriftBottom 32s linear infinite 0.5s;
  transform: scale(1.3); opacity: 0;
}
@keyframes cloudDriftBottom {
  0% { transform: translateX(-90vw) scale(1.3); opacity: 0; }
  8% { opacity: 0.45; }
  92% { opacity: 0.45; }
  100% { transform: translateX(100vw) scale(1.3); opacity: 0; }
}
.hero-cloud-top {
  position: absolute; top: 10px; z-index: 4;
  width: 70vw; height: 40vh; object-fit: cover;
  filter: blur(4px) grayscale(1) brightness(1.2);
  mix-blend-mode: screen;
  -webkit-mask-image: radial-gradient(ellipse at center, black 15%, transparent 55%);
  mask-image: radial-gradient(ellipse at center, black 15%, transparent 55%);
  transform: rotate(180deg) scale(0.85);
  animation: cloudDriftTop 32s linear infinite 4s; opacity: 0;
}
@keyframes cloudDriftTop {
  0% { transform: translateX(-80vw) rotate(180deg) scale(0.85); opacity: 0; }
  8% { opacity: 0.22; }
  92% { opacity: 0.22; }
  100% { transform: translateX(100vw) rotate(180deg) scale(0.85); opacity: 0; }
}
"""

# Insert CSS before .hero-content rule
html2 = html2.replace(
    ".hero-content {",
    plane_cloud_css + "\n.hero-content {",
    1
)
print("  Added plane + cloud CSS")

# 2. Add responsive rule for plane
responsive_marker = ".hero-bg img { animation: none !important; }"
if responsive_marker in html2:
    html2 = html2.replace(
        responsive_marker,
        responsive_marker + "\n  .hero-plane { max-width: 400px; top: 30px; animation: none !important; opacity: 1; transform: translateX(0) translateY(0) scale(1) rotate(-2deg); }\n  .hero-cloud-bottom, .hero-cloud-top { animation: none !important; opacity: 0 !important; }"
    )
    print("  Added responsive rules for plane + clouds")

# 3. Add plane + clouds HTML after hero-bg, before hero-content
plane_clouds_html = f'''
  <!-- Airplane A350 -->
  <div class="hero-plane">
    <img src="{airplane_b64}" alt="A350-900">
  </div>

  <!-- Cloud/fog layers -->
  <div class="hero-clouds">
    <img class="hero-cloud-bottom" src="{cloud_bottom_uri}" alt="">
    <img class="hero-cloud-top" src="{cloud_top_uri}" alt="">
  </div>
'''

# Insert after </div> (hero-bg closing) and before <div class="hero-content">
html2 = html2.replace(
    '  </div>\n\n  <div class="hero-content">',
    f'  </div>\n{plane_clouds_html}\n  <div class="hero-content">',
    1
)
print("  Added plane + clouds HTML elements")

(VT / "delay-demo.html").write_text(html2, "utf-8")
print("  delay-demo.html saved!")

print("\nDone!")
