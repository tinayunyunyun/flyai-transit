#!/usr/bin/env python3
"""
Patch V4 files with 4 refinements:
1. Info cards: pull up + remove side clipping
2. Airplane: slightly larger
3. Delay: stronger urgency atmosphere
4. Background: shift from blue-gray toward dark purple
"""
import os

DIR = os.path.dirname(os.path.abspath(__file__))


def read(name):
    with open(os.path.join(DIR, name), "r", encoding="utf-8") as f:
        return f.read()


def write(name, content):
    with open(os.path.join(DIR, name), "w", encoding="utf-8") as f:
        f.write(content)


# ── Extra CSS for delay urgency ──
DELAY_URGENCY_CSS = """
/* ============================================
   V4.1 — DELAY URGENCY ENHANCEMENT
   ============================================ */

/* Warning card pulsing glow */
.info-card--warning {
  border-top-width: 3px;
  animation: warningPulse 3s ease-in-out infinite;
}
@keyframes warningPulse {
  0%, 100% { box-shadow: 0 0 0 0 rgba(232,184,74,0); }
  50% { box-shadow: 0 0 20px 2px rgba(232,184,74,0.08); }
}

/* Stronger bottom bar urgency */
.bottom-bar {
  border-top: 2px solid var(--danger);
  background: rgba(12,11,21,0.95);
}
.bottom-bar__cta {
  padding: 12px 28px;
  font-size: 15px;
  border-radius: 8px;
  background: linear-gradient(135deg, var(--danger), #ff6644);
  box-shadow: 0 4px 20px rgba(255,85,51,0.3);
  animation: ctaPulse 2.5s ease-in-out infinite;
}
@keyframes ctaPulse {
  0%, 100% { box-shadow: 0 4px 20px rgba(255,85,51,0.3); }
  50% { box-shadow: 0 6px 28px rgba(255,85,51,0.5); }
}

/* Delay hero: stronger warm tint */
.hero--delay .hero__bg {
  animation: slowZoom 20s ease-in-out infinite alternate;
}

/* Danger text emphasis */
.hero--delay .hero__subtitle {
  color: rgba(255,85,51,0.6);
  font-weight: 500;
}
"""


def apply_common_patches(html):
    """Patches shared between transit and delay."""

    # ═══════════════════════════════════════════
    # 4. BACKGROUND: blue-gray → dark purple
    # ═══════════════════════════════════════════
    html = html.replace("--bg: #0d1117;", "--bg: #0c0b15;")
    html = html.replace("--bg-scene: #111821;", "--bg-scene: #12101d;")
    html = html.replace("--bg-scene-alt: #0a0f16;", "--bg-scene-alt: #0b0913;")
    # Surface: add slight purple tint
    html = html.replace(
        "--surface: rgba(255,255,255,0.05);",
        "--surface: rgba(140,130,255,0.04);",
    )
    html = html.replace(
        "--surface-hover: rgba(255,255,255,0.08);",
        "--surface-hover: rgba(140,130,255,0.06);",
    )
    # Hero background
    html = html.replace("background: #050709;", "background: #06050b;")
    # Hero overlay gradient: purple tint
    html = html.replace(
        "rgba(5,7,9,0.7) 0%,\n    rgba(5,7,9,0.3) 30%,\n    rgba(5,7,9,0.25) 50%,\n    rgba(5,7,9,0.6) 75%,",
        "rgba(8,5,14,0.7) 0%,\n    rgba(8,5,14,0.3) 30%,\n    rgba(8,5,14,0.25) 50%,\n    rgba(8,5,14,0.6) 75%,",
    )
    # Sticky nav background
    html = html.replace(
        "background: rgba(13,17,23,0.85);",
        "background: rgba(12,11,21,0.88);",
    )
    # Anchor nav background
    html = html.replace(
        "background: rgba(13,17,23,0.88);",
        "background: rgba(12,11,21,0.90);",
    )
    # Border: subtle purple tint
    html = html.replace(
        "--border: rgba(255,255,255,0.06);",
        "--border: rgba(160,150,255,0.06);",
    )

    # ═══════════════════════════════════════════
    # 1. INFO CARDS: pull up + no side clipping
    # ═══════════════════════════════════════════
    html = html.replace("margin-top: -48px;", "margin-top: -80px;")
    # Remove the fade mask that clips card edges
    html = html.replace(
        "/* Info strip: fade edges on scroll */\n.info-strip__track {\n  -webkit-mask-image: linear-gradient(90deg, transparent 0%, black 2%, black 98%, transparent 100%);\n  mask-image: linear-gradient(90deg, transparent 0%, black 2%, black 98%, transparent 100%);\n}",
        "/* Info strip: edge clipping removed for full visibility */",
    )

    # ═══════════════════════════════════════════
    # 2. AIRPLANE: slightly larger
    # ═══════════════════════════════════════════
    html = html.replace("max-width: 520px;", "max-width: 600px;")
    # Mobile responsive
    html = html.replace("max-width: 380px;", "max-width: 440px;")

    return html


def apply_delay_patches(html):
    """Delay-specific urgency enhancement."""

    # Stronger warm overlay gradient
    html = html.replace(
        "rgba(30,10,5,0.35) 30%,\n    rgba(30,10,5,0.3) 50%,",
        "rgba(45,12,5,0.45) 30%,\n    rgba(45,12,5,0.35) 50%,",
    )

    # Inject urgency CSS before </style>
    html = html.replace("</style>", DELAY_URGENCY_CSS + "\n</style>", 1)

    return html


if __name__ == "__main__":
    # ── Transit V4 patch ──
    print("Patching transit-demoV4.html...")
    t = read("transit-demoV4.html")
    t = apply_common_patches(t)
    write("transit-demoV4.html", t)
    print(f"  -> {len(t):,} bytes")

    # ── Delay V4 patch ──
    print("Patching delay-demoV4.html...")
    d = read("delay-demoV4.html")
    d = apply_common_patches(d)
    d = apply_delay_patches(d)
    write("delay-demoV4.html", d)
    print(f"  -> {len(d):,} bytes")

    print("Done!")
