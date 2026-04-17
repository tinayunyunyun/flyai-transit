#!/usr/bin/env python3
"""
Build script for FlyAI Transit visual-v2-imp-a.html and visual-v2-imp-b.html
Embeds base64 images from image-manifest.json into self-contained HTML files.
"""
import json, os

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
MANIFEST_PATH = os.path.join(SCRIPT_DIR, 'public/images/image-manifest.json')

with open(MANIFEST_PATH) as f:
    IMG = json.load(f)

# ═══════════════════════════════════════════════════════════════════════
# VERSION A: 极致精确 / 高级质感 / 细节完美
# Fonts: DM Sans + Space Grotesk + JetBrains Mono
# Palette: Warm luxury gold
# ═══════════════════════════════════════════════════════════════════════

HTML_A = f'''<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>PVG → DOH → LHR 转机方案 — FlyAI Transit</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=DM+Sans:ital,opsz,wght@0,9..40,300;0,9..40,400;0,9..40,500;0,9..40,600;0,9..40,700;1,9..40,300;1,9..40,400&family=Space+Grotesk:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500;600;700&display=swap" rel="stylesheet">
<style>
/* ══════════════════════════════════════════════════════════════
   VERSION A — 极致精确 · 高级质感 · 细节完美
   DM Sans + Space Grotesk + JetBrains Mono
   ══════════════════════════════════════════════════════════════ */
:root {{
  --bg: #FAFAF7;
  --bg-card: #FFFFFF;
  --bg-warm: #F5F0E8;
  --bg-dark: #0C0A08;
  --ink: #1C1917;
  --ink-2: #44403C;
  --ink-3: #78716C;
  --ink-4: #A8A29E;
  --gold: #92710C;
  --gold-light: #D4A520;
  --gold-b: #E8B82E;
  --gold-dim: rgba(146,113,12,0.10);
  --gold-pale: #FEF9E7;
  --sage: #16A34A;
  --sage-bg: rgba(22,163,74,0.07);
  --sky: #2563EB;
  --sky-bg: rgba(37,99,235,0.07);
  --delay-red: #DC4A30;
  --delay-bg: rgba(220,74,48,0.08);
  --div: #E7E5E0;
  --div-s: #F0EDE8;
  --fd: 'Space Grotesk','Helvetica Neue',sans-serif;
  --fb: 'DM Sans','Helvetica Neue',sans-serif;
  --fm: 'JetBrains Mono','Courier New',monospace;
  --ts-xs: 10px; --ts-sm: 12px; --ts-base: 14px; --ts-md: 16px;
  --ts-lg: 20px; --ts-xl: 28px; --ts-2xl: 52px;
}}
*,*::before,*::after {{ margin:0; padding:0; box-sizing:border-box; }}
:focus-visible {{ outline:2px solid var(--gold); outline-offset:2px; }}
html {{ scroll-behavior:smooth; }}
body {{
  background:var(--bg); color:var(--ink);
  font-family:var(--fb); font-weight:400;
  font-size:var(--ts-base); line-height:1.65;
  -webkit-font-smoothing:antialiased; overflow-x:hidden;
}}

/* ═══ ANIMATIONS ═══ */
@keyframes fadeUp {{ from{{opacity:0;transform:translateY(24px)}} to{{opacity:1;transform:translateY(0)}} }}
@keyframes slideUp {{ from{{opacity:0;transform:translateY(36px)}} to{{opacity:1;transform:translateY(0)}} }}
@keyframes heroZoom {{ from{{transform:scale(1)}} to{{transform:scale(1.12)}} }}
@keyframes drawLine {{ from{{width:0}} to{{width:140px}} }}
@keyframes dotGlow {{
  0%,100%{{box-shadow:0 0 16px var(--gold-light);transform:scale(1)}}
  50%{{box-shadow:0 0 28px var(--gold-light),0 0 56px rgba(212,165,32,0.35);transform:scale(1.15)}}
}}
@keyframes slamIn {{ from{{opacity:0;transform:scale(1.5)}} 60%{{opacity:1;transform:scale(0.95)}} to{{opacity:1;transform:scale(1)}} }}
@keyframes flipIn {{ from{{opacity:0;transform:rotateX(-90deg)}} 60%{{opacity:1;transform:rotateX(8deg)}} to{{opacity:1;transform:rotateX(0)}} }}
@keyframes barFill {{ from{{width:0}} to{{width:var(--tw)}} }}
@keyframes shimmer {{ 0%{{background-position:200% 0}} 100%{{background-position:-200% 0}} }}
@keyframes divGrow {{ from{{transform:scaleX(0)}} to{{transform:scaleX(1)}} }}
@keyframes scrollBounce {{ 0%,100%{{transform:translateX(-50%) translateY(0)}} 50%{{transform:translateX(-50%) translateY(6px)}} }}
@keyframes delayPulse {{ 0%,100%{{opacity:1;transform:scale(1)}} 50%{{opacity:0.5;transform:scale(1.5)}} }}
@keyframes filmScroll {{ from{{transform:translateX(0)}} to{{transform:translateX(-50%)}} }}
@media(min-width:768px){{ @keyframes drawLine {{ from{{width:0}} to{{width:220px}} }} }}

.anim {{ opacity:0; transform:translateY(36px); transition:none; }}
.anim.anim-vis {{ animation: slideUp 0.7s cubic-bezier(0.22,1,0.36,1) forwards; }}

/* ═══ TOPBAR ═══ */
.topbar {{
  position:sticky; top:0; z-index:50;
  background:rgba(250,250,247,0.85);
  backdrop-filter:blur(24px) saturate(1.8);
  -webkit-backdrop-filter:blur(24px) saturate(1.8);
  border-bottom:1px solid var(--div-s);
  height:52px;
}}
.topbar-in {{
  max-width:880px; margin:0 auto; padding:0 24px;
  height:100%; display:flex; align-items:center; justify-content:space-between;
}}
.logo {{ font-family:var(--fd); font-size:22px; font-weight:700; color:var(--ink); letter-spacing:-0.02em; }}
.logo em {{ font-style:normal; color:var(--gold); }}
.topbar-sep {{ width:1px; height:14px; background:var(--div); margin:0 12px; display:inline-block; vertical-align:middle; }}
.topbar-label {{ font-size:13px; color:var(--ink-3); font-weight:500; }}
.topbar-r {{ display:flex; align-items:center; gap:8px; }}
.topbar-meta {{ font-family:var(--fm); font-size:var(--ts-xs); color:var(--ink-4); letter-spacing:0.5px; }}
.btn {{
  display:inline-flex; align-items:center; gap:5px;
  padding:8px 18px; border-radius:6px;
  font-family:var(--fb); font-size:var(--ts-sm); font-weight:600;
  min-height:36px; cursor:pointer; border:none;
  transition:all 0.2s cubic-bezier(0.22,1,0.36,1);
  letter-spacing:0.01em;
}}
.btn-o {{
  background:var(--bg-card); border:1px solid var(--div); color:var(--ink-3);
  box-shadow:0 1px 2px rgba(0,0,0,0.04);
}}
.btn-o:hover {{ border-color:var(--gold); color:var(--gold); box-shadow:0 2px 8px rgba(146,113,12,0.1); }}
.btn-g {{
  background:linear-gradient(135deg,var(--gold) 0%,var(--gold-light) 100%);
  color:#fff; box-shadow:0 2px 12px rgba(146,113,12,0.25);
}}
.btn-g:hover {{ transform:translateY(-1px); box-shadow:0 4px 20px rgba(146,113,12,0.3); }}

/* ═══ HERO ═══ */
.hero {{
  position:relative; width:100%; height:100vh; min-height:620px;
  display:flex; flex-direction:column; justify-content:center; align-items:center;
  overflow:hidden; color:#fff;
}}
.hero__bg {{
  position:absolute; inset:0;
  background:url('{IMG["hero"]}') center/cover no-repeat;
  filter:brightness(0.25) saturate(0.7);
  animation:heroZoom 18s ease-out forwards;
}}
.hero__ov {{
  position:absolute; inset:0;
  background:linear-gradient(180deg,rgba(12,10,8,0.45) 0%,rgba(12,10,8,0.1) 40%,rgba(12,10,8,0.55) 75%,var(--bg) 100%);
}}
.hero__ct {{ position:relative; z-index:2; text-align:center; padding:0 24px; }}
.hero__label {{
  font-family:var(--fm); font-size:var(--ts-sm); font-weight:500;
  letter-spacing:0.3em; text-transform:uppercase; color:var(--gold-light);
  margin-bottom:36px; opacity:0; animation:fadeUp 0.6s ease-out 0.3s forwards;
}}
.hero__route {{ display:flex; align-items:center; justify-content:center; margin-bottom:20px; }}
.hero__iata {{
  font-family:var(--fd); font-size:100px; font-weight:700;
  letter-spacing:-0.04em; line-height:1; color:#fff;
}}
@media(min-width:768px) {{ .hero__iata {{ font-size:140px; }} }}
.hero__iata--left {{ opacity:0; transform:translateX(-80px); animation:slideL 0.8s cubic-bezier(0.16,1,0.3,1) 0.4s forwards; }}
.hero__iata--right {{ opacity:0; transform:translateX(80px); animation:slideR 0.8s cubic-bezier(0.16,1,0.3,1) 0.4s forwards; }}
@keyframes slideL {{ from{{opacity:0;transform:translateX(-80px)}} to{{opacity:1;transform:translateX(0)}} }}
@keyframes slideR {{ from{{opacity:0;transform:translateX(80px)}} to{{opacity:1;transform:translateX(0)}} }}
.hero__route-line {{
  display:flex; flex-direction:column; align-items:center; padding:0 28px; position:relative;
}}
.hero__route-line::before {{
  content:''; display:block; width:0; height:2px;
  background:linear-gradient(90deg,rgba(212,165,32,0.2),var(--gold-light),rgba(212,165,32,0.2));
  box-shadow:0 0 10px var(--gold-light),0 0 24px rgba(212,165,32,0.35);
  animation:drawLine 0.8s ease-out 0.7s forwards;
}}
.hero__dot {{
  width:12px; height:12px; border-radius:50%;
  background:var(--gold-light); margin-top:-7px;
  box-shadow:0 0 20px var(--gold-light);
  opacity:0; animation:dotIn 0.5s ease-out 1.2s forwards, dotGlow 2.5s ease-in-out 1.7s infinite;
}}
@keyframes dotIn {{ from{{opacity:0;transform:scale(0)}} to{{opacity:1;transform:scale(1)}} }}
.hero__dot-label {{
  font-family:var(--fd); font-size:18px; font-weight:600;
  color:var(--gold-light); margin-top:6px; letter-spacing:0.06em;
  opacity:0; animation:fadeUp 0.5s ease-out 1.4s forwards;
}}
.hero__sub {{
  font-size:var(--ts-md); font-weight:300; color:rgba(255,255,255,0.55);
  opacity:0; animation:fadeUp 0.5s ease-out 1.0s forwards;
}}
.hero__sub .mono {{ font-family:var(--fm); font-size:12px; letter-spacing:0.5px; }}
/* Airplane SVG for MotionPath */
#airplane-svg {{
  position:absolute; z-index:5; top:0; left:0; width:100%; height:100%;
  pointer-events:none; overflow:visible;
}}
#airplane {{ opacity:0; }}

/* Delay badge */
.delay-badge {{
  display:inline-flex; align-items:center; gap:6px;
  padding:6px 16px; border-radius:6px;
  background:var(--delay-bg); border:1px solid rgba(220,74,48,0.2);
  color:#FF6B4A; font-family:var(--fm); font-size:11px; font-weight:500;
  margin-top:16px; letter-spacing:0.3px;
  opacity:0; animation:fadeUp 0.5s ease-out 1.1s forwards;
}}
.delay-badge .pulse {{
  width:6px; height:6px; border-radius:50%; background:#FF6B4A;
  animation:delayPulse 1.5s ease-in-out infinite;
}}

/* Hero status */
.hero__status {{ margin-top:44px; display:flex; gap:44px; justify-content:center; }}
.hero__st {{ text-align:center; opacity:0; transform:translateY(20px); }}
.hero__st:nth-child(1){{animation:fadeUp 0.5s ease-out 1.5s forwards}}
.hero__st:nth-child(2){{animation:fadeUp 0.5s ease-out 1.6s forwards}}
.hero__st:nth-child(3){{animation:fadeUp 0.5s ease-out 1.7s forwards}}
.hero__st:nth-child(4){{animation:fadeUp 0.5s ease-out 1.8s forwards}}
.hero__st-val {{
  font-family:var(--fm); font-size:var(--ts-lg); font-weight:700;
  color:var(--gold-light); letter-spacing:0.5px;
}}
.hero__st-val.ok {{ color:#6EE7A0; }}
.hero__st-lbl {{
  font-size:var(--ts-xs); font-weight:500; color:rgba(255,255,255,0.35);
  text-transform:uppercase; letter-spacing:0.12em; margin-top:5px;
}}
.hero__scroll {{
  position:absolute; bottom:28px; left:50%; transform:translateX(-50%); z-index:2;
  font-family:var(--fm); font-size:10px; letter-spacing:0.2em; text-transform:uppercase;
  color:rgba(255,255,255,0.2);
  opacity:0; animation:fadeUp 0.5s ease-out 2s forwards, scrollBounce 2s ease-in-out 2.5s infinite;
}}

/* ═══ ANCHOR NAV ═══ */
.anchor-nav {{
  position:sticky; top:52px; z-index:40;
  background:rgba(250,250,247,0.92); backdrop-filter:blur(16px);
  -webkit-backdrop-filter:blur(16px);
  border-bottom:1px solid var(--div-s);
  overflow-x:auto; -webkit-overflow-scrolling:touch;
  scrollbar-width:none; display:none;
}}
.anchor-nav::-webkit-scrollbar {{ display:none; }}
.anchor-nav-in {{
  max-width:880px; margin:0 auto; padding:0 24px;
  display:flex; gap:4px; height:40px; align-items:center;
}}
.anchor-nav a {{
  font-family:var(--fm); font-size:10px; letter-spacing:0.1em;
  text-transform:uppercase; color:var(--ink-4); text-decoration:none;
  padding:6px 14px; border-radius:4px; white-space:nowrap;
  transition:all 0.2s; flex-shrink:0;
}}
.anchor-nav a:hover {{ color:var(--gold); background:var(--gold-dim); }}
.anchor-nav a.active {{ color:var(--gold); background:var(--gold-dim); font-weight:600; }}

/* ═══ DIVIDERS ═══ */
.divider {{
  width:100%; height:1px;
  background:linear-gradient(90deg,transparent,var(--gold-light),transparent);
  transform:scaleX(0); transform-origin:center;
}}
.divider--thick {{
  height:2px;
  background:linear-gradient(90deg,transparent 5%,var(--gold) 30%,var(--gold-light) 50%,var(--gold) 70%,transparent 95%);
  transform:scaleX(0); transform-origin:center;
}}
.divider.anim-vis,.divider--thick.anim-vis {{ animation:divGrow 0.8s ease-out forwards; }}

/* ═══ SECTIONS ═══ */
.section {{ max-width:880px; margin:0 auto; padding:56px 24px; }}
.section--compact {{ padding:36px 24px; }}
.section__title {{
  font-family:var(--fd); font-size:var(--ts-2xl); font-weight:700;
  letter-spacing:-0.02em; line-height:1.05; color:var(--ink); margin-bottom:8px;
}}
.section__sub {{
  font-family:var(--fm); font-size:var(--ts-xs); letter-spacing:0.15em;
  text-transform:uppercase; color:var(--ink-4); margin-bottom:40px;
}}
.sc {{
  font-size:var(--ts-xs); font-style:italic; color:var(--ink-4);
  margin-top:14px; text-align:right;
}}

/* ═══ BADGE ═══ */
.badge {{
  display:inline-flex; align-items:center; gap:4px;
  padding:3px 10px; border-radius:4px;
  font-family:var(--fm); font-size:var(--ts-xs); font-weight:500; letter-spacing:0.5px;
}}
.badge::before {{ content:''; width:5px; height:5px; border-radius:50%; }}
.b-rule {{ background:var(--sage-bg); color:var(--sage); }}
.b-rule::before {{ background:var(--sage); }}
.b-exp {{ background:rgba(212,165,32,0.08); color:var(--gold); }}
.b-exp::before {{ background:var(--gold); }}

/* ═══ CARD 1: CONCLUSION DETAIL ═══ */
.conclusion-grid {{ display:grid; grid-template-columns:1fr 1fr; gap:20px; }}
.cd {{
  background:var(--bg-card); padding:24px 28px; border-radius:8px;
  border-bottom:2px solid var(--gold);
  box-shadow:0 1px 3px rgba(0,0,0,0.04), 0 4px 16px rgba(0,0,0,0.03);
}}
.cd h4 {{
  font-family:var(--fd); font-size:var(--ts-lg); font-weight:600;
  color:var(--ink); letter-spacing:0.01em; margin-bottom:8px;
}}
.cd p {{ font-size:var(--ts-base); color:var(--ink-2); line-height:1.65; }}
.cd .cond {{ margin:10px 0 0 18px; font-size:var(--ts-base); color:var(--ink-3); line-height:1.75; }}
.cd .disc {{ font-size:var(--ts-xs); color:var(--ink-4); font-style:italic; margin-top:8px; }}

/* ═══ CARD 2: STEP FLOW ═══ */
.timeline {{ display:flex; flex-direction:column; }}
.step {{ display:grid; grid-template-columns:76px 1fr; min-height:96px; }}
.step__nc {{ display:flex; flex-direction:column; align-items:center; padding-top:4px; }}
.step__n {{
  font-family:var(--fd); font-size:var(--ts-2xl); font-weight:700;
  line-height:1; color:var(--gold); opacity:0; transform:scale(1.2);
  letter-spacing:-0.02em;
}}
.anim-vis .step__n {{ animation:slamIn 0.4s cubic-bezier(0.16,1,0.3,1) forwards; }}
.step__line {{ flex:1; width:2px; background:var(--div); margin-top:8px; }}
.step__ct {{ border-left:2px solid var(--div); padding:6px 0 32px 24px; }}
.step__ct h3 {{
  font-family:var(--fb); font-size:var(--ts-md); font-weight:600;
  color:var(--ink); margin-bottom:6px;
}}
.step__ct p {{ font-size:var(--ts-base); color:var(--ink-2); line-height:1.6; }}
.step-sign {{
  display:inline-flex; align-items:center; gap:4px; margin-top:8px;
  padding:3px 12px; border-radius:4px;
  background:var(--sky-bg); color:var(--sky);
  font-family:var(--fm); font-size:var(--ts-xs); font-weight:500;
}}
.step-warn {{
  display:block; margin-top:8px; padding:8px 12px; border-radius:4px;
  background:rgba(212,165,32,0.05); border-left:2px solid var(--gold);
  font-size:var(--ts-sm); color:var(--ink-3); line-height:1.55;
}}
.step-needs {{ display:flex; gap:6px; margin-top:8px; flex-wrap:wrap; }}
.step-needs span {{
  font-family:var(--fm); font-size:var(--ts-xs); color:var(--ink-3);
  background:var(--bg-warm); padding:3px 10px; border-radius:4px;
}}
.step__time {{ font-family:var(--fm); font-size:var(--ts-sm); color:var(--gold); margin-top:8px; font-weight:600; letter-spacing:0.5px; }}

/* ═══ PHOTO STRIP ═══ */
.photo-strip {{ width:100%; overflow:hidden; }}
.photo-strip__track {{
  display:flex; width:max-content;
  animation:filmScroll 65s linear infinite;
}}
.photo-strip__track img {{
  width:50vw; min-width:360px; height:170px;
  object-fit:cover; filter:brightness(0.88) saturate(0.9);
  display:block; flex-shrink:0;
}}

/* ═══ AIRPORT MAP ═══ */
.map-wrap {{ display:flex; flex-direction:column; align-items:center; gap:16px; padding:28px 0; }}
.map-svg {{ width:100%; max-width:400px; }}
.map-legend {{ display:flex; gap:24px; font-size:var(--ts-sm); color:var(--ink-3); }}
.map-legend .ldot {{
  width:10px; height:10px; border-radius:50%;
  display:inline-block; vertical-align:middle; margin-right:5px;
}}
.map-note {{
  text-align:center; font-size:var(--ts-sm); color:var(--ink-4);
  background:var(--bg-warm); padding:10px 18px; border-radius:6px; width:100%;
}}

/* ═══ CARDS (Queue, Budget, etc.) ═══ */
.section--duo {{
  display:grid; grid-template-columns:1fr 1fr; gap:24px;
  max-width:880px; margin:0 auto; padding:56px 24px;
}}
.section--duo .section__header {{ grid-column:1/-1; }}
.cards {{ display:flex; flex-direction:column; gap:2px; }}
.card {{
  background:var(--bg-card); padding:24px 28px;
  border-radius:8px;
  box-shadow:0 1px 3px rgba(0,0,0,0.04), 0 4px 16px rgba(0,0,0,0.03);
  transition:box-shadow 0.2s;
}}
.card:hover {{ box-shadow:0 2px 6px rgba(0,0,0,0.06), 0 8px 24px rgba(0,0,0,0.06); }}
.card__hd {{ display:flex; justify-content:space-between; align-items:baseline; margin-bottom:12px; }}
.card__lbl {{
  font-family:var(--fb); font-size:var(--ts-base); font-weight:500;
  text-transform:uppercase; letter-spacing:0.06em; color:var(--ink-3);
}}
.card--queue {{ border-top:3px solid var(--gold); border-radius:0 0 8px 8px; margin-bottom:8px; }}
.card--budget {{ border-top:3px solid var(--gold-b); border-radius:0 0 8px 8px; }}

/* Flip digits */
.card__val {{
  font-family:var(--fm); font-size:var(--ts-2xl); font-weight:700;
  color:var(--gold); line-height:1; display:inline-block; perspective:400px;
}}
.card__val .fd {{ display:inline-block; opacity:0; transform:rotateX(-90deg); transform-origin:center bottom; }}
.anim-vis .fd {{ animation:flipIn 0.5s cubic-bezier(0.16,1,0.3,1) forwards; }}
.anim-vis .fd:nth-child(2) {{ animation-delay:0.1s; }}
.anim-vis .fd:nth-child(3) {{ animation-delay:0.2s; }}
.card__unit {{ font-size:var(--ts-md); font-weight:400; color:var(--ink-4); margin-left:4px; }}

/* Budget bars */
.bbar {{ margin-top:14px; }}
.bbar__trk {{
  width:100%; height:10px; background:var(--bg-warm);
  border:1px solid var(--div-s); overflow:hidden; border-radius:3px;
}}
.bbar__fill {{
  height:100%;
  background:linear-gradient(90deg,var(--gold) 0%,#FFCC33 40%,#FFF5CC 50%,#FFCC33 60%,var(--gold) 100%);
  background-size:200% 100%; width:0!important; transition:none;
}}
.anim-vis .bbar__fill {{ animation:barFill 1s ease-out forwards, shimmer 2.5s ease-in-out 1s infinite; }}
.bbar__labels {{
  display:flex; justify-content:space-between; margin-top:5px;
  font-family:var(--fm); font-size:var(--ts-xs); color:var(--ink-4);
}}

.bar-row {{ margin-bottom:16px; }}
.bar-row:last-child {{ margin-bottom:0; }}
.bar-head {{ display:flex; justify-content:space-between; align-items:baseline; margin-bottom:6px; }}
.bar-lbl {{ font-size:var(--ts-base); color:var(--ink-2); font-weight:500; }}
.bar-val {{ font-family:var(--fm); font-size:var(--ts-base); font-weight:600; color:var(--ink); }}
.bar-val.green {{ color:var(--sage); }}
.bar-trk {{ height:8px; background:var(--bg-warm); border-radius:4px; overflow:hidden; }}
.bar-fill {{ height:100%; border-radius:4px; width:0%; transition:width 1s cubic-bezier(0.22,1,0.36,1); }}
.bar-fill.f-ink {{ background:var(--ink); }}
.bar-fill.f-sky {{ background:var(--sky); }}
.bar-fill.f-gold {{ background:linear-gradient(90deg,var(--gold),var(--gold-light)); }}
.bar-fill.f-sage {{ background:var(--sage); }}
.bar-ref {{
  font-family:var(--fm); font-size:9px; padding:2px 7px;
  background:var(--bg-warm); color:var(--ink-3); letter-spacing:0.5px;
  border-radius:3px;
}}

/* ═══ BAGGAGE ═══ */
.verdict {{
  display:flex; align-items:flex-start; gap:16px;
  padding:24px 28px; background:var(--sage-bg);
  border-left:4px solid var(--sage); border-radius:0 8px 8px 0;
}}
.verdict__ic {{
  width:44px; height:44px; border-radius:50%;
  background:var(--sage); display:flex; align-items:center; justify-content:center;
  font-family:var(--fd); font-size:16px; font-weight:700; color:#fff; flex-shrink:0;
}}
.verdict__main {{
  font-family:var(--fd); font-size:var(--ts-xl); font-weight:700;
  color:var(--sage); letter-spacing:0.01em;
}}
.verdict__sub {{ font-size:var(--ts-base); color:var(--ink-2); margin-top:4px; line-height:1.6; }}
.conf {{ display:flex; align-items:center; gap:4px; margin:14px 0; }}
.conf-bar {{ width:22px; height:3px; border-radius:2px; background:var(--div); }}
.conf-bar.on {{ background:var(--sage); }}
.conf-txt {{ font-size:var(--ts-xs); color:var(--ink-4); margin-left:8px; }}
.tag-code {{
  font-family:var(--fm); font-weight:700; font-size:var(--ts-base);
  color:var(--ink); background:var(--bg-warm);
  padding:4px 12px; border-radius:4px;
  border:1px solid var(--div-s); letter-spacing:0.5px;
}}
.tip-btn {{
  width:100%; display:flex; align-items:center; justify-content:space-between;
  padding:14px 18px; min-height:44px;
  border:1px dashed var(--div); border-radius:6px;
  background:none; cursor:pointer;
  font-family:var(--fb); font-size:var(--ts-base); font-weight:500;
  color:var(--ink-2); transition:all 0.2s; margin-top:12px;
}}
.tip-btn:hover {{ border-color:var(--gold); color:var(--gold); background:var(--gold-pale); }}
.tip-content {{ display:none; padding:14px 0 0; }}
.tip-content.open {{ display:block; }}
.tip-step {{
  display:flex; gap:12px; padding:10px 12px;
  background:var(--bg-warm); border-radius:4px;
  margin-bottom:6px; font-size:var(--ts-base); color:var(--ink-2); line-height:1.55;
}}
.tip-step .tn {{
  width:22px; height:22px; border-radius:50%;
  background:var(--div); color:var(--ink-3);
  font-size:10px; font-weight:700;
  display:flex; align-items:center; justify-content:center; flex-shrink:0;
}}
.confirm-box {{
  padding:14px 16px; background:var(--sky-bg);
  border:1px solid rgba(37,99,235,0.12); border-radius:6px;
  font-size:var(--ts-base); color:var(--sky); line-height:1.6; margin-top:10px;
}}

/* ═══ OFFLINE ═══ */
.off-row {{
  display:flex; align-items:center; gap:14px;
  padding:14px 16px; background:var(--bg);
  border:1px solid var(--div-s); border-radius:6px;
  margin-bottom:8px; transition:all 0.2s;
}}
.off-row:last-of-type {{ margin-bottom:0; }}
.off-row:hover {{ border-color:var(--gold); background:var(--gold-pale); }}
.off-ico {{ font-size:18px; flex-shrink:0; width:28px; text-align:center; }}
.off-info {{ flex:1; min-width:0; }}
.off-lbl {{ font-size:var(--ts-xs); color:var(--ink-4); font-weight:500; letter-spacing:0.3px; }}
.off-val {{ font-size:var(--ts-base); font-weight:600; color:var(--ink); margin-top:2px; }}
.copy {{
  flex-shrink:0; padding:8px 16px; min-height:36px;
  border:1px solid var(--div); border-radius:6px;
  background:var(--bg-card); font-size:var(--ts-xs); font-weight:600;
  color:var(--ink-3); cursor:pointer; font-family:var(--fb); transition:all 0.2s;
}}
.copy:hover {{ border-color:var(--gold); color:var(--gold); }}
.copy.copied {{ background:var(--sage-bg); border-color:var(--sage); color:var(--sage); }}
.copy-all {{
  display:flex; align-items:center; justify-content:center; gap:6px;
  width:100%; padding:12px; margin-top:14px;
  border:1px solid var(--gold); border-radius:6px;
  background:var(--gold-dim); color:var(--gold);
  font-family:var(--fb); font-size:13px; font-weight:600;
  cursor:pointer; transition:all 0.2s;
}}
.copy-all:hover {{ background:var(--gold-pale); border-color:var(--gold-b); }}
.copy-all.copied {{ background:var(--sage-bg); border-color:var(--sage); color:var(--sage); }}

/* ═══ BON VOYAGE ═══ */
.bon-voyage {{
  text-align:center; padding:28px;
  font-family:var(--fd); font-size:26px; font-weight:700;
  color:var(--gold); letter-spacing:-0.01em;
  opacity:0; transition:opacity 0.8s ease;
}}
.bon-voyage.vis {{ opacity:1; }}

/* ═══ FOOTER ═══ */
.footer {{
  text-align:center; padding:56px 24px 72px;
  border-top:1px solid var(--div);
}}
.footer__brand {{
  font-family:var(--fd); font-size:var(--ts-xl); font-weight:700;
  letter-spacing:0.06em; color:var(--gold);
}}
.footer__sub {{
  font-family:var(--fm); font-size:var(--ts-xs); letter-spacing:0.2em;
  text-transform:uppercase; color:var(--ink-4); margin-top:8px;
}}
.footer__note {{ font-size:var(--ts-sm); color:var(--ink-4); font-weight:300; margin-top:18px; }}
.footer__id {{ font-family:var(--fm); font-size:var(--ts-xs); color:var(--div); margin-top:10px; }}

/* ═══ RESPONSIVE ═══ */
@media(max-width:768px) {{
  .section--duo {{ grid-template-columns:1fr; }}
}}
@media(max-width:640px) {{
  .hero__iata {{ font-size:72px!important; }}
  .hero__status {{ gap:20px; flex-wrap:wrap; }}
  .anchor-nav-in {{ gap:2px; padding:0 12px; }}
  .anchor-nav a {{ padding:5px 8px; font-size:9px; }}
  .section {{ padding:40px 16px; }}
  .section__title {{ font-size:38px; }}
  .conclusion-grid {{ grid-template-columns:1fr; }}
  .step {{ grid-template-columns:56px 1fr; }}
  .step__n {{ font-size:42px; }}
  .card {{ padding:20px 20px; }}
  .card__val {{ font-size:38px; }}
  .verdict {{ flex-direction:column; gap:12px; padding:18px; }}
}}
@media(prefers-reduced-motion:reduce) {{
  *,*::before,*::after {{ animation-duration:0.01ms!important; animation-iteration-count:1!important; transition-duration:0.01ms!important; }}
  .hero__bg {{ transform:scale(1.05); }}
  .hero__iata--left,.hero__iata--right,.hero__label,.hero__sub,.hero__dot,.hero__dot-label,.hero__st,.hero__scroll {{ opacity:1; transform:none; }}
  .anim {{ opacity:1; transform:none; }}
  .anim .step__n,.anim .fd {{ opacity:1; transform:none; }}
  .divider,.divider--thick {{ transform:scaleX(1); }}
  .bbar__fill {{ width:var(--tw)!important; }}
  .bar-fill {{ transition:none; }}
  .photo-strip__track {{ animation:none; }}
  .delay-badge {{ opacity:1; }}
}}
</style>
</head>
<body>

<!-- SKIP LINK -->
<a href="#main-content" style="position:absolute;left:-9999px;top:auto;width:1px;height:1px;overflow:hidden;z-index:100;padding:12px 24px;background:var(--gold);color:#fff;font-weight:600;font-size:14px;border-radius:6px" onfocus="this.style.cssText='position:fixed;left:16px;top:16px;z-index:100;padding:12px 24px;background:var(--gold);color:#fff;font-weight:600;font-size:14px;border-radius:6px'" onblur="this.style.cssText='position:absolute;left:-9999px'">跳到主要内容</a>

<!-- TOPBAR -->
<div class="topbar" role="banner">
  <div class="topbar-in">
    <div style="display:flex;align-items:center">
      <div class="logo">FLY<em>AI</em></div>
      <span class="topbar-sep"></span>
      <span class="topbar-label">转机指引 · DOH</span>
    </div>
    <div class="topbar-r">
      <span class="topbar-meta">有效至 04/16 10:00</span>
      <button class="btn btn-o" onclick="copyLink()">复制链接</button>
      <button class="btn btn-g" onclick="screenshot()">截图分享</button>
    </div>
  </div>
</div>

<!-- ANCHOR NAV -->
<nav class="anchor-nav" id="anchor-nav" role="navigation" aria-label="卡片导航">
  <div class="anchor-nav-in">
    <a href="#sec-steps">步骤</a>
    <a href="#sec-map">地图</a>
    <a href="#sec-queue">排队</a>
    <a href="#sec-budget">时间</a>
    <a href="#sec-baggage">行李</a>
    <a href="#sec-offline">离线</a>
  </div>
</nav>

<!-- ═══ HERO ═══ -->
<section class="hero">
  <div class="hero__bg"></div>
  <div class="hero__ov"></div>
  <svg id="airplane-svg" viewBox="0 0 800 600">
    <path id="flight-path" d="M 80,420 C 200,380 350,200 400,180 C 450,160 600,200 720,380" fill="none" stroke="none"/>
    <g id="airplane" transform="translate(0,0)">
      <polygon points="0,-8 20,0 0,8 4,0" fill="var(--gold-light)" opacity="0.9"/>
    </g>
  </svg>
  <div class="hero__ct">
    <p class="hero__label">FlyAI Transit Guide</p>
    <div class="hero__route">
      <span class="hero__iata hero__iata--left">PVG</span>
      <div class="hero__route-line">
        <div class="hero__dot"></div>
        <span class="hero__dot-label">DOH</span>
      </div>
      <span class="hero__iata hero__iata--right">LHR</span>
    </div>
    <p class="hero__sub"><span class="mono">QR123</span> 上海浦东 &rarr; 哈马德国际机场 &rarr; 伦敦希思罗 <span class="mono">QR456</span></p>
    <div class="delay-badge"><span class="pulse"></span> QR123 入境航班延误约 20 分钟 · 转机时间已从 3h 调整为 2h40m</div>
    <div class="hero__status">
      <div class="hero__st"><div class="hero__st-val">3h</div><div class="hero__st-lbl">转机时间</div></div>
      <div class="hero__st"><div class="hero__st-val ok">充裕</div><div class="hero__st-lbl">时间压力</div></div>
      <div class="hero__st"><div class="hero__st-val ok">免入境</div><div class="hero__st-lbl">入境要求</div></div>
      <div class="hero__st"><div class="hero__st-val" style="color:var(--gold-b)">直挂</div><div class="hero__st-lbl">行李</div></div>
    </div>
  </div>
  <div class="hero__scroll">Scroll to begin ↓</div>
</section>

<!-- ═══ CARD 1: CONCLUSION DETAIL ═══ -->
<main id="main-content">
<div style="max-width:880px;margin:0 auto;padding:28px 24px 0">
  <div class="conclusion-grid anim">
    <div class="cd">
      <h4>IMMIGRATION</h4>
      <p>DOH 哈马德机场转机无需入境，设有 airside 转机通道</p>
      <div style="margin-top:10px"><span class="badge b-rule">官方规则</span></div>
    </div>
    <div class="cd">
      <h4>VISA</h4>
      <p>中国护照持有人可享 96 小时卡塔尔过境免签</p>
      <ul class="cond"><li>持有效护照</li><li>持已确认的续程机票</li><li>停留不超过 96 小时</li></ul>
      <p class="disc">请以航司柜台/机场官方/出入境管理部门为准</p>
    </div>
  </div>
</div>

<div class="divider--thick anim" style="margin-top:36px"></div>

<!-- ═══ CARD 2: STEP FLOW ═══ -->
<section class="section" id="sec-steps">
  <h2 class="section__title anim">分步指引</h2>
  <p class="section__sub anim">TRANSIT STEPS · C18 到达 → B12 出发</p>
  <div class="timeline">
    <div class="step anim">
      <div class="step__nc"><span class="step__n">01</span><div class="step__line"></div></div>
      <div class="step__ct">
        <h3>下机后跟随 Transfer 指示牌</h3>
        <p>从 C18 号门下机后，跟随头顶蓝色指示牌【Transfer / Connections】方向前行</p>
        <div class="step-sign">Transfer / Connections</div>
        <div class="step-warn">不要误走 Arrivals / Immigration 方向，否则需出境再重新安检</div>
        <div class="step-needs"><span>护照</span><span>后段登机牌</span></div>
        <p class="step__time">~ 5 MIN</p>
        <span class="badge b-rule" style="margin-top:6px">官方规则</span>
      </div>
    </div>
    <div class="step anim">
      <div class="step__nc"><span class="step__n">02</span><div class="step__line"></div></div>
      <div class="step__ct">
        <h3>通过转机安检</h3>
        <p>进入转机专用安检通道，将电子设备、液体取出放入托盘。DOH 安检通常较快，预计 10-15 分钟</p>
        <div class="step-sign">Security / Transfer Security</div>
        <div class="step-warn">记得提前将随身携带的液体（100ml 以内）装入透明袋</div>
        <div class="step-needs"><span>护照</span><span>登机牌</span></div>
        <p class="step__time">~ 15 MIN</p>
        <span class="badge b-exp" style="margin-top:6px">旅客经验</span>
      </div>
    </div>
    <div class="step anim">
      <div class="step__nc"><span class="step__n">03</span><div class="step__line"></div></div>
      <div class="step__ct">
        <h3>前往 B Concourse 候机楼</h3>
        <p>安检后，从 C 区步行或乘坐内部接驳车前往 B 区（约 10 分钟步行）。B12 登机口在 B 区中段</p>
        <div class="step-sign">Concourse B / B Gates</div>
        <div class="step-warn">DOH 免税区较大，容易迷路。建议紧跟头顶指示牌</div>
        <div class="step-needs"><span>登机牌</span></div>
        <p class="step__time">~ 12 MIN</p>
        <span class="badge b-rule" style="margin-top:6px">官方规则</span>
      </div>
    </div>
    <div class="step anim">
      <div class="step__nc"><span class="step__n">04</span><div class="step__line"></div></div>
      <div class="step__ct">
        <h3>抵达 B12 登机口候机</h3>
        <p>到达 B12 登机口后可在座位区等候。建议提前 45 分钟抵达。QR456 预计 14:30 开始登机</p>
        <div class="step-sign">Gate B12</div>
        <div class="step-needs"><span>登机牌</span></div>
        <p class="step__time">~ 5 MIN</p>
        <span class="badge b-rule" style="margin-top:6px">官方规则</span>
      </div>
    </div>
  </div>
  <p class="sc">via 官方规则 + 旅客经验</p>
</section>

<!-- PHOTO STRIP -->
<div class="photo-strip">
  <div class="photo-strip__track">
    <img src="{IMG['departures']}" alt="Departures">
    <img src="{IMG['lounges']}" alt="Lounge">
    <img src="{IMG['shop']}" alt="Shopping">
    <img src="{IMG['dine']}" alt="Dining">
    <img src="{IMG['departures']}" alt="Departures">
    <img src="{IMG['lounges']}" alt="Lounge">
    <img src="{IMG['shop']}" alt="Shopping">
    <img src="{IMG['dine']}" alt="Dining">
  </div>
</div>

<div class="divider anim"></div>

<!-- ═══ CARD 3: AIRPORT MAP ═══ -->
<section class="section" id="sec-map">
  <h2 class="section__title anim">航站楼地图</h2>
  <p class="section__sub anim">TERMINAL MAP · DOH 单航站楼 · 5 Concourse</p>
  <div class="anim">
    <div class="map-wrap">
      <svg class="map-svg" viewBox="0 0 380 300" role="img" aria-label="哈马德国际机场航站楼地图：从 C18 到达经安检至 B12 出发">
        <ellipse cx="175" cy="155" rx="145" ry="112" fill="var(--bg-warm)" stroke="var(--div)" stroke-width="1.5"/>
        <line x1="175" y1="155" x2="90" y2="72" stroke="var(--div)" stroke-width="8" stroke-linecap="round"/>
        <line x1="175" y1="155" x2="250" y2="72" stroke="var(--div)" stroke-width="8" stroke-linecap="round"/>
        <line x1="175" y1="155" x2="315" y2="155" stroke="var(--div)" stroke-width="8" stroke-linecap="round"/>
        <line x1="175" y1="155" x2="255" y2="232" stroke="var(--div)" stroke-width="8" stroke-linecap="round"/>
        <line x1="175" y1="155" x2="85" y2="232" stroke="var(--div)" stroke-width="8" stroke-linecap="round"/>
        <circle cx="175" cy="155" r="16" fill="var(--gold-pale)" stroke="var(--gold)" stroke-width="1.5"/>
        <text x="175" y="159" text-anchor="middle" fill="var(--gold)" font-size="8" font-weight="700" font-family="var(--fm)">SEC</text>
        <path d="M 90 90 L 110 118 L 175 155 L 220 198 L 255 218" fill="none" stroke="var(--gold)" stroke-width="2.5" stroke-linecap="round" stroke-dasharray="6 4" class="transfer-path"/>
        <circle cx="90" cy="72" r="16" fill="var(--sky-bg)" stroke="var(--sky)" stroke-width="2"/>
        <text x="90" y="76" text-anchor="middle" fill="var(--sky)" font-size="12" font-weight="700">C</text>
        <text x="90" y="55" text-anchor="middle" fill="var(--sky)" font-size="9" font-weight="600">C18 到达</text>
        <circle cx="250" cy="72" r="16" fill="var(--bg)" stroke="var(--div)" stroke-width="1.5"/>
        <text x="250" y="76" text-anchor="middle" fill="var(--ink-3)" font-size="12" font-weight="700">D</text>
        <circle cx="315" cy="155" r="16" fill="var(--bg)" stroke="var(--div)" stroke-width="1.5"/>
        <text x="315" y="159" text-anchor="middle" fill="var(--ink-3)" font-size="12" font-weight="700">E</text>
        <circle cx="255" cy="232" r="16" fill="var(--sage-bg)" stroke="var(--sage)" stroke-width="2"/>
        <text x="255" y="236" text-anchor="middle" fill="var(--sage)" font-size="12" font-weight="700">B</text>
        <text x="255" y="254" text-anchor="middle" fill="var(--sage)" font-size="9" font-weight="600">B12 出发</text>
        <circle cx="85" cy="232" r="16" fill="var(--bg)" stroke="var(--div)" stroke-width="1.5"/>
        <text x="85" y="236" text-anchor="middle" fill="var(--ink-3)" font-size="12" font-weight="700">A</text>
        <text x="175" y="290" text-anchor="middle" fill="var(--ink-4)" font-size="10" font-weight="500">Hamad International Airport · DOH</text>
      </svg>
      <div class="map-legend">
        <span><span class="ldot" style="background:var(--sky-bg);border:2px solid var(--sky)"></span>到达 (C)</span>
        <span><span class="ldot" style="background:var(--gold-pale);border:2px solid var(--gold)"></span>安检</span>
        <span><span class="ldot" style="background:var(--sage-bg);border:2px solid var(--sage)"></span>出发 (B)</span>
      </div>
      <div class="map-note">单航站楼 · 无需切换 · 5 Concourse (A–E)</div>
    </div>
  </div>
</section>

<div class="divider anim"></div>

<!-- ═══ CARDS 4+5: QUEUE + BUDGET ═══ -->
<section class="section--duo" id="sec-queue">
  <div class="section__header anim">
    <h2 class="section__title">排队 &amp; 时间</h2>
    <p class="section__sub">QUEUE &amp; TIME BUDGET · 实时排队预估 + 时间分配</p>
  </div>
  <div id="sec-queue-col">
    <div class="cards">
      <div class="card card--queue anim">
        <div class="card__hd">
          <span class="card__lbl">转机安检 Security</span>
          <div><span class="card__val"><span class="fd">1</span><span class="fd">5</span></span><span class="card__unit">min</span></div>
        </div>
        <div class="bbar">
          <div class="bbar__trk"><div class="bbar__fill" style="--tw:50%"></div></div>
          <div class="bbar__labels"><span>畅通 5min</span><span>中等繁忙</span><span>拥挤 30min</span></div>
        </div>
        <div style="margin-top:8px"><span class="badge b-rule">规则</span> <span class="sc" style="display:inline;margin:0">via flightqueue.com</span></div>
      </div>
      <div class="card card--queue anim">
        <div class="card__hd">
          <span class="card__lbl">入境审查 Immigration</span>
          <div><span class="card__val" style="color:var(--sage)"><span class="fd">0</span></span><span class="card__unit">min</span></div>
        </div>
        <div style="font-size:14px;color:var(--ink-2);margin-top:4px">无需入境，转机通道无排队</div>
        <div style="margin-top:8px"><span class="badge b-rule">规则</span></div>
      </div>
    </div>
  </div>
  <div id="sec-budget">
    <div class="card card--budget anim" id="budget-card">
      <div class="card__hd"><span class="card__lbl">时间预算</span><span style="font-family:var(--fm);font-size:var(--ts-xs);color:var(--sage)">180 min 转机（含延误调整）</span></div>
      <div class="bar-row">
        <div class="bar-head"><span class="bar-lbl">总转机时间</span><span class="bar-val">180 min</span></div>
        <div class="bar-trk"><div class="bar-fill f-ink" data-w="100"></div></div>
      </div>
      <div class="bar-row">
        <div class="bar-head"><span class="bar-lbl">MCT 最短中转 <span class="bar-ref">REF</span></span><span class="bar-val">60 min</span></div>
        <div class="bar-trk"><div class="bar-fill f-sky" data-w="33"></div></div>
      </div>
      <div class="bar-row">
        <div class="bar-head"><span class="bar-lbl">实际所需时间</span><span class="bar-val">55 min</span></div>
        <div class="bar-trk"><div class="bar-fill f-gold" data-w="31"></div></div>
      </div>
      <div class="bar-row">
        <div class="bar-head"><span class="bar-lbl">缓冲时间</span><span class="bar-val green">+125 min</span></div>
        <div class="bar-trk"><div class="bar-fill f-sage" data-w="69"></div></div>
      </div>
      <p style="font-size:13px;color:var(--ink-3);margin-top:18px;line-height:1.65;padding-left:16px;border-left:2px solid var(--gold-pale)">
        MCT 60 分钟 · 实际需 55 分钟 · 缓冲 125 分钟。充裕的转机时间，可悠闲探索免税店、享用美食或在休息室小憩。
      </p>
      <p class="sc">via dohahamadairport.com + FlyAI 智能计算</p>
    </div>
  </div>
</section>

<div class="divider anim"></div>

<!-- ═══ CARD 6: BAGGAGE ═══ -->
<section class="section" id="sec-baggage">
  <h2 class="section__title anim">行李判断</h2>
  <p class="section__sub anim">BAGGAGE · 直挂状态确认</p>
  <div class="anim">
    <div class="verdict">
      <div class="verdict__ic">OK</div>
      <div>
        <div class="verdict__main">THROUGH CHECK</div>
        <div class="verdict__sub">行李小票终点为 LHR（最终目的地），同航司 QR 联程票，行李将自动直挂</div>
      </div>
    </div>
    <div class="conf">
      <div class="conf-bar on"></div><div class="conf-bar"></div><div class="conf-bar"></div>
      <span class="conf-txt">判断等级 1 · 规则确认（高可信度）</span>
    </div>
    <div style="display:flex;align-items:center;gap:10px;margin:14px 0">
      <span style="font-size:14px;color:var(--ink-3)">行李小票终点</span>
      <span class="tag-code">LHR</span>
      <span style="font-size:12px;color:var(--ink-4)">· 非联运 · 非代码共享</span>
    </div>
    <button class="tip-btn" onclick="toggleTip()">
      <span>如何确认行李小票？</span>
      <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" id="tip-arrow"><path d="M19 9l-7 7-7-7"/></svg>
    </button>
    <div class="tip-content" id="tip-content">
      <div class="tip-step"><span class="tn">1</span>找到托运行李时收到的行李小票（贴在登机牌背面或单独条形码纸）</div>
      <div class="tip-step"><span class="tn">2</span>查看小票上的三字码序列（如 PVG → DOH → LHR）</div>
      <div class="tip-step"><span class="tn">3</span>若最后一个三字码是最终目的地 LHR → 行李直挂确认</div>
      <div class="tip-step"><span class="tn">4</span>若三字码止于 DOH → 需在中转行李转盘取回再托运</div>
      <div class="confirm-box"><strong>具体操作：</strong>查看行李小票上最后一个三字码是否为 LHR；若为 DOH 则需在转机行李转盘取出再托运</div>
    </div>
    <p class="sc">via 卡塔尔航空联程行李政策 · <span class="badge b-rule" style="display:inline-flex;vertical-align:middle">规则</span></p>
  </div>
</section>

<div class="divider anim"></div>

<!-- ═══ CARD 7: OFFLINE PACK ═══ -->
<section class="section section--compact" id="sec-offline">
  <h2 class="section__title anim">离线信息</h2>
  <p class="section__sub anim">OFFLINE PACK · 关键联系方式 · 截图备用</p>
  <div class="anim">
    <div class="off-row">
      <div class="off-ico">&#9742;</div>
      <div class="off-info"><div class="off-lbl">Qatar Airways 客服热线</div><div class="off-val">+974 4023 0000</div></div>
      <button class="copy" onclick="copyText(this,'+974 4023 0000')">复制</button>
    </div>
    <div class="off-row">
      <div class="off-ico">&#9881;</div>
      <div class="off-info"><div class="off-lbl">机场问讯台</div><div class="off-val">到达厅问讯台 / 转机安检旁服务台</div></div>
      <button class="copy" onclick="copyText(this,'到达厅问讯台 / 转机安检旁服务台')">复制</button>
    </div>
    <div class="off-row">
      <div class="off-ico">&#9951;</div>
      <div class="off-info"><div class="off-lbl">免费 Wi-Fi</div><div class="off-val">HIA Free WiFi（无需密码，全航站楼覆盖）</div></div>
      <button class="copy" onclick="copyText(this,'HIA Free WiFi')">复制</button>
    </div>
    <button class="copy-all" onclick="copyAll()">一键复制全部离线信息</button>
    <div style="text-align:center;margin-top:16px;padding-top:12px;border-top:1px dashed var(--div-s);font-size:11px;color:var(--ink-4)">建议截图保存 · 离线可用</div>
  </div>
</section>

<!-- BON VOYAGE -->
<div class="bon-voyage anim" id="bon-voyage">祝旅途愉快，一路顺风</div>

<div class="divider--thick anim"></div>
</main>

<!-- FOOTER -->
<footer class="footer anim" role="contentinfo">
  <div class="footer__brand">FLYAI TRANSIT</div>
  <div class="footer__sub">Your journey, intelligently guided</div>
  <p class="footer__note">智能中转指南 · 为中国旅客定制 · 仅供参考，请以机场及航司官方为准</p>
  <p class="footer__id">Plan ID: doh-demo · Expires: 2026-04-16T10:00:00Z</p>
</footer>

<script src="https://cdnjs.cloudflare.com/ajax/libs/gsap/3.12.5/gsap.min.js"></script>
<script src="https://cdnjs.cloudflare.com/ajax/libs/gsap/3.12.5/MotionPathPlugin.min.js"></script>
<script src="https://cdnjs.cloudflare.com/ajax/libs/gsap/3.12.5/ScrollTrigger.min.js"></script>
<script>
(function(){{
  'use strict';
  var rm = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  // Scroll reveal
  var io = new IntersectionObserver(function(es){{
    es.forEach(function(e){{
      if(e.isIntersecting){{ e.target.classList.add('anim-vis'); io.unobserve(e.target); }}
    }});
  }}, {{threshold:0.12, rootMargin:'0px 0px -30px 0px'}});
  document.querySelectorAll('.anim,.divider,.divider--thick').forEach(function(el){{
    if(rm){{ el.classList.add('anim-vis'); }} else {{ io.observe(el); }}
  }});

  // Budget bars
  if(!rm){{
    var bio = new IntersectionObserver(function(es){{
      es.forEach(function(e){{
        if(e.isIntersecting){{
          setTimeout(function(){{
            e.target.querySelectorAll('.bar-fill').forEach(function(b,i){{
              setTimeout(function(){{ b.style.width = b.getAttribute('data-w')+'%'; }}, i*120);
            }});
          }}, 200);
          bio.unobserve(e.target);
        }}
      }});
    }}, {{threshold:0.2}});
    var bc = document.getElementById('budget-card');
    if(bc) bio.observe(bc);
  }} else {{
    document.querySelectorAll('.bar-fill').forEach(function(b){{ b.style.width = b.getAttribute('data-w')+'%'; }});
  }}

  // SVG path draw
  var path = document.querySelector('.transfer-path');
  if(path && !rm){{
    var len = path.getTotalLength();
    path.style.strokeDasharray = len;
    path.style.strokeDashoffset = len;
    var pio = new IntersectionObserver(function(es){{
      es.forEach(function(e){{
        if(e.isIntersecting){{
          path.style.transition = 'stroke-dashoffset 1.5s cubic-bezier(0.22,1,0.36,1)';
          path.style.strokeDashoffset = '0';
          pio.unobserve(e.target);
        }}
      }});
    }}, {{threshold:0.3}});
    pio.observe(path.closest('.section') || path.parentElement);
  }} else if(path){{
    path.style.strokeDasharray = 'none';
    path.style.strokeDashoffset = '0';
  }}

  // GSAP MotionPath airplane
  if(!rm && typeof gsap !== 'undefined'){{
    gsap.registerPlugin(MotionPathPlugin, ScrollTrigger);
    var airplane = document.getElementById('airplane');
    if(airplane){{
      gsap.set(airplane, {{ opacity:0 }});
      gsap.to(airplane, {{
        opacity:0.9, duration:0.3, delay:2.2,
        onComplete: function(){{
          gsap.to(airplane, {{
            duration:3,
            ease:'power1.inOut',
            motionPath:{{
              path:'#flight-path',
              align:'#flight-path',
              autoRotate:true,
              alignOrigin:[0.5,0.5]
            }}
          }});
        }}
      }});
    }}
  }}

  // Show anchor nav after hero
  var anav = document.getElementById('anchor-nav');
  if(anav){{
    var heroEl = document.querySelector('.hero');
    var navObs = new IntersectionObserver(function(es){{
      anav.style.display = es[0].isIntersecting ? 'none' : 'block';
    }}, {{threshold:0.1}});
    if(heroEl) navObs.observe(heroEl);
  }}

  // Bon voyage
  var bv = document.getElementById('bon-voyage');
  if(bv && !rm){{
    var bvObs = new IntersectionObserver(function(es){{
      if(es[0].isIntersecting){{ bv.classList.add('vis'); bvObs.unobserve(bv); }}
    }}, {{threshold:0.5}});
    bvObs.observe(bv);
  }} else if(bv){{ bv.classList.add('vis'); }}

  // Image fallback
  document.querySelectorAll('.photo-strip__track img').forEach(function(img){{
    img.onerror = function(){{
      var fb = document.createElement('div');
      fb.style.cssText = 'width:50vw;min-width:360px;height:170px;display:flex;align-items:center;justify-content:center;background:linear-gradient(135deg,var(--bg-warm),var(--div-s));color:var(--ink-4);font-family:var(--fm);font-size:11px;letter-spacing:0.1em';
      fb.textContent = 'Hamad International Airport';
      img.parentNode.replaceChild(fb, img);
    }};
  }});
}})();

function toggleTip(){{
  var c=document.getElementById('tip-content'), a=document.getElementById('tip-arrow');
  c.classList.toggle('open');
  a.style.transform = c.classList.contains('open') ? 'rotate(180deg)' : 'rotate(0)';
}}
function copyText(btn,text){{
  navigator.clipboard.writeText(text).catch(function(){{
    var t=document.createElement('textarea');t.value=text;document.body.appendChild(t);t.select();document.execCommand('copy');document.body.removeChild(t);
  }});
  btn.textContent='已复制'; btn.classList.add('copied');
  setTimeout(function(){{ btn.textContent='复制'; btn.classList.remove('copied'); }}, 2000);
}}
function copyAll(){{
  var all='=== FlyAI Transit 离线信息 ===\\n\\n';
  all+='Qatar Airways 客服: +974 4023 0000\\n';
  all+='机场问讯台: 到达厅问讯台 / 转机安检旁服务台\\n';
  all+='WiFi: HIA Free WiFi（无需密码）\\n';
  all+='\\nPlan: https://transit.fly.ai/plan/doh-demo';
  var btn=document.querySelector('.copy-all');
  navigator.clipboard.writeText(all).catch(function(){{
    var t=document.createElement('textarea');t.value=all;document.body.appendChild(t);t.select();document.execCommand('copy');document.body.removeChild(t);
  }});
  btn.textContent='已复制全部信息'; btn.classList.add('copied');
  setTimeout(function(){{ btn.textContent='一键复制全部离线信息'; btn.classList.remove('copied'); }}, 2500);
}}
function copyLink(){{ copyText(document.querySelector('.btn-o'),'https://transit.fly.ai/plan/doh-demo'); }}
function screenshot(){{ alert('截图功能需要 html2canvas 库（在 Next.js 项目中已集成）'); }}
</script>
</body>
</html>'''

