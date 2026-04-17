#!/usr/bin/env python3
"""
Generate transit-demoV4.html and delay-demoV4.html from V3 files.

Changes:
1. Hero layout: raise title to airplane height, full-width info cards, smaller title font
2. Fliggy color alignment: danger #FF5533, success #207C65, radius 6/12px
3. Frontend-design polish: enhanced cards, hover effects, refined typography
"""
import os
import re

DIR = os.path.dirname(os.path.abspath(__file__))


def read(name):
    with open(os.path.join(DIR, name), "r", encoding="utf-8") as f:
        return f.read()


def write(name, content):
    with open(os.path.join(DIR, name), "w", encoding="utf-8") as f:
        f.write(content)


# ── Additional CSS to inject for frontend-design polish ──
FD_POLISH_CSS = """
/* ============================================
   V4 — FRONTEND-DESIGN POLISH
   ============================================ */

/* Info card hover glow */
.info-card {
  background: linear-gradient(135deg, rgba(255,255,255,0.06) 0%, rgba(255,255,255,0.02) 100%);
  border: 1px solid rgba(255,255,255,0.08);
  transition: transform 0.4s cubic-bezier(0.16, 1, 0.3, 1),
              border-color 0.3s,
              box-shadow 0.4s;
}
.info-card:hover {
  transform: translateY(-3px);
  border-color: var(--border-accent);
  box-shadow: 0 8px 28px rgba(102,102,255,0.10);
}

/* Step card enhanced hover */
.step {
  transition: border-color 0.3s, box-shadow 0.4s cubic-bezier(0.16, 1, 0.3, 1);
}
.step:hover {
  box-shadow: 0 6px 24px rgba(0,0,0,0.18);
}

/* Entertainment card lift */
.ent-card {
  transition: transform 0.4s cubic-bezier(0.16, 1, 0.3, 1),
              border-color 0.3s,
              box-shadow 0.4s;
}
.ent-card:hover {
  transform: translateY(-4px);
  box-shadow: 0 12px 32px rgba(0,0,0,0.2);
}

/* Phrase copy button micro-interaction */
.phr-copy:hover, .step-phrases__copy:hover {
  transform: translateY(-1px);
  box-shadow: 0 4px 14px rgba(102,102,255,0.25);
}

/* Scene save button polish */
.scene__save {
  border-radius: 8px;
  transition: all 0.3s cubic-bezier(0.16, 1, 0.3, 1);
}
.scene__save:hover {
  transform: translateY(-1px);
  box-shadow: 0 4px 16px rgba(102,102,255,0.3);
}

/* Hero subtitle refined spacing */
.hero__subtitle {
  margin-top: 4px;
}

/* Info strip: fade edges on scroll */
.info-strip__track {
  -webkit-mask-image: linear-gradient(90deg, transparent 0%, black 2%, black 98%, transparent 100%);
  mask-image: linear-gradient(90deg, transparent 0%, black 2%, black 98%, transparent 100%);
}

/* Scene label refined */
.scene__label::before {
  width: 28px;
  height: 2px;
  background: linear-gradient(90deg, var(--accent), transparent);
}

/* Sticky nav button refined radius */
.sticky-nav {
  box-shadow: 0 8px 40px rgba(0,0,0,0.35), 0 0 0 1px rgba(102,102,255,0.14) inset;
}

/* Transport card hover */
.transport-card {
  transition: border-color 0.3s, box-shadow 0.3s, transform 0.3s cubic-bezier(0.16, 1, 0.3, 1);
}
.transport-card:hover {
  transform: translateY(-2px);
  box-shadow: 0 6px 20px rgba(0,0,0,0.15);
}

/* Phrase card refined */
.phr-card {
  transition: border-color 0.3s, box-shadow 0.3s;
}
.phr-card:hover {
  box-shadow: 0 4px 20px rgba(0,0,0,0.12);
}
"""


def apply_changes(html, is_delay=False):
    """Apply all V4 changes to a V3 HTML string."""

    # ═══════════════════════════════════════════
    # 1. FLIGGY COLOR ALIGNMENT
    # ═══════════════════════════════════════════
    html = html.replace("--danger: #e06356;", "--danger: #FF5533;")
    html = html.replace(
        "--danger-dim: rgba(224,99,86,0.08);",
        "--danger-dim: rgba(255,85,51,0.10);",
    )
    html = html.replace("--success: #34d399;", "--success: #207C65;")
    html = html.replace(
        "--success-dim: rgba(52,211,153,0.08);",
        "--success-dim: rgba(32,124,101,0.12);",
    )

    # Update hardcoded success-green references
    html = html.replace("rgba(52,211,153,0.15)", "rgba(32,124,101,0.20)")
    html = html.replace("rgba(79,193,166,0.15)", "rgba(32,124,101,0.18)")

    # Radius: align with Fliggy design system (sm=6, md=12)
    html = html.replace("--radius: 3px;", "--radius: 6px;")
    html = html.replace("--radius-md: 6px;", "--radius-md: 12px;")

    # ═══════════════════════════════════════════
    # 2. HERO LAYOUT FIXES
    # ═══════════════════════════════════════════
    # 2a. Reduce hero height
    html = html.replace(
        "height: 100vh;\n  min-height: 640px;",
        "height: 78vh;\n  min-height: 520px;",
    )

    # 2b. Raise content to airplane height (flex-start + top padding)
    html = html.replace(
        "justify-content: flex-end;\n  padding: 0 clamp(28px, 7vw, 100px) clamp(90px, 14vh, 160px);",
        "justify-content: flex-start;\n  padding: clamp(140px, 22vh, 200px) clamp(28px, 7vw, 100px) 0;",
    )

    # 2c. Slightly smaller hero title font
    html = html.replace(
        "font-size: clamp(40px, 8vw, 110px);",
        "font-size: clamp(34px, 6.5vw, 84px);",
    )

    # 2d. Info cards: stretch to full width with equal margins
    html = html.replace(
        "flex: 0 0 clamp(220px, 28vw, 280px);",
        "flex: 1 1 0;\n  min-width: 180px;",
    )

    # ═══════════════════════════════════════════
    # 3. TITLE TAG UPDATE
    # ═══════════════════════════════════════════
    html = html.replace("(V3)", "(V4)")

    # ═══════════════════════════════════════════
    # 4. FRONTEND-DESIGN POLISH (inject before </style>)
    # ═══════════════════════════════════════════
    # Find the RESPONSIVE section and inject polish CSS before </style>
    html = html.replace("</style>", FD_POLISH_CSS + "\n</style>", 1)

    return html


if __name__ == "__main__":
    # ── Transit V4 ──
    print("Generating transit-demoV4.html...")
    t = read("transit-demoV3.html")
    t = apply_changes(t)
    write("transit-demoV4.html", t)
    print(f"  -> transit-demoV4.html ({len(t):,} bytes)")

    # ── Delay V4 ──
    print("Generating delay-demoV4.html...")
    d = read("delay-demoV3.html")
    d = apply_changes(d, is_delay=True)
    write("delay-demoV4.html", d)
    print(f"  -> delay-demoV4.html ({len(d):,} bytes)")

    print("Done!")