# ═══════════════════════════════════════════════════════════════════════
# VERSION B: 组件系统一致性 / 设计规范严谨 / 像素级对齐
# Fonts: Inter + IBM Plex Mono
# Palette: Cool-neutral Zinc system
# ═══════════════════════════════════════════════════════════════════════

HTML_B = f'''<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>PVG → DOH → LHR 转机方案 — FlyAI Transit</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800;900&family=IBM+Plex+Mono:wght@400;500;600;700&display=swap" rel="stylesheet">
<style>
/* ══════════════════════════════════════════════════════════════
   VERSION B — 组件系统一致性 · 设计规范严谨 · 像素级对齐
   Inter + IBM Plex Mono · 8px Grid · Zinc Palette
   ══════════════════════════════════════════════════════════════ */
:root {{
  --bg: #F7F7F8;
  --bg-card: #FFFFFF;
  --bg-muted: #F0F0F2;
  --bg-dark: #18181B;
  --ink: #18181B;
  --ink-2: #3F3F46;
  --ink-3: #71717A;
  --ink-4: #A1A1AA;
  --border: #E4E4E7;
  --border-subtle: #F4F4F5;
  --accent: #92710C;
  --accent-hover: #A67D0E;
  --accent-bg: rgba(146,113,12,0.06);
  --accent-light: #D4A520;
  --success: #16A34A;
  --success-bg: rgba(22,163,74,0.06);
  --info: #2563EB;
  --info-bg: rgba(37,99,235,0.06);
  --danger: #DC2626;
  --danger-bg: rgba(220,38,38,0.06);
  --fb: 'Inter','Helvetica Neue',sans-serif;
  --fm: 'IBM Plex Mono','Courier New',monospace;
  /* Spacing: 8px grid */
  --sp-1:4px; --sp-2:8px; --sp-3:12px; --sp-4:16px;
  --sp-5:20px; --sp-6:24px; --sp-8:32px; --sp-10:40px; --sp-12:48px; --sp-16:64px;
  /* Type scale */
  --text-xs:11px; --text-sm:13px; --text-base:15px; --text-lg:18px;
  --text-xl:22px; --text-2xl:28px; --text-3xl:36px; --text-4xl:48px;
  /* Components */
  --radius-sm:6px; --radius-md:8px; --radius-lg:12px;
  --shadow-sm: 0 1px 2px rgba(0,0,0,0.04);
  --shadow-md: 0 2px 8px rgba(0,0,0,0.06);
  --shadow-lg: 0 4px 16px rgba(0,0,0,0.08);
  --card-padding: 20px;
}}
@media(min-width:768px) {{ :root {{ --card-padding: 24px; }} }}
*,*::before,*::after {{ margin:0; padding:0; box-sizing:border-box; }}
:focus-visible {{ outline:2px solid var(--accent); outline-offset:2px; }}
html {{ scroll-behavior:smooth; }}
body {{
  background:var(--bg); color:var(--ink);
  font-family:var(--fb); font-weight:400;
  font-size:var(--text-base); line-height:1.6;
  -webkit-font-smoothing:antialiased; overflow-x:hidden;
}}

/* ═══ ANIMATIONS ═══ */
@keyframes fadeUp {{ from{{opacity:0;transform:translateY(var(--sp-6))}} to{{opacity:1;transform:translateY(0)}} }}
@keyframes slideUp {{ from{{opacity:0;transform:translateY(var(--sp-8))}} to{{opacity:1;transform:translateY(0)}} }}
@keyframes heroZoom {{ from{{transform:scale(1)}} to{{transform:scale(1.1)}} }}
@keyframes drawLine {{ from{{width:0}} to{{width:140px}} }}
@keyframes dotGlow {{
  0%,100%{{box-shadow:0 0 var(--sp-4) var(--accent-light);transform:scale(1)}}
  50%{{box-shadow:0 0 var(--sp-6) var(--accent-light),0 0 var(--sp-12) rgba(212,165,32,0.3);transform:scale(1.15)}}
}}
@keyframes slamIn {{ from{{opacity:0;transform:scale(1.4)}} 60%{{opacity:1;transform:scale(0.96)}} to{{opacity:1;transform:scale(1)}} }}
@keyframes flipIn {{ from{{opacity:0;transform:rotateX(-90deg)}} 60%{{opacity:1;transform:rotateX(8deg)}} to{{opacity:1;transform:rotateX(0)}} }}
@keyframes barFill {{ from{{width:0}} to{{width:var(--tw)}} }}
@keyframes shimmer {{ 0%{{background-position:200% 0}} 100%{{background-position:-200% 0}} }}
@keyframes divGrow {{ from{{transform:scaleX(0)}} to{{transform:scaleX(1)}} }}
@keyframes scrollBounce {{ 0%,100%{{transform:translateX(-50%) translateY(0)}} 50%{{transform:translateX(-50%) translateY(var(--sp-2))}} }}
@keyframes delayPulse {{ 0%,100%{{opacity:1;transform:scale(1)}} 50%{{opacity:0.5;transform:scale(1.4)}} }}
@keyframes filmScroll {{ from{{transform:translateX(0)}} to{{transform:translateX(-50%)}} }}
@media(min-width:768px){{ @keyframes drawLine {{ from{{width:0}} to{{width:200px}} }} }}

.anim {{ opacity:0; transform:translateY(var(--sp-8)); transition:none; }}
.anim.anim-vis {{ animation:slideUp 0.65s cubic-bezier(0.22,1,0.36,1) forwards; }}

/* ═══ TOPBAR ═══ */
.topbar {{
  position:sticky; top:0; z-index:50;
  background:rgba(247,247,248,0.88);
  backdrop-filter:blur(20px) saturate(1.6);
  -webkit-backdrop-filter:blur(20px) saturate(1.6);
  border-bottom:1px solid var(--border);
  height:56px;
}}
.topbar-in {{
  max-width:880px; margin:0 auto; padding:0 var(--sp-6);
  height:100%; display:flex; align-items:center; justify-content:space-between;
}}
.logo {{ font-family:var(--fb); font-size:var(--text-xl); font-weight:900; color:var(--ink); letter-spacing:-0.03em; }}
.logo em {{ font-style:normal; color:var(--accent); }}
.topbar-sep {{ width:1px; height:var(--sp-4); background:var(--border); margin:0 var(--sp-3); display:inline-block; vertical-align:middle; }}
.topbar-label {{ font-size:var(--text-sm); color:var(--ink-3); font-weight:500; }}
.topbar-r {{ display:flex; align-items:center; gap:var(--sp-2); }}
.topbar-meta {{ font-family:var(--fm); font-size:var(--text-xs); color:var(--ink-4); letter-spacing:0.3px; }}
.btn {{
  display:inline-flex; align-items:center; gap:var(--sp-1);
  padding:var(--sp-2) var(--sp-4); border-radius:var(--radius-sm);
  font-family:var(--fb); font-size:var(--text-sm); font-weight:600;
  min-height:36px; cursor:pointer; border:none;
  transition:all 200ms ease-out;
}}
.btn-o {{
  background:var(--bg-card); border:1px solid var(--border); color:var(--ink-3);
  box-shadow:var(--shadow-sm);
}}
.btn-o:hover {{ border-color:var(--accent); color:var(--accent); }}
.btn-g {{
  background:var(--accent); color:#fff;
  box-shadow:0 2px var(--sp-3) rgba(146,113,12,0.2);
}}
.btn-g:hover {{ background:var(--accent-hover); transform:translateY(-1px); box-shadow:0 var(--sp-1) var(--sp-5) rgba(146,113,12,0.25); }}

/* ═══ HERO ═══ */
.hero {{
  position:relative; width:100%; height:100vh; min-height:620px;
  display:flex; flex-direction:column; justify-content:center; align-items:center;
  overflow:hidden; color:#fff;
}}
.hero__bg {{
  position:absolute; inset:0;
  background:url('{IMG["hero"]}') center/cover no-repeat;
  filter:brightness(0.22) saturate(0.65);
  animation:heroZoom 18s ease-out forwards;
}}
.hero__ov {{
  position:absolute; inset:0;
  background:linear-gradient(180deg,rgba(24,24,27,0.5) 0%,rgba(24,24,27,0.1) 40%,rgba(24,24,27,0.6) 75%,var(--bg) 100%);
}}
.hero__ct {{ position:relative; z-index:2; text-align:center; padding:0 var(--sp-6); }}
.hero__label {{
  font-family:var(--fm); font-size:var(--text-sm); font-weight:500;
  letter-spacing:0.25em; text-transform:uppercase; color:var(--accent-light);
  margin-bottom:var(--sp-8); opacity:0; animation:fadeUp 0.6s ease-out 0.3s forwards;
}}
.hero__route {{ display:flex; align-items:center; justify-content:center; margin-bottom:var(--sp-5); }}
.hero__iata {{
  font-family:var(--fb); font-size:96px; font-weight:900;
  letter-spacing:-0.05em; line-height:1; color:#fff;
}}
@media(min-width:768px) {{ .hero__iata {{ font-size:140px; }} }}
.hero__iata--left {{ opacity:0; transform:translateX(-80px); animation:slideL 0.8s cubic-bezier(0.16,1,0.3,1) 0.4s forwards; }}
.hero__iata--right {{ opacity:0; transform:translateX(80px); animation:slideR 0.8s cubic-bezier(0.16,1,0.3,1) 0.4s forwards; }}
@keyframes slideL {{ from{{opacity:0;transform:translateX(-80px)}} to{{opacity:1;transform:translateX(0)}} }}
@keyframes slideR {{ from{{opacity:0;transform:translateX(80px)}} to{{opacity:1;transform:translateX(0)}} }}
.hero__route-line {{ display:flex; flex-direction:column; align-items:center; padding:0 var(--sp-6); position:relative; }}
.hero__route-line::before {{
  content:''; display:block; width:0; height:2px;
  background:linear-gradient(90deg,rgba(212,165,32,0.15),var(--accent-light),rgba(212,165,32,0.15));
  box-shadow:0 0 var(--sp-2) var(--accent-light);
  animation:drawLine 0.8s ease-out 0.7s forwards;
}}
.hero__dot {{
  width:var(--sp-3); height:var(--sp-3); border-radius:50%;
  background:var(--accent-light); margin-top:-7px;
  box-shadow:0 0 var(--sp-5) var(--accent-light);
  opacity:0; animation:dotIn 0.5s ease-out 1.2s forwards, dotGlow 2.5s ease-in-out 1.7s infinite;
}}
@keyframes dotIn {{ from{{opacity:0;transform:scale(0)}} to{{opacity:1;transform:scale(1)}} }}
.hero__dot-label {{
  font-family:var(--fb); font-size:var(--text-lg); font-weight:800;
  color:var(--accent-light); margin-top:var(--sp-1); letter-spacing:0.04em;
  opacity:0; animation:fadeUp 0.5s ease-out 1.4s forwards;
}}
.hero__sub {{
  font-size:var(--text-base); font-weight:300; color:rgba(255,255,255,0.5);
  opacity:0; animation:fadeUp 0.5s ease-out 1.0s forwards;
}}
.hero__sub .mono {{ font-family:var(--fm); font-size:var(--text-sm); letter-spacing:0.5px; }}
/* Airplane SVG */
#airplane-svg {{
  position:absolute; z-index:5; top:0; left:0; width:100%; height:100%;
  pointer-events:none; overflow:visible;
}}
#airplane {{ opacity:0; }}

/* Delay badge */
.delay-badge {{
  display:inline-flex; align-items:center; gap:var(--sp-2);
  padding:var(--sp-1) var(--sp-4); border-radius:var(--radius-sm);
  background:var(--danger-bg); border:1px solid rgba(220,38,38,0.15);
  color:#EF4444; font-family:var(--fm); font-size:var(--text-xs); font-weight:500;
  margin-top:var(--sp-4); letter-spacing:0.3px;
  opacity:0; animation:fadeUp 0.5s ease-out 1.1s forwards;
}}
.delay-badge .pulse {{
  width:6px; height:6px; border-radius:50%; background:#EF4444;
  animation:delayPulse 1.5s ease-in-out infinite;
}}

/* Hero status */
.hero__status {{ margin-top:var(--sp-10); display:flex; gap:var(--sp-10); justify-content:center; }}
.hero__st {{ text-align:center; opacity:0; transform:translateY(var(--sp-5)); }}
.hero__st:nth-child(1){{animation:fadeUp 0.5s ease-out 1.5s forwards}}
.hero__st:nth-child(2){{animation:fadeUp 0.5s ease-out 1.6s forwards}}
.hero__st:nth-child(3){{animation:fadeUp 0.5s ease-out 1.7s forwards}}
.hero__st:nth-child(4){{animation:fadeUp 0.5s ease-out 1.8s forwards}}
.hero__st-val {{
  font-family:var(--fm); font-size:var(--text-xl); font-weight:700;
  color:var(--accent-light); letter-spacing:0.5px;
}}
.hero__st-val.ok {{ color:#4ADE80; }}
.hero__st-lbl {{
  font-size:var(--text-xs); font-weight:500; color:rgba(255,255,255,0.3);
  text-transform:uppercase; letter-spacing:0.12em; margin-top:var(--sp-1);
}}
.hero__scroll {{
  position:absolute; bottom:var(--sp-6); left:50%; transform:translateX(-50%); z-index:2;
  font-family:var(--fm); font-size:10px; letter-spacing:0.2em; text-transform:uppercase;
  color:rgba(255,255,255,0.2);
  opacity:0; animation:fadeUp 0.5s ease-out 2s forwards, scrollBounce 2s ease-in-out 2.5s infinite;
}}

/* ═══ ANCHOR NAV ═══ */
.anchor-nav {{
  position:sticky; top:56px; z-index:40;
  background:rgba(247,247,248,0.92); backdrop-filter:blur(var(--sp-4));
  -webkit-backdrop-filter:blur(var(--sp-4));
  border-bottom:1px solid var(--border);
  overflow-x:auto; -webkit-overflow-scrolling:touch;
  scrollbar-width:none; display:none;
}}
.anchor-nav::-webkit-scrollbar {{ display:none; }}
.anchor-nav-in {{
  max-width:880px; margin:0 auto; padding:0 var(--sp-6);
  display:flex; gap:var(--sp-1); height:var(--sp-10); align-items:center;
}}
.anchor-nav a {{
  font-family:var(--fm); font-size:var(--text-xs); letter-spacing:0.08em;
  text-transform:uppercase; color:var(--ink-4); text-decoration:none;
  padding:var(--sp-1) var(--sp-3); white-space:nowrap;
  transition:all 200ms ease-out; flex-shrink:0;
  border-bottom:2px solid transparent;
}}
.anchor-nav a:hover {{ color:var(--accent); border-bottom-color:var(--accent); }}
.anchor-nav a.active {{ color:var(--accent); border-bottom-color:var(--accent); font-weight:600; }}

/* ═══ DIVIDERS ═══ */
.divider {{
  width:100%; height:1px;
  background:linear-gradient(90deg,transparent,var(--accent),transparent);
  transform:scaleX(0); transform-origin:center;
}}
.divider--thick {{
  height:2px;
  background:linear-gradient(90deg,transparent 5%,var(--accent) 30%,var(--accent-light) 50%,var(--accent) 70%,transparent 95%);
  transform:scaleX(0); transform-origin:center;
}}
.divider.anim-vis,.divider--thick.anim-vis {{ animation:divGrow 0.8s ease-out forwards; }}

/* ═══ SECTIONS ═══ */
.section {{ max-width:880px; margin:0 auto; padding:var(--sp-12) var(--sp-6); }}
.section--compact {{ padding:var(--sp-8) var(--sp-6); }}
.section__title {{
  font-family:var(--fb); font-size:var(--text-3xl); font-weight:800;
  letter-spacing:-0.03em; line-height:1.1; color:var(--ink); margin-bottom:var(--sp-2);
}}
.section__sub {{
  font-family:var(--fm); font-size:var(--text-xs); letter-spacing:0.12em;
  text-transform:uppercase; color:var(--ink-4); margin-bottom:var(--sp-8);
}}
.sc {{
  font-size:var(--text-xs); font-style:italic; color:var(--ink-4);
  margin-top:var(--sp-3); text-align:right;
}}

/* ═══ BADGE (strict component) ═══ */
.badge {{
  display:inline-flex; align-items:center; gap:var(--sp-1);
  padding:var(--sp-1) var(--sp-2); border-radius:var(--radius-sm);
  font-family:var(--fm); font-size:var(--text-xs); font-weight:500; letter-spacing:0.3px;
}}
.badge::before {{ content:''; width:5px; height:5px; border-radius:50%; }}
.b-rule {{ background:var(--success-bg); color:var(--success); }}
.b-rule::before {{ background:var(--success); }}
.b-exp {{ background:var(--accent-bg); color:var(--accent); }}
.b-exp::before {{ background:var(--accent); }}

/* ═══ CARD 1: CONCLUSION ═══ */
.conclusion-grid {{ display:grid; grid-template-columns:1fr 1fr; gap:var(--sp-4); }}
.cd {{
  background:var(--bg-card); padding:var(--card-padding);
  border-radius:var(--radius-md); border:1px solid var(--border);
  box-shadow:var(--shadow-sm);
}}
.cd h4 {{
  font-family:var(--fb); font-size:var(--text-lg); font-weight:700;
  color:var(--ink); letter-spacing:-0.01em; margin-bottom:var(--sp-2);
}}
.cd p {{ font-size:var(--text-base); color:var(--ink-2); line-height:1.6; }}
.cd .cond {{ margin:var(--sp-2) 0 0 var(--sp-4); font-size:var(--text-base); color:var(--ink-3); line-height:1.75; }}
.cd .disc {{ font-size:var(--text-xs); color:var(--ink-4); font-style:italic; margin-top:var(--sp-2); }}

/* ═══ CARD 2: STEP FLOW ═══ */
.timeline {{ display:flex; flex-direction:column; }}
.step {{ display:grid; grid-template-columns:72px 1fr; min-height:96px; }}
.step__nc {{ display:flex; flex-direction:column; align-items:center; padding-top:var(--sp-1); }}
.step__n {{
  font-family:var(--fb); font-size:var(--text-4xl); font-weight:900;
  line-height:1; color:var(--accent); opacity:0; transform:scale(1.2);
  letter-spacing:-0.03em;
}}
.anim-vis .step__n {{ animation:slamIn 0.4s cubic-bezier(0.16,1,0.3,1) forwards; }}
.step__line {{ flex:1; width:2px; background:var(--border); margin-top:var(--sp-2); }}
.step__ct {{ border-left:2px solid var(--border); padding:var(--sp-2) 0 var(--sp-8) var(--sp-5); }}
.step__ct h3 {{
  font-family:var(--fb); font-size:var(--text-lg); font-weight:600;
  color:var(--ink); margin-bottom:var(--sp-1);
}}
.step__ct p {{ font-size:var(--text-base); color:var(--ink-2); line-height:1.6; }}
.step-sign {{
  display:inline-flex; align-items:center; gap:var(--sp-1); margin-top:var(--sp-2);
  padding:var(--sp-1) var(--sp-3); border-radius:var(--radius-sm);
  background:var(--info-bg); color:var(--info);
  font-family:var(--fm); font-size:var(--text-xs); font-weight:500;
}}
.step-warn {{
  display:block; margin-top:var(--sp-2); padding:var(--sp-2) var(--sp-3);
  border-radius:var(--radius-sm);
  background:rgba(146,113,12,0.04); border-left:2px solid var(--accent);
  font-size:var(--text-sm); color:var(--ink-3); line-height:1.55;
}}
.step-needs {{ display:flex; gap:var(--sp-2); margin-top:var(--sp-2); flex-wrap:wrap; }}
.step-needs span {{
  font-family:var(--fm); font-size:var(--text-xs); color:var(--ink-3);
  background:var(--bg-muted); padding:var(--sp-1) var(--sp-2); border-radius:var(--radius-sm);
}}
.step__time {{ font-family:var(--fm); font-size:var(--text-sm); color:var(--accent); margin-top:var(--sp-2); font-weight:600; letter-spacing:0.5px; }}

/* ═══ PHOTO STRIP ═══ */
.photo-strip {{ width:100%; overflow:hidden; }}
.photo-strip__track {{
  display:flex; width:max-content;
  animation:filmScroll 60s linear infinite;
}}
.photo-strip__track img {{
  width:50vw; min-width:360px; height:160px;
  object-fit:cover; filter:brightness(0.85) saturate(0.9);
  display:block; flex-shrink:0;
}}

/* ═══ MAP ═══ */
.map-wrap {{ display:flex; flex-direction:column; align-items:center; gap:var(--sp-4); padding:var(--sp-6) 0; }}
.map-svg {{ width:100%; max-width:400px; }}
.map-legend {{ display:flex; gap:var(--sp-6); font-size:var(--text-sm); color:var(--ink-3); }}
.map-legend .ldot {{
  width:10px; height:10px; border-radius:50%;
  display:inline-block; vertical-align:middle; margin-right:var(--sp-1);
}}
.map-note {{
  text-align:center; font-size:var(--text-sm); color:var(--ink-4);
  background:var(--bg-muted); padding:var(--sp-2) var(--sp-4); border-radius:var(--radius-sm); width:100%;
}}

/* ═══ CARDS (Queue, Budget) ═══ */
.section--duo {{
  display:grid; grid-template-columns:1fr 1fr; gap:var(--sp-6);
  max-width:880px; margin:0 auto; padding:var(--sp-12) var(--sp-6);
}}
.section--duo .section__header {{ grid-column:1/-1; }}
.cards {{ display:flex; flex-direction:column; gap:var(--sp-2); }}
.card {{
  background:var(--bg-card); padding:var(--card-padding);
  border-radius:var(--radius-md); border:1px solid var(--border);
  box-shadow:var(--shadow-sm); transition:box-shadow 200ms ease-out;
}}
.card:hover {{ box-shadow:var(--shadow-md); }}
.card__hd {{ display:flex; justify-content:space-between; align-items:baseline; margin-bottom:var(--sp-3); }}
.card__lbl {{
  font-family:var(--fb); font-size:var(--text-sm); font-weight:600;
  text-transform:uppercase; letter-spacing:0.06em; color:var(--ink-3);
}}
.card--queue {{ border-top:3px solid var(--accent); }}
.card--budget {{ border-top:3px solid var(--accent-light); }}

/* Flip digits */
.card__val {{
  font-family:var(--fm); font-size:var(--text-4xl); font-weight:700;
  color:var(--accent); line-height:1; display:inline-block; perspective:400px;
}}
.card__val .fd {{ display:inline-block; opacity:0; transform:rotateX(-90deg); transform-origin:center bottom; }}
.anim-vis .fd {{ animation:flipIn 0.5s cubic-bezier(0.16,1,0.3,1) forwards; }}
.anim-vis .fd:nth-child(2) {{ animation-delay:0.1s; }}
.anim-vis .fd:nth-child(3) {{ animation-delay:0.2s; }}
.card__unit {{ font-size:var(--text-base); font-weight:400; color:var(--ink-4); margin-left:var(--sp-1); }}

/* Budget bars */
.bbar {{ margin-top:var(--sp-4); }}
.bbar__trk {{
  width:100%; height:var(--sp-2); background:var(--bg-muted);
  border:1px solid var(--border-subtle); overflow:hidden; border-radius:var(--sp-1);
}}
.bbar__fill {{
  height:100%;
  background:linear-gradient(90deg,var(--accent) 0%,#FFCC33 40%,#FFF5CC 50%,#FFCC33 60%,var(--accent) 100%);
  background-size:200% 100%; width:0!important; transition:none;
}}
.anim-vis .bbar__fill {{ animation:barFill 1s ease-out forwards, shimmer 2.5s ease-in-out 1s infinite; }}
.bbar__labels {{
  display:flex; justify-content:space-between; margin-top:var(--sp-1);
  font-family:var(--fm); font-size:var(--text-xs); color:var(--ink-4);
}}

.bar-row {{ margin-bottom:var(--sp-4); }}
.bar-row:last-child {{ margin-bottom:0; }}
.bar-head {{ display:flex; justify-content:space-between; align-items:baseline; margin-bottom:var(--sp-1); }}
.bar-lbl {{ font-size:var(--text-base); color:var(--ink-2); font-weight:500; }}
.bar-val {{ font-family:var(--fm); font-size:var(--text-base); font-weight:600; color:var(--ink); }}
.bar-val.green {{ color:var(--success); }}
.bar-trk {{ height:var(--sp-2); background:var(--bg-muted); border-radius:var(--sp-1); overflow:hidden; }}
.bar-fill {{ height:100%; border-radius:var(--sp-1); width:0%; transition:width 1s cubic-bezier(0.22,1,0.36,1); }}
.bar-fill.f-ink {{ background:var(--ink); }}
.bar-fill.f-info {{ background:var(--info); }}
.bar-fill.f-accent {{ background:var(--accent); }}
.bar-fill.f-success {{ background:var(--success); }}
.bar-ref {{
  font-family:var(--fm); font-size:9px; padding:2px var(--sp-2);
  background:var(--bg-muted); color:var(--ink-3); letter-spacing:0.5px;
  border-radius:var(--radius-sm);
}}

/* ═══ BAGGAGE ═══ */
.verdict {{
  display:flex; align-items:flex-start; gap:var(--sp-4);
  padding:var(--card-padding); background:var(--success-bg);
  border-left:4px solid var(--success); border-radius:0 var(--radius-md) var(--radius-md) 0;
}}
.verdict__ic {{
  width:var(--sp-10); height:var(--sp-10); border-radius:50%;
  background:var(--success); display:flex; align-items:center; justify-content:center;
  font-family:var(--fb); font-size:var(--text-base); font-weight:800; color:#fff; flex-shrink:0;
}}
.verdict__main {{
  font-family:var(--fb); font-size:var(--text-2xl); font-weight:800;
  color:var(--success); letter-spacing:-0.01em;
}}
.verdict__sub {{ font-size:var(--text-base); color:var(--ink-2); margin-top:var(--sp-1); line-height:1.6; }}
.conf {{ display:flex; align-items:center; gap:var(--sp-1); margin:var(--sp-3) 0; }}
.conf-bar {{ width:var(--sp-5); height:3px; border-radius:2px; background:var(--border); }}
.conf-bar.on {{ background:var(--success); }}
.conf-txt {{ font-size:var(--text-xs); color:var(--ink-4); margin-left:var(--sp-2); }}
.tag-code {{
  font-family:var(--fm); font-weight:700; font-size:var(--text-base);
  color:var(--ink); background:var(--bg-muted);
  padding:var(--sp-1) var(--sp-3); border-radius:var(--radius-sm);
  border:1px solid var(--border); letter-spacing:0.5px;
}}
.tip-btn {{
  width:100%; display:flex; align-items:center; justify-content:space-between;
  padding:var(--sp-3) var(--sp-4); min-height:44px;
  border:1px solid var(--border); border-radius:var(--radius-md);
  background:none; cursor:pointer;
  font-family:var(--fb); font-size:var(--text-base); font-weight:500;
  color:var(--ink-2); transition:all 200ms ease-out; margin-top:var(--sp-3);
}}
.tip-btn:hover {{ border-color:var(--accent); color:var(--accent); background:var(--accent-bg); }}
.tip-content {{ display:none; padding:var(--sp-3) 0 0; }}
.tip-content.open {{ display:block; }}
.tip-step {{
  display:flex; gap:var(--sp-3); padding:var(--sp-2) var(--sp-3);
  background:var(--bg-muted); border-radius:var(--radius-sm);
  margin-bottom:var(--sp-2); font-size:var(--text-base); color:var(--ink-2); line-height:1.55;
}}
.tip-step .tn {{
  width:var(--sp-5); height:var(--sp-5); border-radius:50%;
  background:var(--border); color:var(--ink-3);
  font-size:10px; font-weight:700;
  display:flex; align-items:center; justify-content:center; flex-shrink:0;
}}
.confirm-box {{
  padding:var(--sp-3) var(--sp-4); background:var(--info-bg);
  border:1px solid rgba(37,99,235,0.12); border-radius:var(--radius-md);
  font-size:var(--text-base); color:var(--info); line-height:1.6; margin-top:var(--sp-2);
}}

/* ═══ OFFLINE ═══ */
.off-row {{
  display:flex; align-items:center; gap:var(--sp-3);
  padding:var(--sp-3) var(--sp-4); background:var(--bg);
  border:1px solid var(--border); border-radius:var(--radius-md);
  margin-bottom:var(--sp-2); transition:all 200ms ease-out;
}}
.off-row:last-of-type {{ margin-bottom:0; }}
.off-row:hover {{ border-color:var(--accent); background:var(--accent-bg); }}
.off-ico {{ font-size:var(--text-lg); flex-shrink:0; width:var(--sp-6); text-align:center; }}
.off-info {{ flex:1; min-width:0; }}
.off-lbl {{ font-size:var(--text-xs); color:var(--ink-4); font-weight:500; }}
.off-val {{ font-size:var(--text-base); font-weight:600; color:var(--ink); margin-top:1px; }}
.copy {{
  flex-shrink:0; padding:var(--sp-2) var(--sp-4); min-height:36px;
  border:1px solid var(--border); border-radius:var(--radius-sm);
  background:var(--bg-card); font-size:var(--text-xs); font-weight:600;
  color:var(--ink-3); cursor:pointer; font-family:var(--fb); transition:all 200ms ease-out;
}}
.copy:hover {{ border-color:var(--accent); color:var(--accent); }}
.copy.copied {{ background:var(--success-bg); border-color:var(--success); color:var(--success); }}
.copy-all {{
  display:flex; align-items:center; justify-content:center; gap:var(--sp-2);
  width:100%; padding:var(--sp-3); margin-top:var(--sp-3);
  border:1px solid var(--accent); border-radius:var(--radius-md);
  background:var(--accent-bg); color:var(--accent);
  font-family:var(--fb); font-size:var(--text-sm); font-weight:600;
  cursor:pointer; transition:all 200ms ease-out;
}}
.copy-all:hover {{ background:rgba(146,113,12,0.12); }}
.copy-all.copied {{ background:var(--success-bg); border-color:var(--success); color:var(--success); }}

/* ═══ BON VOYAGE ═══ */
.bon-voyage {{
  text-align:center; padding:var(--sp-6);
  font-family:var(--fb); font-size:var(--text-2xl); font-weight:800;
  color:var(--accent); letter-spacing:-0.02em;
  opacity:0; transition:opacity 0.8s ease;
}}
.bon-voyage.vis {{ opacity:1; }}

/* ═══ FOOTER ═══ */
.footer {{
  text-align:center; padding:var(--sp-12) var(--sp-6) var(--sp-16);
  border-top:1px solid var(--border);
}}
.footer__brand {{
  font-family:var(--fb); font-size:var(--text-2xl); font-weight:900;
  letter-spacing:0.04em; color:var(--accent);
}}
.footer__sub {{
  font-family:var(--fm); font-size:var(--text-xs); letter-spacing:0.2em;
  text-transform:uppercase; color:var(--ink-4); margin-top:var(--sp-2);
}}
.footer__note {{ font-size:var(--text-sm); color:var(--ink-4); font-weight:300; margin-top:var(--sp-4); }}
.footer__id {{ font-family:var(--fm); font-size:var(--text-xs); color:var(--border); margin-top:var(--sp-2); }}

/* ═══ RESPONSIVE (8px grid) ═══ */
@media(max-width:768px) {{
  .section--duo {{ grid-template-columns:1fr; }}
}}
@media(max-width:640px) {{
  .hero__iata {{ font-size:72px!important; }}
  .hero__status {{ gap:var(--sp-5); flex-wrap:wrap; }}
  .anchor-nav-in {{ gap:var(--sp-1); padding:0 var(--sp-3); }}
  .anchor-nav a {{ padding:var(--sp-1) var(--sp-2); font-size:10px; }}
  .section {{ padding:var(--sp-8) var(--sp-4); }}
  .section__title {{ font-size:var(--text-2xl); }}
  .conclusion-grid {{ grid-template-columns:1fr; }}
  .step {{ grid-template-columns:56px 1fr; }}
  .step__n {{ font-size:var(--text-3xl); }}
  .card {{ padding:var(--sp-4); }}
  .card__val {{ font-size:var(--text-3xl); }}
  .verdict {{ flex-direction:column; gap:var(--sp-3); padding:var(--sp-4); }}
}}
@media(prefers-reduced-motion:reduce) {{
  *,*::before,*::after {{ animation-duration:0.01ms!important; animation-iteration-count:1!important; transition-duration:0.01ms!important; }}
  .hero__bg {{ transform:scale(1.05); }}
  .hero__iata--left,.hero__iata--right,.hero__label,.hero__sub,.hero__dot,.hero__dot-label,.hero__st,.hero__scroll {{ opacity:1; transform:none; }}
  .anim {{ opacity:1; transform:none; }}
  .anim .step__n,.anim .fd {{ opacity:1; transform:none; }}
  .divider,.divider--thick {{ transform:scaleX(1); }}
  .bbar__fill {{ width:var(--tw)!important; }}
  .bar-fill {{ transition:none; }}
  .photo-strip__track {{ animation:none; }}
  .delay-badge {{ opacity:1; }}
}}
</style>
</head>
<body>

<!-- SKIP LINK -->
<a href="#main-content" style="position:absolute;left:-9999px;top:auto;width:1px;height:1px;overflow:hidden;z-index:100;padding:12px 24px;background:var(--accent);color:#fff;font-weight:600;font-size:15px;border-radius:var(--radius-md)" onfocus="this.style.cssText='position:fixed;left:16px;top:16px;z-index:100;padding:12px 24px;background:var(--accent);color:#fff;font-weight:600;font-size:15px;border-radius:8px'" onblur="this.style.cssText='position:absolute;left:-9999px'">跳到主要内容</a>

<!-- TOPBAR -->
<div class="topbar" role="banner">
  <div class="topbar-in">
    <div style="display:flex;align-items:center">
      <div class="logo">FLY<em>AI</em></div>
      <span class="topbar-sep"></span>
      <span class="topbar-label">转机指引 · DOH</span>
    </div>
    <div class="topbar-r">
      <span class="topbar-meta">有效至 04/16 10:00</span>
      <button class="btn btn-o" onclick="copyLink()">复制链接</button>
      <button class="btn btn-g" onclick="screenshot()">截图分享</button>
    </div>
  </div>
</div>

<!-- ANCHOR NAV -->
<nav class="anchor-nav" id="anchor-nav" role="navigation" aria-label="卡片导航">
  <div class="anchor-nav-in">
    <a href="#sec-steps">步骤</a>
    <a href="#sec-map">地图</a>
    <a href="#sec-queue">排队</a>
    <a href="#sec-budget">时间</a>
    <a href="#sec-baggage">行李</a>
    <a href="#sec-offline">离线</a>
  </div>
</nav>

<!-- ═══ HERO ═══ -->
<section class="hero">
  <div class="hero__bg"></div>
  <div class="hero__ov"></div>
  <svg id="airplane-svg" viewBox="0 0 800 600">
    <path id="flight-path" d="M 80,420 C 200,380 350,200 400,180 C 450,160 600,200 720,380" fill="none" stroke="none"/>
    <g id="airplane" transform="translate(0,0)">
      <polygon points="0,-8 20,0 0,8 4,0" fill="var(--accent-light)" opacity="0.9"/>
    </g>
  </svg>
  <div class="hero__ct">
    <p class="hero__label">FlyAI Transit Guide</p>
    <div class="hero__route">
      <span class="hero__iata hero__iata--left">PVG</span>
      <div class="hero__route-line">
        <div class="hero__dot"></div>
        <span class="hero__dot-label">DOH</span>
      </div>
      <span class="hero__iata hero__iata--right">LHR</span>
    </div>
    <p class="hero__sub"><span class="mono">QR123</span> 上海浦东 &rarr; 哈马德国际机场 &rarr; 伦敦希思罗 <span class="mono">QR456</span></p>
    <div class="delay-badge"><span class="pulse"></span> QR123 入境航班延误约 20 分钟 · 转机时间已从 3h 调整为 2h40m</div>
    <div class="hero__status">
      <div class="hero__st"><div class="hero__st-val">3h</div><div class="hero__st-lbl">转机时间</div></div>
      <div class="hero__st"><div class="hero__st-val ok">充裕</div><div class="hero__st-lbl">时间压力</div></div>
      <div class="hero__st"><div class="hero__st-val ok">免入境</div><div class="hero__st-lbl">入境要求</div></div>
      <div class="hero__st"><div class="hero__st-val" style="color:var(--accent-light)">直挂</div><div class="hero__st-lbl">行李</div></div>
    </div>
  </div>
  <div class="hero__scroll">Scroll to begin ↓</div>
</section>

<!-- ═══ CARD 1: CONCLUSION ═══ -->
<main id="main-content">
<div style="max-width:880px;margin:0 auto;padding:var(--sp-6) var(--sp-6) 0">
  <div class="conclusion-grid anim">
    <div class="cd">
      <h4>IMMIGRATION</h4>
      <p>DOH 哈马德机场转机无需入境，设有 airside 转机通道</p>
      <div style="margin-top:var(--sp-3)"><span class="badge b-rule">官方规则</span></div>
    </div>
    <div class="cd">
      <h4>VISA</h4>
      <p>中国护照持有人可享 96 小时卡塔尔过境免签</p>
      <ul class="cond"><li>持有效护照</li><li>持已确认的续程机票</li><li>停留不超过 96 小时</li></ul>
      <p class="disc">请以航司柜台/机场官方/出入境管理部门为准</p>
    </div>
  </div>
</div>

<div class="divider--thick anim" style="margin-top:var(--sp-8)"></div>

<!-- ═══ CARD 2: STEP FLOW ═══ -->
<section class="section" id="sec-steps">
  <h2 class="section__title anim">分步指引</h2>
  <p class="section__sub anim">TRANSIT STEPS · C18 到达 → B12 出发</p>
  <div class="timeline">
    <div class="step anim">
      <div class="step__nc"><span class="step__n">01</span><div class="step__line"></div></div>
      <div class="step__ct">
        <h3>下机后跟随 Transfer 指示牌</h3>
        <p>从 C18 号门下机后，跟随头顶蓝色指示牌【Transfer / Connections】方向前行</p>
        <div class="step-sign">Transfer / Connections</div>
        <div class="step-warn">不要误走 Arrivals / Immigration 方向，否则需出境再重新安检</div>
        <div class="step-needs"><span>护照</span><span>后段登机牌</span></div>
        <p class="step__time">~ 5 MIN</p>
        <span class="badge b-rule" style="margin-top:var(--sp-2)">官方规则</span>
      </div>
    </div>
    <div class="step anim">
      <div class="step__nc"><span class="step__n">02</span><div class="step__line"></div></div>
      <div class="step__ct">
        <h3>通过转机安检</h3>
        <p>进入转机专用安检通道，将电子设备、液体取出放入托盘。DOH 安检通常较快，预计 10-15 分钟</p>
        <div class="step-sign">Security / Transfer Security</div>
        <div class="step-warn">记得提前将随身携带的液体（100ml 以内）装入透明袋</div>
        <div class="step-needs"><span>护照</span><span>登机牌</span></div>
        <p class="step__time">~ 15 MIN</p>
        <span class="badge b-exp" style="margin-top:var(--sp-2)">旅客经验</span>
      </div>
    </div>
    <div class="step anim">
      <div class="step__nc"><span class="step__n">03</span><div class="step__line"></div></div>
      <div class="step__ct">
        <h3>前往 B Concourse 候机楼</h3>
        <p>安检后，从 C 区步行或乘坐内部接驳车前往 B 区（约 10 分钟步行）。B12 登机口在 B 区中段</p>
        <div class="step-sign">Concourse B / B Gates</div>
        <div class="step-warn">DOH 免税区较大，容易迷路。建议紧跟头顶指示牌</div>
        <div class="step-needs"><span>登机牌</span></div>
        <p class="step__time">~ 12 MIN</p>
        <span class="badge b-rule" style="margin-top:var(--sp-2)">官方规则</span>
      </div>
    </div>
    <div class="step anim">
      <div class="step__nc"><span class="step__n">04</span><div class="step__line"></div></div>
      <div class="step__ct">
        <h3>抵达 B12 登机口候机</h3>
        <p>到达 B12 登机口后可在座位区等候。建议提前 45 分钟抵达。QR456 预计 14:30 开始登机</p>
        <div class="step-sign">Gate B12</div>
        <div class="step-needs"><span>登机牌</span></div>
        <p class="step__time">~ 5 MIN</p>
        <span class="badge b-rule" style="margin-top:var(--sp-2)">官方规则</span>
      </div>
    </div>
  </div>
  <p class="sc">via 官方规则 + 旅客经验</p>
</section>

<!-- PHOTO STRIP -->
<div class="photo-strip">
  <div class="photo-strip__track">
    <img src="{IMG['departures']}" alt="Departures">
    <img src="{IMG['lounges']}" alt="Lounge">
    <img src="{IMG['shop']}" alt="Shopping">
    <img src="{IMG['dine']}" alt="Dining">
    <img src="{IMG['departures']}" alt="Departures">
    <img src="{IMG['lounges']}" alt="Lounge">
    <img src="{IMG['shop']}" alt="Shopping">
    <img src="{IMG['dine']}" alt="Dining">
  </div>
</div>

<div class="divider anim"></div>

<!-- ═══ CARD 3: MAP ═══ -->
<section class="section" id="sec-map">
  <h2 class="section__title anim">航站楼地图</h2>
  <p class="section__sub anim">TERMINAL MAP · DOH 单航站楼 · 5 Concourse</p>
  <div class="anim">
    <div class="map-wrap">
      <svg class="map-svg" viewBox="0 0 380 300" role="img" aria-label="哈马德国际机场航站楼地图：从 C18 到达经安检至 B12 出发">
        <ellipse cx="175" cy="155" rx="145" ry="112" fill="var(--bg-muted)" stroke="var(--border)" stroke-width="1.5"/>
        <line x1="175" y1="155" x2="90" y2="72" stroke="var(--border)" stroke-width="8" stroke-linecap="round"/>
        <line x1="175" y1="155" x2="250" y2="72" stroke="var(--border)" stroke-width="8" stroke-linecap="round"/>
        <line x1="175" y1="155" x2="315" y2="155" stroke="var(--border)" stroke-width="8" stroke-linecap="round"/>
        <line x1="175" y1="155" x2="255" y2="232" stroke="var(--border)" stroke-width="8" stroke-linecap="round"/>
        <line x1="175" y1="155" x2="85" y2="232" stroke="var(--border)" stroke-width="8" stroke-linecap="round"/>
        <circle cx="175" cy="155" r="16" fill="var(--accent-bg)" stroke="var(--accent)" stroke-width="1.5"/>
        <text x="175" y="159" text-anchor="middle" fill="var(--accent)" font-size="8" font-weight="700" font-family="var(--fm)">SEC</text>
        <path d="M 90 90 L 110 118 L 175 155 L 220 198 L 255 218" fill="none" stroke="var(--accent)" stroke-width="2.5" stroke-linecap="round" stroke-dasharray="6 4" class="transfer-path"/>
        <circle cx="90" cy="72" r="16" fill="var(--info-bg)" stroke="var(--info)" stroke-width="2"/>
        <text x="90" y="76" text-anchor="middle" fill="var(--info)" font-size="12" font-weight="700">C</text>
        <text x="90" y="55" text-anchor="middle" fill="var(--info)" font-size="9" font-weight="600">C18 到达</text>
        <circle cx="250" cy="72" r="16" fill="var(--bg)" stroke="var(--border)" stroke-width="1.5"/>
        <text x="250" y="76" text-anchor="middle" fill="var(--ink-3)" font-size="12" font-weight="700">D</text>
        <circle cx="315" cy="155" r="16" fill="var(--bg)" stroke="var(--border)" stroke-width="1.5"/>
        <text x="315" y="159" text-anchor="middle" fill="var(--ink-3)" font-size="12" font-weight="700">E</text>
        <circle cx="255" cy="232" r="16" fill="var(--success-bg)" stroke="var(--success)" stroke-width="2"/>
        <text x="255" y="236" text-anchor="middle" fill="var(--success)" font-size="12" font-weight="700">B</text>
        <text x="255" y="254" text-anchor="middle" fill="var(--success)" font-size="9" font-weight="600">B12 出发</text>
        <circle cx="85" cy="232" r="16" fill="var(--bg)" stroke="var(--border)" stroke-width="1.5"/>
        <text x="85" y="236" text-anchor="middle" fill="var(--ink-3)" font-size="12" font-weight="700">A</text>
        <text x="175" y="290" text-anchor="middle" fill="var(--ink-4)" font-size="10" font-weight="500">Hamad International Airport · DOH</text>
      </svg>
      <div class="map-legend">
        <span><span class="ldot" style="background:var(--info-bg);border:2px solid var(--info)"></span>到达 (C)</span>
        <span><span class="ldot" style="background:var(--accent-bg);border:2px solid var(--accent)"></span>安检</span>
        <span><span class="ldot" style="background:var(--success-bg);border:2px solid var(--success)"></span>出发 (B)</span>
      </div>
      <div class="map-note">单航站楼 · 无需切换 · 5 Concourse (A–E)</div>
    </div>
  </div>
</section>

<div class="divider anim"></div>

<!-- ═══ CARDS 4+5: QUEUE + BUDGET ═══ -->
<section class="section--duo" id="sec-queue">
  <div class="section__header anim">
    <h2 class="section__title">排队 &amp; 时间</h2>
    <p class="section__sub">QUEUE &amp; TIME BUDGET · 实时排队预估 + 时间分配</p>
  </div>
  <div id="sec-queue-col">
    <div class="cards">
      <div class="card card--queue anim">
        <div class="card__hd">
          <span class="card__lbl">转机安检 Security</span>
          <div><span class="card__val"><span class="fd">1</span><span class="fd">5</span></span><span class="card__unit">min</span></div>
        </div>
        <div class="bbar">
          <div class="bbar__trk"><div class="bbar__fill" style="--tw:50%"></div></div>
          <div class="bbar__labels"><span>畅通 5min</span><span>中等繁忙</span><span>拥挤 30min</span></div>
        </div>
        <div style="margin-top:var(--sp-2)"><span class="badge b-rule">规则</span> <span class="sc" style="display:inline;margin:0">via flightqueue.com</span></div>
      </div>
      <div class="card card--queue anim">
        <div class="card__hd">
          <span class="card__lbl">入境审查 Immigration</span>
          <div><span class="card__val" style="color:var(--success)"><span class="fd">0</span></span><span class="card__unit">min</span></div>
        </div>
        <div style="font-size:var(--text-base);color:var(--ink-2);margin-top:var(--sp-1)">无需入境，转机通道无排队</div>
        <div style="margin-top:var(--sp-2)"><span class="badge b-rule">规则</span></div>
      </div>
    </div>
  </div>
  <div id="sec-budget">
    <div class="card card--budget anim" id="budget-card">
      <div class="card__hd"><span class="card__lbl">时间预算</span><span style="font-family:var(--fm);font-size:var(--text-xs);color:var(--success)">180 min 转机（含延误调整）</span></div>
      <div class="bar-row">
        <div class="bar-head"><span class="bar-lbl">总转机时间</span><span class="bar-val">180 min</span></div>
        <div class="bar-trk"><div class="bar-fill f-ink" data-w="100"></div></div>
      </div>
      <div class="bar-row">
        <div class="bar-head"><span class="bar-lbl">MCT 最短中转 <span class="bar-ref">REF</span></span><span class="bar-val">60 min</span></div>
        <div class="bar-trk"><div class="bar-fill f-info" data-w="33"></div></div>
      </div>
      <div class="bar-row">
        <div class="bar-head"><span class="bar-lbl">实际所需时间</span><span class="bar-val">55 min</span></div>
        <div class="bar-trk"><div class="bar-fill f-accent" data-w="31"></div></div>
      </div>
      <div class="bar-row">
        <div class="bar-head"><span class="bar-lbl">缓冲时间</span><span class="bar-val green">+125 min</span></div>
        <div class="bar-trk"><div class="bar-fill f-success" data-w="69"></div></div>
      </div>
      <p style="font-size:var(--text-sm);color:var(--ink-3);margin-top:var(--sp-4);line-height:1.6;padding-left:var(--sp-4);border-left:2px solid var(--accent-bg)">
        MCT 60 分钟 · 实际需 55 分钟 · 缓冲 125 分钟。充裕的转机时间，可悠闲探索免税店、享用美食或在休息室小憩。
      </p>
      <p class="sc">via dohahamadairport.com + FlyAI 智能计算</p>
    </div>
  </div>
</section>

<div class="divider anim"></div>

<!-- ═══ CARD 6: BAGGAGE ═══ -->
<section class="section" id="sec-baggage">
  <h2 class="section__title anim">行李判断</h2>
  <p class="section__sub anim">BAGGAGE · 直挂状态确认</p>
  <div class="anim">
    <div class="verdict">
      <div class="verdict__ic">OK</div>
      <div>
        <div class="verdict__main">THROUGH CHECK</div>
        <div class="verdict__sub">行李小票终点为 LHR（最终目的地），同航司 QR 联程票，行李将自动直挂</div>
      </div>
    </div>
    <div class="conf">
      <div class="conf-bar on"></div><div class="conf-bar"></div><div class="conf-bar"></div>
      <span class="conf-txt">判断等级 1 · 规则确认（高可信度）</span>
    </div>
    <div style="display:flex;align-items:center;gap:var(--sp-2);margin:var(--sp-3) 0">
      <span style="font-size:var(--text-base);color:var(--ink-3)">行李小票终点</span>
      <span class="tag-code">LHR</span>
      <span style="font-size:var(--text-sm);color:var(--ink-4)">· 非联运 · 非代码共享</span>
    </div>
    <button class="tip-btn" onclick="toggleTip()">
      <span>如何确认行李小票？</span>
      <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" id="tip-arrow"><path d="M19 9l-7 7-7-7"/></svg>
    </button>
    <div class="tip-content" id="tip-content">
      <div class="tip-step"><span class="tn">1</span>找到托运行李时收到的行李小票（贴在登机牌背面或单独条形码纸）</div>
      <div class="tip-step"><span class="tn">2</span>查看小票上的三字码序列（如 PVG → DOH → LHR）</div>
      <div class="tip-step"><span class="tn">3</span>若最后一个三字码是最终目的地 LHR → 行李直挂确认</div>
      <div class="tip-step"><span class="tn">4</span>若三字码止于 DOH → 需在中转行李转盘取回再托运</div>
      <div class="confirm-box"><strong>具体操作：</strong>查看行李小票上最后一个三字码是否为 LHR；若为 DOH 则需在转机行李转盘取出再托运</div>
    </div>
    <p class="sc">via 卡塔尔航空联程行李政策 · <span class="badge b-rule" style="display:inline-flex;vertical-align:middle">规则</span></p>
  </div>
</section>

<div class="divider anim"></div>

<!-- ═══ CARD 7: OFFLINE ═══ -->
<section class="section section--compact" id="sec-offline">
  <h2 class="section__title anim">离线信息</h2>
  <p class="section__sub anim">OFFLINE PACK · 关键联系方式 · 截图备用</p>
  <div class="anim">
    <div class="off-row">
      <div class="off-ico">&#9742;</div>
      <div class="off-info"><div class="off-lbl">Qatar Airways 客服热线</div><div class="off-val">+974 4023 0000</div></div>
      <button class="copy" onclick="copyText(this,'+974 4023 0000')">复制</button>
    </div>
    <div class="off-row">
      <div class="off-ico">&#9881;</div>
      <div class="off-info"><div class="off-lbl">机场问讯台</div><div class="off-val">到达厅问讯台 / 转机安检旁服务台</div></div>
      <button class="copy" onclick="copyText(this,'到达厅问讯台 / 转机安检旁服务台')">复制</button>
    </div>
    <div class="off-row">
      <div class="off-ico">&#9951;</div>
      <div class="off-info"><div class="off-lbl">免费 Wi-Fi</div><div class="off-val">HIA Free WiFi（无需密码，全航站楼覆盖）</div></div>
      <button class="copy" onclick="copyText(this,'HIA Free WiFi')">复制</button>
    </div>
    <button class="copy-all" onclick="copyAll()">一键复制全部离线信息</button>
    <div style="text-align:center;margin-top:var(--sp-4);padding-top:var(--sp-3);border-top:1px dashed var(--border);font-size:var(--text-xs);color:var(--ink-4)">建议截图保存 · 离线可用</div>
  </div>
</section>

<!-- BON VOYAGE -->
<div class="bon-voyage anim" id="bon-voyage">祝旅途愉快，一路顺风</div>

<div class="divider--thick anim"></div>
</main>

<!-- FOOTER -->
<footer class="footer anim" role="contentinfo">
  <div class="footer__brand">FLYAI TRANSIT</div>
  <div class="footer__sub">Your journey, intelligently guided</div>
  <p class="footer__note">智能中转指南 · 为中国旅客定制 · 仅供参考，请以机场及航司官方为准</p>
  <p class="footer__id">Plan ID: doh-demo · Expires: 2026-04-16T10:00:00Z</p>
</footer>

<script src="https://cdnjs.cloudflare.com/ajax/libs/gsap/3.12.5/gsap.min.js"></script>
<script src="https://cdnjs.cloudflare.com/ajax/libs/gsap/3.12.5/MotionPathPlugin.min.js"></script>
<script src="https://cdnjs.cloudflare.com/ajax/libs/gsap/3.12.5/ScrollTrigger.min.js"></script>
<script>
(function(){{
  'use strict';
  var rm = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  // Scroll reveal
  var io = new IntersectionObserver(function(es){{
    es.forEach(function(e){{
      if(e.isIntersecting){{ e.target.classList.add('anim-vis'); io.unobserve(e.target); }}
    }});
  }}, {{threshold:0.12, rootMargin:'0px 0px -30px 0px'}});
  document.querySelectorAll('.anim,.divider,.divider--thick').forEach(function(el){{
    if(rm){{ el.classList.add('anim-vis'); }} else {{ io.observe(el); }}
  }});

  // Budget bars
  if(!rm){{
    var bio = new IntersectionObserver(function(es){{
      es.forEach(function(e){{
        if(e.isIntersecting){{
          setTimeout(function(){{
            e.target.querySelectorAll('.bar-fill').forEach(function(b,i){{
              setTimeout(function(){{ b.style.width = b.getAttribute('data-w')+'%'; }}, i*100);
            }});
          }}, 200);
          bio.unobserve(e.target);
        }}
      }});
    }}, {{threshold:0.2}});
    var bc = document.getElementById('budget-card');
    if(bc) bio.observe(bc);
  }} else {{
    document.querySelectorAll('.bar-fill').forEach(function(b){{ b.style.width = b.getAttribute('data-w')+'%'; }});
  }}

  // SVG path draw
  var path = document.querySelector('.transfer-path');
  if(path && !rm){{
    var len = path.getTotalLength();
    path.style.strokeDasharray = len;
    path.style.strokeDashoffset = len;
    var pio = new IntersectionObserver(function(es){{
      es.forEach(function(e){{
        if(e.isIntersecting){{
          path.style.transition = 'stroke-dashoffset 1.5s cubic-bezier(0.22,1,0.36,1)';
          path.style.strokeDashoffset = '0';
          pio.unobserve(e.target);
        }}
      }});
    }}, {{threshold:0.3}});
    pio.observe(path.closest('.section') || path.parentElement);
  }} else if(path){{
    path.style.strokeDasharray = 'none';
    path.style.strokeDashoffset = '0';
  }}

  // GSAP MotionPath airplane
  if(!rm && typeof gsap !== 'undefined'){{
    gsap.registerPlugin(MotionPathPlugin, ScrollTrigger);
    var airplane = document.getElementById('airplane');
    if(airplane){{
      gsap.set(airplane, {{ opacity:0 }});
      gsap.to(airplane, {{
        opacity:0.9, duration:0.3, delay:2.2,
        onComplete: function(){{
          gsap.to(airplane, {{
            duration:3,
            ease:'power1.inOut',
            motionPath:{{
              path:'#flight-path',
              align:'#flight-path',
              autoRotate:true,
              alignOrigin:[0.5,0.5]
            }}
          }});
        }}
      }});
    }}
  }}

  // Anchor nav visibility
  var anav = document.getElementById('anchor-nav');
  if(anav){{
    var heroEl = document.querySelector('.hero');
    var navObs = new IntersectionObserver(function(es){{
      anav.style.display = es[0].isIntersecting ? 'none' : 'block';
    }}, {{threshold:0.1}});
    if(heroEl) navObs.observe(heroEl);
  }}

  // Bon voyage
  var bv = document.getElementById('bon-voyage');
  if(bv && !rm){{
    var bvObs = new IntersectionObserver(function(es){{
      if(es[0].isIntersecting){{ bv.classList.add('vis'); bvObs.unobserve(bv); }}
    }}, {{threshold:0.5}});
    bvObs.observe(bv);
  }} else if(bv){{ bv.classList.add('vis'); }}

  // Image fallback
  document.querySelectorAll('.photo-strip__track img').forEach(function(img){{
    img.onerror = function(){{
      var fb = document.createElement('div');
      fb.style.cssText = 'width:50vw;min-width:360px;height:160px;display:flex;align-items:center;justify-content:center;background:var(--bg-muted);color:var(--ink-4);font-family:var(--fm);font-size:11px;letter-spacing:0.1em';
      fb.textContent = 'Hamad International Airport';
      img.parentNode.replaceChild(fb, img);
    }};
  }});
}})();

function toggleTip(){{
  var c=document.getElementById('tip-content'), a=document.getElementById('tip-arrow');
  c.classList.toggle('open');
  a.style.transform = c.classList.contains('open') ? 'rotate(180deg)' : 'rotate(0)';
}}
function copyText(btn,text){{
  navigator.clipboard.writeText(text).catch(function(){{
    var t=document.createElement('textarea');t.value=text;document.body.appendChild(t);t.select();document.execCommand('copy');document.body.removeChild(t);
  }});
  btn.textContent='已复制'; btn.classList.add('copied');
  setTimeout(function(){{ btn.textContent='复制'; btn.classList.remove('copied'); }}, 2000);
}}
function copyAll(){{
  var all='=== FlyAI Transit 离线信息 ===\\n\\n';
  all+='Qatar Airways 客服: +974 4023 0000\\n';
  all+='机场问讯台: 到达厅问讯台 / 转机安检旁服务台\\n';
  all+='WiFi: HIA Free WiFi（无需密码）\\n';
  all+='\\nPlan: https://transit.fly.ai/plan/doh-demo';
  var btn=document.querySelector('.copy-all');
  navigator.clipboard.writeText(all).catch(function(){{
    var t=document.createElement('textarea');t.value=all;document.body.appendChild(t);t.select();document.execCommand('copy');document.body.removeChild(t);
  }});
  btn.textContent='已复制全部信息'; btn.classList.add('copied');
  setTimeout(function(){{ btn.textContent='一键复制全部离线信息'; btn.classList.remove('copied'); }}, 2500);
}}
function copyLink(){{ copyText(document.querySelector('.btn-o'),'https://transit.fly.ai/plan/doh-demo'); }}
function screenshot(){{ alert('截图功能需要 html2canvas 库（在 Next.js 项目中已集成）'); }}
</script>
</body>
</html>'''

# ═══ WRITE FILES ═══
out_a = os.path.join(SCRIPT_DIR, 'visual-v2-imp-a.html')
out_b = os.path.join(SCRIPT_DIR, 'visual-v2-imp-b.html')

with open(out_a, 'w', encoding='utf-8') as f:
    f.write(HTML_A)
print(f'[OK] {out_a} ({os.path.getsize(out_a):,} bytes)')

with open(out_b, 'w', encoding='utf-8') as f:
    f.write(HTML_B)
print(f'[OK] {out_b} ({os.path.getsize(out_b):,} bytes)')
