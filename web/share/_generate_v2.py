#!/usr/bin/env python3
"""Generate visual-v2-uiux-a.html and visual-v2-uiux-b.html with inline base64 images."""

import json, os, sys

DIR = os.path.dirname(os.path.abspath(__file__))

with open(os.path.join(DIR, 'public/images/image-manifest.json')) as f:
    IMAGES = json.load(f)

with open(os.path.join(DIR, 'mocks/plan_doh.json')) as f:
    PLAN = json.load(f)

IMG = lambda k: IMAGES.get(k, '')

# ═══════════════════════════════════════════════════════════════════
# Common HTML fragments
# ═══════════════════════════════════════════════════════════════════

SVG_MAP = '''<svg style="width:100%;max-width:400px;" viewBox="0 0 380 300" role="img" aria-label="哈马德国际机场航站楼地图：从 C18 到达经安检至 B12 出发">
  <ellipse cx="175" cy="155" rx="145" ry="112" fill="{bg_warm}" stroke="{div_color}" stroke-width="1.5"/>
  <line x1="175" y1="155" x2="90" y2="72" stroke="{div_color}" stroke-width="8" stroke-linecap="round"/>
  <line x1="175" y1="155" x2="250" y2="72" stroke="{div_color}" stroke-width="8" stroke-linecap="round"/>
  <line x1="175" y1="155" x2="315" y2="155" stroke="{div_color}" stroke-width="8" stroke-linecap="round"/>
  <line x1="175" y1="155" x2="255" y2="232" stroke="{div_color}" stroke-width="8" stroke-linecap="round"/>
  <line x1="175" y1="155" x2="85" y2="232" stroke="{div_color}" stroke-width="8" stroke-linecap="round"/>
  <circle cx="175" cy="155" r="16" fill="{accent_pale}" stroke="{accent}" stroke-width="1.5"/>
  <text x="175" y="159" text-anchor="middle" fill="{accent}" font-size="8" font-weight="700" style="font-family:monospace">SEC</text>
  <path d="M 90 90 L 110 118 L 175 155 L 220 198 L 255 218" fill="none" stroke="{accent}" stroke-width="2.5" stroke-linecap="round" stroke-dasharray="6 4" class="transfer-path"/>
  <circle cx="90" cy="72" r="16" fill="#E8F0FA" stroke="#3D6494" stroke-width="2"/>
  <text x="90" y="76" text-anchor="middle" fill="#1D4ED8" font-size="12" font-weight="700">C</text>
  <text x="90" y="55" text-anchor="middle" fill="#3D6494" font-size="9" font-weight="600">C18 到达</text>
  <circle cx="250" cy="72" r="16" fill="{bg}" stroke="{div_color}" stroke-width="1.5"/>
  <text x="250" y="76" text-anchor="middle" fill="{ink3}" font-size="12" font-weight="700">D</text>
  <circle cx="315" cy="155" r="16" fill="{bg}" stroke="{div_color}" stroke-width="1.5"/>
  <text x="315" y="159" text-anchor="middle" fill="{ink3}" font-size="12" font-weight="700">E</text>
  <circle cx="255" cy="232" r="16" fill="{sage_bg}" stroke="{sage}" stroke-width="2"/>
  <text x="255" y="236" text-anchor="middle" fill="{sage}" font-size="12" font-weight="700">B</text>
  <text x="255" y="254" text-anchor="middle" fill="{sage}" font-size="9" font-weight="600">B12 出发</text>
  <circle cx="85" cy="232" r="16" fill="{bg}" stroke="{div_color}" stroke-width="1.5"/>
  <text x="85" y="236" text-anchor="middle" fill="{ink3}" font-size="12" font-weight="700">A</text>
  <text x="175" y="290" text-anchor="middle" fill="{ink4}" font-size="10" font-weight="500">Hamad International Airport · DOH</text>
</svg>'''

# SVG Icons (no emojis)
IC_SEARCH = '<svg width="16" height="16" fill="none" stroke="currentColor" stroke-width="2" viewBox="0 0 24 24"><circle cx="11" cy="11" r="8"/><path d="m21 21-4.35-4.35"/></svg>'
IC_PASSPORT = '<svg width="16" height="16" fill="none" stroke="currentColor" stroke-width="2" viewBox="0 0 24 24"><rect x="3" y="2" width="18" height="20" rx="2"/><circle cx="12" cy="10" r="3"/><path d="M7 18c0-2 2.5-3 5-3s5 1 5 3"/></svg>'
IC_PHONE = '<svg width="16" height="16" fill="none" stroke="currentColor" stroke-width="2" viewBox="0 0 24 24"><path d="M22 16.92v3a2 2 0 0 1-2.18 2 19.79 19.79 0 0 1-8.63-3.07 19.5 19.5 0 0 1-6-6 19.79 19.79 0 0 1-3.07-8.67A2 2 0 0 1 4.11 2h3a2 2 0 0 1 2 1.72c.127.96.361 1.903.7 2.81a2 2 0 0 1-.45 2.11L8.09 9.91a16 16 0 0 0 6 6l1.27-1.27a2 2 0 0 1 2.11-.45c.907.339 1.85.573 2.81.7A2 2 0 0 1 22 16.92z"/></svg>'
IC_INFO = '<svg width="16" height="16" fill="none" stroke="currentColor" stroke-width="2" viewBox="0 0 24 24"><circle cx="12" cy="12" r="10"/><path d="M12 16v-4M12 8h.01"/></svg>'
IC_WIFI = '<svg width="16" height="16" fill="none" stroke="currentColor" stroke-width="2" viewBox="0 0 24 24"><path d="M5 12.55a11 11 0 0 1 14.08 0M1.42 9a16 16 0 0 1 21.16 0M8.53 16.11a6 6 0 0 1 6.95 0M12 20h.01"/></svg>'
IC_COPY = '<svg width="14" height="14" fill="none" stroke="currentColor" stroke-width="2" viewBox="0 0 24 24"><rect x="9" y="9" width="13" height="13" rx="2"/><path d="M5 15H4a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h9a2 2 0 0 1 2 2v1"/></svg>'
IC_CHECK = '<svg width="16" height="16" fill="none" stroke="currentColor" stroke-width="2.5" viewBox="0 0 24 24"><path d="M20 6 9 17l-5-5"/></svg>'
IC_LUGGAGE = '<svg width="16" height="16" fill="none" stroke="currentColor" stroke-width="2" viewBox="0 0 24 24"><rect x="4" y="7" width="16" height="13" rx="2"/><path d="M9 7V5a2 2 0 0 1 2-2h2a2 2 0 0 1 2 2v2"/><circle cx="8" cy="22" r="1"/><circle cx="16" cy="22" r="1"/></svg>'
IC_PLANE = '<svg width="16" height="16" fill="none" stroke="currentColor" stroke-width="2" viewBox="0 0 24 24"><path d="M17.8 19.2 16 11l3.5-3.5C21 6 21.5 4 21 3c-1-.5-3 0-4.5 1.5L13 8 4.8 6.2c-.5-.1-.9.1-1.1.5l-.3.5c-.2.5-.1 1 .3 1.3L9 12l-2 3H4l-1 1 3 2 2 3 1-1v-3l3-2 3.5 5.3c.3.4.8.5 1.3.3l.5-.2c.4-.3.6-.7.5-1.2z"/></svg>'
IC_CLOCK = '<svg width="14" height="14" fill="none" stroke="currentColor" stroke-width="2" viewBox="0 0 24 24"><circle cx="12" cy="12" r="10"/><path d="M12 6v6l4 2"/></svg>'
IC_ALERT = '<svg width="14" height="14" fill="none" stroke="currentColor" stroke-width="2" viewBox="0 0 24 24"><path d="m21.73 18-8-14a2 2 0 0 0-3.48 0l-8 14A2 2 0 0 0 4 21h16a2 2 0 0 0 1.73-3Z"/><path d="M12 9v4M12 17h.01"/></svg>'
IC_SIGN = '<svg width="14" height="14" fill="none" stroke="currentColor" stroke-width="2" viewBox="0 0 24 24"><path d="M15 3h6v6M9 21H3v-6M21 3l-7 7M3 21l7-7"/></svg>'
IC_MAP = '<svg width="16" height="16" fill="none" stroke="currentColor" stroke-width="2" viewBox="0 0 24 24"><polygon points="1 6 1 22 8 18 16 22 23 18 23 2 16 6 8 2 1 6"/><line x1="8" y1="2" x2="8" y2="18"/><line x1="16" y1="6" x2="16" y2="22"/></svg>'
IC_CHAT = '<svg width="16" height="16" fill="none" stroke="currentColor" stroke-width="2" viewBox="0 0 24 24"><path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"/></svg>'
IC_COMPASS = '<svg width="16" height="16" fill="none" stroke="currentColor" stroke-width="2" viewBox="0 0 24 24"><circle cx="12" cy="12" r="10"/><polygon points="16.24 7.76 14.12 14.12 7.76 16.24 9.88 9.88 16.24 7.76"/></svg>'
IC_CAMERA = '<svg width="16" height="16" fill="none" stroke="currentColor" stroke-width="2" viewBox="0 0 24 24"><path d="M23 19a2 2 0 0 1-2 2H3a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2h4l2-3h6l2 3h4a2 2 0 0 1 2 2z"/><circle cx="12" cy="13" r="4"/></svg>'
IC_DOWN = '<svg width="12" height="12" fill="none" stroke="currentColor" stroke-width="2.5" viewBox="0 0 24 24"><path d="M19 9l-7 7-7-7"/></svg>'
IC_SHIELD = '<svg width="16" height="16" fill="none" stroke="currentColor" stroke-width="2" viewBox="0 0 24 24"><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/></svg>'

# Communication phrases for DOH transit (4 scenarios)
COMM_SCENES = [
    {
        "title": "转机安检时",
        "title_en": "AT TRANSFER SECURITY",
        "icon": IC_SHIELD,
        "phrases": [
            {"zh": "你好，我是转机旅客", "en": "Hello, I am a transit passenger"},
            {"zh": "我要去 B12 登机口", "en": "I need to go to Gate B12"},
            {"zh": "请问转机通道怎么走？", "en": "Where is the transfer channel?"},
        ]
    },
    {
        "title": "寻找登机口",
        "title_en": "FINDING YOUR GATE",
        "icon": IC_COMPASS,
        "phrases": [
            {"zh": "请问 B 候机楼怎么走？", "en": "How do I get to Concourse B?"},
            {"zh": "B12 登机口在哪里？", "en": "Where is Gate B12?"},
            {"zh": "有接驳车吗？", "en": "Is there a shuttle train?"},
        ]
    },
    {
        "title": "登机口柜台",
        "title_en": "AT THE GATE COUNTER",
        "icon": IC_CHAT,
        "phrases": [
            {"zh": "请帮我确认座位", "en": "Can you confirm my seat?"},
            {"zh": "航班还是准点吗？", "en": "Is the flight still on time?"},
            {"zh": "什么时候开始登机？", "en": "When does boarding start?"},
        ]
    },
    {
        "title": "需要帮助时",
        "title_en": "ASKING FOR HELP",
        "icon": IC_INFO,
        "phrases": [
            {"zh": "我的航班是 QR456 去伦敦", "en": "My flight is QR456 to London"},
            {"zh": "我需要找服务台", "en": "I need to find the information desk"},
            {"zh": "请问哪里有充电的地方？", "en": "Where can I charge my phone?"},
        ]
    }
]

# DOH attractions data
ATTRACTIONS = [
    {"name": "瓦其夫集市", "name_en": "Souq Waqif", "desc": "多哈最古老的传统市场，可以品尝当地美食、购买香料和手工艺品", "img": "souq_waqif", "source": "dohahamadairport.com"},
    {"name": "伊斯兰艺术博物馆", "name_en": "MIA Museum", "desc": "贝聿铭设计的地标建筑，收藏来自三大洲的伊斯兰艺术珍品", "img": "mia_museum", "source": "mia.org.qa"},
    {"name": "珍珠岛", "name_en": "The Pearl-Qatar", "desc": "人工岛屿上的高端购物和餐饮区，地中海风格建筑", "img": "pearl_qatar", "source": "thepearlqatar.com"},
    {"name": "滨海大道", "name_en": "Corniche", "desc": "7 公里海滨步道，欣赏多哈天际线全景的最佳地点", "img": "corniche", "source": "visitqatar.qa"},
    {"name": "卡塔尔国家博物馆", "name_en": "NMoQ", "desc": "让·努维尔设计的沙漠玫瑰造型建筑，讲述卡塔尔历史", "img": "national_museum", "source": "nmoq.org.qa"},
]

# Filmstrip images
FILMSTRIP_KEYS = ['arrivals', 'departures', 'lounges', 'shop', 'dine', 'relax', 'discover', 'services', 'hotel']
FILMSTRIP_LABELS = ['Arrivals', 'Departures', 'Al Mourjan Lounge', 'Duty Free', 'Dining', 'Relaxation', 'Discover', 'Services', 'Transit Hotel']


# ═══════════════════════════════════════════════════════════════════
# VERSION A: Professional Rational
# ═══════════════════════════════════════════════════════════════════

def generate_a():
    filmstrip_html = ''
    for i in range(2):  # duplicate for infinite scroll
        for k, lab in zip(FILMSTRIP_KEYS, FILMSTRIP_LABELS):
            filmstrip_html += f'<img src="{IMG(k)}" alt="{lab}" loading="lazy">'

    attractions_html = ''
    for a in ATTRACTIONS:
        attractions_html += f'''
        <div class="attract-card">
          <img src="{IMG(a['img'])}" alt="{a['name_en']}" loading="lazy">
          <div class="attract-info">
            <h4>{a['name']}<span class="attract-en">{a['name_en']}</span></h4>
            <p>{a['desc']}</p>
            <span class="attract-src">via {a['source']}</span>
          </div>
        </div>'''

    comm_html = ''
    for sc in COMM_SCENES:
        phrases_rows = ''
        for p in sc['phrases']:
            phrases_rows += f'''
              <div class="phrase-row">
                <span class="phrase-zh">{p['zh']}</span>
                <span class="phrase-en">{p['en']}</span>
              </div>'''
        comm_html += f'''
        <div class="comm-card">
          <div class="comm-hd">{sc['icon']}<span class="comm-title">{sc['title']}</span><span class="comm-sub">{sc['title_en']}</span></div>
          {phrases_rows}
        </div>'''

    steps_html = ''
    for s in PLAN['steps']:
        needs_html = ''.join(f'<span class="need-tag">{n}</span>' for n in s.get('needs', []))
        sign_html = f'<div class="step-sign">{IC_SIGN} {s["follow_signs"]}</div>' if s.get('follow_signs') else ''
        mistake_html = f'<div class="step-warn">{IC_ALERT} {s["common_mistake"]}</div>' if s.get('common_mistake') else ''
        src = s.get('source_type', 'rule')
        badge_cls = 'b-rule' if src == 'rule' else 'b-exp' if src == 'experience' else 'b-unk'
        badge_txt = '规则' if src == 'rule' else '经验' if src == 'experience' else '未知'
        line = '<div class="step-vline"></div>' if s['step_number'] < len(PLAN['steps']) else ''
        steps_html += f'''
    <div class="step-item" data-anim>
      <div class="step-num-col">
        <span class="step-num">{s['step_number']:02d}</span>
        {line}
      </div>
      <div class="step-body">
        <h3 class="step-title">{s['title']}</h3>
        <p class="step-desc">{s['description']}</p>
        {sign_html}
        {mistake_html}
        <div class="step-needs">{needs_html}</div>
        <div class="step-meta">
          <span class="step-time">{IC_CLOCK} {s['estimated_minutes']} MIN</span>
          <span class="badge {badge_cls}">{badge_txt}</span>
        </div>
      </div>
    </div>'''

    map_svg = SVG_MAP.format(
        bg_warm='#EEF2F7', div_color='#CBD5E1', accent='#1E40AF', accent_pale='#DBEAFE',
        bg='#F5F7FA', ink3='#6B7280', ink4='#9CA3AF', sage_bg='rgba(34,197,94,0.08)', sage='#16A34A'
    )

    html = f'''<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>PVG → DOH → LHR 转机指引 — FlyAI Transit</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Bebas+Neue&family=Inter:wght@300;400;500;600;700&family=JetBrains+Mono:wght@400;500;600;700&display=swap" rel="stylesheet">
<script src="https://cdnjs.cloudflare.com/ajax/libs/gsap/3.12.5/gsap.min.js"></script>
<script src="https://cdnjs.cloudflare.com/ajax/libs/gsap/3.12.5/ScrollTrigger.min.js"></script>
<style>
/* ══════════════════════════════════════════════════════════════
   VERSION A — PROFESSIONAL RATIONAL
   信息架构极致清晰 · 设计系统一致性 · 专业理性
   ══════════════════════════════════════════════════════════════ */
*,*::before,*::after{{margin:0;padding:0;box-sizing:border-box}}
:focus-visible{{outline:2px solid #1E40AF;outline-offset:2px}}
:root{{
  --bg:#F5F7FA;--bg-card:#FFFFFF;--bg-warm:#EEF2F7;--bg-dark:#0F1729;
  --ink:#0F1729;--ink-2:#374151;--ink-3:#6B7280;--ink-4:#9CA3AF;
  --blue:#1E40AF;--blue-l:#3B82F6;--blue-pale:#DBEAFE;--blue-dim:rgba(30,64,175,0.08);
  --amber:#D97706;--amber-bg:rgba(217,119,6,0.08);
  --sage:#16A34A;--sage-bg:rgba(22,163,74,0.08);
  --sky:#3D6494;
  --div:#E5E7EB;--div-s:#F3F4F6;
  --fd:'Bebas Neue','Arial Black',sans-serif;
  --fb:'Inter','Helvetica Neue','PingFang SC',sans-serif;
  --fm:'JetBrains Mono','Courier New',monospace;
  --ts-xs:10px;--ts-sm:12px;--ts-base:14px;--ts-md:16px;
  --ts-lg:20px;--ts-xl:28px;--ts-2xl:44px;
  --r:4px;--r-lg:8px;
}}

html{{scroll-behavior:smooth}}
body{{background:var(--bg);color:var(--ink);font-family:var(--fb);font-weight:400;font-size:var(--ts-base);line-height:1.65;-webkit-font-smoothing:antialiased;overflow-x:hidden}}

/* ══ Topbar ══ */
.topbar{{position:sticky;top:0;z-index:50;background:rgba(245,247,250,0.92);backdrop-filter:blur(20px) saturate(1.8);border-bottom:1px solid var(--div);height:52px}}
.topbar-in{{max-width:860px;margin:0 auto;padding:0 24px;height:100%;display:flex;align-items:center;justify-content:space-between}}
.logo{{font-family:var(--fd);font-size:22px;color:var(--ink);letter-spacing:0.06em}}
.logo em{{font-style:normal;color:var(--blue)}}
.topbar-r{{display:flex;align-items:center;gap:8px}}
.topbar-meta{{font-family:var(--fm);font-size:var(--ts-xs);color:var(--ink-4)}}
.btn{{display:inline-flex;align-items:center;gap:5px;padding:8px 14px;border-radius:var(--r);font-family:var(--fb);font-size:var(--ts-sm);font-weight:600;min-height:36px;cursor:pointer;border:none;transition:all 0.15s}}
.btn-o{{background:var(--bg-card);border:1px solid var(--div);color:var(--ink-3)}}
.btn-o:hover{{border-color:var(--blue);color:var(--blue)}}
.btn-p{{background:var(--blue);color:white;box-shadow:0 2px 8px rgba(30,64,175,0.2)}}
.btn-p:hover{{background:var(--blue-l);transform:translateY(-1px)}}

/* ══ Hero ══ */
.hero{{position:relative;width:100%;min-height:520px;display:flex;flex-direction:column;justify-content:center;align-items:center;overflow:hidden;color:white;padding:80px 24px 60px}}
.hero-bg{{position:absolute;inset:0;background-size:cover;background-position:center;filter:brightness(0.22) saturate(0.6) contrast(1.1)}}
.hero-overlay{{position:absolute;inset:0;background:linear-gradient(180deg,rgba(15,23,41,0.5) 0%,rgba(15,23,41,0.2) 50%,rgba(15,23,41,0.6) 80%,var(--bg) 100%)}}
.hero-content{{position:relative;z-index:2;text-align:center;max-width:640px}}
.hero-label{{font-family:var(--fm);font-size:var(--ts-sm);font-weight:500;letter-spacing:0.3em;text-transform:uppercase;color:var(--blue-l);margin-bottom:28px}}
.hero-route{{display:flex;align-items:center;justify-content:center;margin-bottom:16px}}
.hero-iata{{font-family:var(--fd);font-size:80px;letter-spacing:-0.02em;line-height:1;color:white}}
@media(min-width:768px){{.hero-iata{{font-size:120px}}}}
.hero-line-wrap{{display:flex;flex-direction:column;align-items:center;padding:0 20px;position:relative}}
.hero-line{{height:2px;width:0;background:linear-gradient(90deg,rgba(59,130,246,0.3),var(--blue-l),rgba(59,130,246,0.3));box-shadow:0 0 12px rgba(59,130,246,0.4)}}
.hero-dot{{width:10px;height:10px;border-radius:50%;background:var(--blue-l);margin-top:-6px;box-shadow:0 0 16px rgba(59,130,246,0.5)}}
.hero-via{{font-family:var(--fd);font-size:var(--ts-lg);color:var(--blue-l);margin-top:4px;letter-spacing:0.08em}}
.hero-sub{{font-size:var(--ts-md);font-weight:300;color:rgba(255,255,255,0.5);margin-bottom:8px}}
.hero-sub .mono{{font-family:var(--fm);font-size:12px;letter-spacing:0.5px}}
.hero-delay{{display:inline-flex;align-items:center;gap:6px;padding:5px 12px;border-radius:var(--r);color:#F87171;font-family:var(--fm);font-size:var(--ts-sm);font-weight:600;letter-spacing:0.05em;background:rgba(220,38,38,0.12);border:1px solid rgba(220,38,38,0.25);margin-bottom:20px}}
.hero-delay-dot{{width:6px;height:6px;border-radius:50%;background:#F87171;animation:pulse 1.5s ease-in-out infinite}}
@keyframes pulse{{0%,100%{{opacity:1}}50%{{opacity:0.4}}}}
.hero-stats{{display:flex;gap:32px;justify-content:center;flex-wrap:wrap}}
.hero-stat{{text-align:center}}
.hero-stat-val{{font-family:var(--fm);font-size:var(--ts-lg);font-weight:700}}
.hero-stat-val.green{{color:#6EE7A0}}.hero-stat-val.blue{{color:var(--blue-l)}}.hero-stat-val.amber{{color:#FCD34D}}
.hero-stat-lbl{{font-size:var(--ts-xs);font-weight:500;color:rgba(255,255,255,0.35);text-transform:uppercase;letter-spacing:0.12em;margin-top:3px}}

/* ══ Section ══ */
.section{{max-width:860px;margin:0 auto;padding:48px 24px}}
.section.compact{{padding:32px 24px}}
.section-hd{{margin-bottom:32px}}
.section-title{{font-family:var(--fd);font-size:var(--ts-2xl);letter-spacing:0.04em;line-height:1;color:var(--ink);text-align:left}}
.section-sub{{font-family:var(--fm);font-size:var(--ts-xs);letter-spacing:0.12em;text-transform:uppercase;color:var(--ink-4);margin-top:6px;text-align:left}}

/* ══ Divider ══ */
.divider{{max-width:860px;margin:0 auto;height:1px;background:linear-gradient(90deg,transparent,var(--blue),transparent)}}
.divider.thick{{height:2px;background:linear-gradient(90deg,transparent 5%,var(--blue) 30%,var(--blue) 70%,transparent 95%)}}

/* ══ Badge ══ */
.badge{{display:inline-flex;align-items:center;gap:4px;padding:2px 10px;border-radius:var(--r);font-family:var(--fm);font-size:var(--ts-xs);font-weight:500;letter-spacing:0.08em}}
.badge::before{{content:'';width:5px;height:5px;border-radius:50%;flex-shrink:0}}
.b-rule{{background:var(--sage-bg);color:var(--sage)}}.b-rule::before{{background:var(--sage)}}
.b-exp{{background:var(--amber-bg);color:var(--amber)}}.b-exp::before{{background:var(--amber)}}
.b-unk{{background:var(--div-s);color:var(--ink-4)}}.b-unk::before{{background:var(--ink-4)}}

/* ══ Conclusion ══ */
.concl-grid{{display:grid;grid-template-columns:1fr 1fr;gap:16px}}
.concl-card{{background:var(--bg-card);padding:20px;border-bottom:2px solid var(--blue);border-radius:var(--r);box-shadow:0 1px 3px rgba(0,0,0,0.04)}}
.concl-card h4{{font-family:var(--fm);font-size:var(--ts-sm);font-weight:700;letter-spacing:0.12em;text-transform:uppercase;color:var(--blue);margin-bottom:8px}}
.concl-card p{{font-size:var(--ts-base);color:var(--ink-2);line-height:1.65}}
.concl-card ul{{margin:8px 0 0 16px;font-size:var(--ts-base);color:var(--ink-3);line-height:1.65}}
.concl-card .disc{{font-size:var(--ts-xs);color:var(--ink-4);font-style:italic;margin-top:8px}}

/* ══ Steps ══ */
.step-item{{display:grid;grid-template-columns:64px 1fr;min-height:80px}}
.step-num-col{{display:flex;flex-direction:column;align-items:center;padding-top:2px}}
.step-num{{font-family:var(--fd);font-size:var(--ts-2xl);line-height:1;color:var(--blue)}}
.step-vline{{flex:1;width:2px;background:var(--div);margin-top:6px}}
.step-body{{border-left:2px solid var(--div);padding:4px 0 28px 20px}}
.step-title{{font-family:var(--fb);font-size:var(--ts-md);font-weight:600;color:var(--ink);margin-bottom:4px}}
.step-desc{{font-size:var(--ts-base);color:var(--ink-2);line-height:1.65}}
.step-sign{{display:inline-flex;align-items:center;gap:4px;margin-top:6px;padding:3px 10px;border-radius:var(--r);background:rgba(61,100,148,0.08);color:var(--sky);font-family:var(--fm);font-size:var(--ts-xs);font-weight:500}}
.step-warn{{display:flex;align-items:flex-start;gap:6px;margin-top:6px;padding:6px 10px;border-radius:var(--r);background:rgba(217,119,6,0.06);border-left:2px solid var(--amber);font-size:var(--ts-sm);color:var(--ink-3);line-height:1.6}}
.step-warn svg{{flex-shrink:0;margin-top:2px;color:var(--amber)}}
.step-needs{{display:flex;gap:6px;margin-top:6px;flex-wrap:wrap}}
.need-tag{{font-family:var(--fm);font-size:var(--ts-xs);color:var(--ink-3);background:var(--bg-warm);padding:2px 8px;border-radius:var(--r)}}
.step-meta{{display:flex;align-items:center;gap:10px;margin-top:8px}}
.step-time{{display:inline-flex;align-items:center;gap:3px;font-family:var(--fm);font-size:var(--ts-sm);color:var(--blue);font-weight:600}}
.step-time svg{{color:var(--blue)}}
.sc{{font-size:var(--ts-xs);font-style:italic;color:var(--ink-4);text-align:right;margin-top:12px}}

/* ══ Photo Strip ══ */
.photo-strip{{width:100%;overflow:hidden;margin:4px 0}}
.photo-strip-track{{display:flex;width:max-content;animation:filmScroll 80s linear infinite}}
.photo-strip-track img{{width:50vw;min-width:320px;height:140px;object-fit:cover;filter:brightness(0.88) saturate(0.9);display:block;flex-shrink:0}}
@keyframes filmScroll{{from{{transform:translateX(0)}}to{{transform:translateX(-50%)}}}}

/* ══ Map ══ */
.map-wrap{{display:flex;flex-direction:column;align-items:center;gap:14px;padding:24px 0}}
.map-legend{{display:flex;gap:20px;font-size:var(--ts-sm);color:var(--ink-3)}}
.map-ldot{{width:10px;height:10px;border-radius:50%;display:inline-block;margin-right:4px;vertical-align:middle}}
.map-note{{width:100%;text-align:center;font-size:var(--ts-sm);color:var(--ink-4);background:var(--bg-warm);padding:8px 16px;border-radius:var(--r)}}

/* ══ Queue Card ══ */
.cards{{display:grid;grid-template-columns:1fr 1fr;gap:20px}}
.card{{background:var(--bg-card);padding:20px;border-radius:var(--r);box-shadow:0 1px 3px rgba(0,0,0,0.04);transition:box-shadow 0.15s}}
.card:hover{{box-shadow:0 4px 16px rgba(0,0,0,0.06)}}
.card--queue{{border-top:3px solid var(--blue)}}
.card--budget{{border-top:3px solid var(--amber)}}
.card-hd{{display:flex;justify-content:space-between;align-items:baseline;margin-bottom:10px}}
.card-lbl{{font-family:var(--fb);font-size:var(--ts-base);font-weight:500;text-transform:uppercase;letter-spacing:0.06em;color:var(--ink-3);display:flex;align-items:center;gap:6px}}
.card-val{{font-family:var(--fm);font-size:var(--ts-2xl);font-weight:700;color:var(--blue);line-height:1}}
.card-unit{{font-size:var(--ts-md);font-weight:400;color:var(--ink-4);margin-left:4px}}
.qbar-trk{{width:100%;height:8px;background:var(--bg-warm);border:1px solid var(--div);overflow:hidden;border-radius:2px;margin-top:12px}}
.qbar-fill{{height:100%;border-radius:2px;background:linear-gradient(90deg,var(--blue) 0%,#60A5FA 40%,#93C5FD 50%,#60A5FA 60%,var(--blue) 100%);background-size:200% 100%;animation:shimmer 2.5s ease-in-out infinite}}
@keyframes shimmer{{0%{{background-position:200% 0}}100%{{background-position:-200% 0}}}}
.qbar-labels{{display:flex;justify-content:space-between;margin-top:4px;font-family:var(--fm);font-size:var(--ts-xs);color:var(--ink-4)}}

/* ══ Budget ══ */
.bar-row{{margin-bottom:14px}}.bar-row:last-of-type{{margin-bottom:0}}
.bar-head{{display:flex;justify-content:space-between;align-items:baseline;margin-bottom:6px}}
.bar-lbl{{font-size:var(--ts-base);color:var(--ink-2);font-weight:500;display:flex;align-items:center;gap:6px}}
.bar-val{{font-family:var(--fm);font-size:var(--ts-base);font-weight:600;color:var(--ink)}}
.bar-val.green{{color:var(--sage)}}
.bar-trk{{height:8px;background:var(--bg-warm);border-radius:2px;overflow:hidden}}
.bar-fill{{height:100%;border-radius:2px}}
.bar-fill.f-ink{{background:var(--ink)}}.bar-fill.f-sky{{background:var(--sky)}}.bar-fill.f-blue{{background:linear-gradient(90deg,var(--blue),var(--blue-l))}}.bar-fill.f-sage{{background:var(--sage)}}
.bar-ref{{font-family:var(--fm);font-size:9px;padding:2px 6px;background:var(--bg-warm);color:var(--ink-3);letter-spacing:0.08em;border-radius:2px}}
.budget-note{{font-size:13px;color:var(--ink-3);margin-top:16px;line-height:1.6;padding-left:14px;border-left:2px solid var(--blue-pale)}}

/* ══ Baggage ══ */
.verdict{{display:flex;align-items:flex-start;gap:14px;padding:20px;background:var(--sage-bg);border-left:4px solid var(--sage);border-radius:0 var(--r) var(--r) 0}}
.verdict-ic{{width:40px;height:40px;border-radius:var(--r);background:var(--sage);display:flex;align-items:center;justify-content:center;color:white;flex-shrink:0}}
.verdict-ic svg{{width:20px;height:20px}}
.verdict-main{{font-family:var(--fm);font-size:var(--ts-lg);font-weight:700;color:var(--sage);letter-spacing:0.08em}}
.verdict-sub{{font-size:var(--ts-base);color:var(--ink-2);margin-top:2px;line-height:1.6}}
.conf{{display:flex;align-items:center;gap:4px;margin:12px 0}}
.conf-bar{{width:20px;height:3px;border-radius:99px}}.conf-bar.on{{background:var(--sage)}}.conf-bar:not(.on){{background:var(--div)}}
.conf-txt{{font-size:var(--ts-xs);color:var(--ink-4);margin-left:6px}}
.tag-code{{font-family:var(--fm);font-weight:700;font-size:var(--ts-base);color:var(--ink);background:var(--bg-warm);padding:2px 10px;border-radius:var(--r);border:1px solid var(--div);letter-spacing:0.08em}}
.tip-btn{{width:100%;display:flex;align-items:center;justify-content:space-between;padding:12px 16px;min-height:44px;border:1px dashed var(--div);background:transparent;cursor:pointer;font-family:var(--fb);font-size:var(--ts-base);font-weight:500;color:var(--ink-2);transition:all 0.15s;margin-top:10px;border-radius:var(--r)}}
.tip-btn:hover{{border-color:var(--blue);color:var(--blue);background:var(--blue-dim)}}
.tip-content{{display:none;padding-top:12px}}
.tip-step{{display:flex;gap:10px;padding:8px 10px;background:var(--bg-warm);border-radius:var(--r);font-size:var(--ts-base);color:var(--ink-2);line-height:1.6;margin-bottom:6px}}
.tn{{width:20px;height:20px;border-radius:50%;background:var(--div);color:var(--ink-3);font-size:10px;font-weight:700;display:flex;align-items:center;justify-content:center;flex-shrink:0}}
.confirm-box{{padding:12px;background:rgba(61,100,148,0.06);border:1px solid rgba(61,100,148,0.15);border-radius:var(--r);font-size:var(--ts-base);color:var(--sky);line-height:1.6;margin-top:8px}}
.baggage-img{{width:100%;max-width:400px;border-radius:var(--r);margin:16px auto;display:block;border:1px solid var(--div)}}

/* ══ Communication ══ */
.comm-grid{{display:grid;grid-template-columns:1fr 1fr;gap:16px}}
.comm-card{{background:var(--bg-card);padding:16px;border-radius:var(--r);border:1px solid var(--div)}}
.comm-hd{{display:flex;align-items:center;gap:8px;margin-bottom:12px;padding-bottom:10px;border-bottom:1px solid var(--div-s)}}
.comm-hd svg{{color:var(--blue);flex-shrink:0}}
.comm-title{{font-weight:600;font-size:var(--ts-md);color:var(--ink)}}
.comm-sub{{font-family:var(--fm);font-size:var(--ts-xs);color:var(--ink-4);letter-spacing:0.08em}}
.phrase-row{{display:flex;flex-direction:column;padding:6px 0;border-bottom:1px solid var(--div-s)}}
.phrase-row:last-child{{border-bottom:none}}
.phrase-zh{{font-size:var(--ts-base);font-weight:500;color:var(--ink)}}
.phrase-en{{font-family:var(--fm);font-size:var(--ts-sm);color:var(--ink-3);margin-top:2px}}

/* ══ Attractions ══ */
.attract-grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(240px,1fr));gap:16px}}
.attract-card{{background:var(--bg-card);border-radius:var(--r);overflow:hidden;border:1px solid var(--div);transition:box-shadow 0.15s}}
.attract-card:hover{{box-shadow:0 4px 16px rgba(0,0,0,0.06)}}
.attract-card img{{width:100%;height:140px;object-fit:cover;display:block}}
.attract-info{{padding:14px}}
.attract-info h4{{font-size:var(--ts-md);font-weight:600;color:var(--ink);margin-bottom:4px;display:flex;align-items:baseline;gap:6px}}
.attract-en{{font-family:var(--fm);font-size:var(--ts-xs);color:var(--ink-4);letter-spacing:0.05em}}
.attract-info p{{font-size:var(--ts-sm);color:var(--ink-3);line-height:1.5}}
.attract-src{{font-family:var(--fm);font-size:9px;color:var(--ink-4);margin-top:6px;display:block}}

/* ══ Offline ══ */
.off-row{{display:flex;align-items:center;gap:12px;padding:12px 14px;background:var(--bg);border:1px solid var(--div);border-radius:var(--r);margin-bottom:8px;transition:all 0.15s}}
.off-row:hover{{border-color:var(--blue);background:var(--blue-dim)}}
.off-ico{{width:28px;text-align:center;flex-shrink:0;color:var(--blue)}}
.off-info{{flex:1;min-width:0}}
.off-lbl{{font-size:var(--ts-xs);color:var(--ink-4);font-weight:500}}
.off-val{{font-size:var(--ts-base);font-weight:600;color:var(--ink);margin-top:2px}}
.copy{{flex-shrink:0;padding:8px 12px;min-height:36px;border:1px solid var(--div);border-radius:var(--r);font-family:var(--fb);font-size:var(--ts-xs);font-weight:600;cursor:pointer;background:var(--bg-card);color:var(--ink-3);transition:all 0.15s;display:inline-flex;align-items:center;gap:4px}}
.copy:hover{{border-color:var(--blue);color:var(--blue)}}
.copy-all{{display:flex;align-items:center;justify-content:center;gap:6px;width:100%;padding:10px;margin-top:12px;border:1px solid var(--blue);border-radius:var(--r);background:var(--blue-dim);color:var(--blue);font-family:var(--fb);font-size:13px;font-weight:600;cursor:pointer;transition:all 0.15s}}
.copy-all:hover{{background:var(--blue-pale)}}

/* ══ Footer ══ */
.footer{{text-align:center;padding:48px 24px;border-top:1px solid var(--div)}}
.footer-brand{{font-family:var(--fd);font-size:var(--ts-xl);letter-spacing:0.12em;color:var(--blue)}}
.footer-tag{{font-family:var(--fm);font-size:var(--ts-xs);letter-spacing:0.12em;text-transform:uppercase;color:var(--ink-4);margin-top:6px}}
.footer-desc{{font-size:var(--ts-sm);color:var(--ink-4);font-weight:300;margin-top:16px}}
.footer-id{{font-family:var(--fm);font-size:var(--ts-xs);color:var(--div);margin-top:8px}}

/* ══ Responsive ══ */
@media(max-width:768px){{
  .hero-iata{{font-size:64px}}
  .concl-grid,.cards,.comm-grid{{grid-template-columns:1fr}}
  .hero-stats{{gap:16px}}
}}
@media(max-width:480px){{
  .hero-iata{{font-size:52px}}
  .section{{padding:32px 16px}}
  .attract-grid{{grid-template-columns:1fr}}
}}

/* ══ Reduced motion ══ */
@media(prefers-reduced-motion:reduce){{
  *,*::before,*::after{{animation-duration:0.01ms!important;animation-iteration-count:1!important;transition-duration:0.01ms!important}}
  .photo-strip-track{{animation:none}}
}}
</style>
</head>
<body>

<!-- ═══ TOPBAR ═══ -->
<header class="topbar">
  <div class="topbar-in">
    <div style="display:flex;align-items:center;gap:8px">
      <div class="logo">FLY<em>AI</em></div>
      <span style="width:1px;height:14px;background:var(--div);display:inline-block"></span>
      <span style="font-size:13px;color:var(--ink-3);font-weight:500">转机指引 · DOH</span>
    </div>
    <div class="topbar-r">
      <span class="topbar-meta">有效至 04/16 10:00</span>
      <button class="btn btn-o">{IC_COPY} 复制链接</button>
      <button class="btn btn-p">{IC_CAMERA} 截图分享</button>
    </div>
  </div>
</header>

<!-- ═══ HERO ═══ -->
<section class="hero" id="hero">
  <div class="hero-bg" style="background-image:url('{IMG('hero')}')"></div>
  <div class="hero-overlay"></div>
  <div class="hero-content">
    <p class="hero-label">FlyAI Transit Guide</p>
    <div class="hero-route">
      <span class="hero-iata" id="iata-left">PVG</span>
      <div class="hero-line-wrap">
        <div class="hero-line" id="hero-line"></div>
        <div class="hero-dot" id="hero-dot"></div>
        <span class="hero-via">DOH</span>
      </div>
      <span class="hero-iata" id="iata-right">LHR</span>
    </div>
    <p class="hero-sub"><span class="mono">QR123</span> Hamad International Airport <span class="mono">QR456</span></p>
    <div class="hero-delay"><span class="hero-delay-dot"></span>QR123 入境航班延误约 20 分钟</div>
    <div class="hero-stats">
      <div class="hero-stat"><div class="hero-stat-val blue">3h</div><div class="hero-stat-lbl">转机时间</div></div>
      <div class="hero-stat"><div class="hero-stat-val green">充裕</div><div class="hero-stat-lbl">时间压力</div></div>
      <div class="hero-stat"><div class="hero-stat-val green">免入境</div><div class="hero-stat-lbl">入境要求</div></div>
      <div class="hero-stat"><div class="hero-stat-val amber">直挂</div><div class="hero-stat-lbl">行李</div></div>
    </div>
  </div>
</section>

<!-- ═══ MAIN CONTENT ═══ -->
<main>

<!-- 1. Conclusion -->
<div class="section compact" style="padding-bottom:0">
  <div class="concl-grid" data-anim>
    <div class="concl-card">
      <h4>IMMIGRATION</h4>
      <p>DOH 哈马德机场转机无需入境，设有 airside 转机通道</p>
      <div style="margin-top:8px"><span class="badge b-rule">规则</span></div>
    </div>
    <div class="concl-card">
      <h4>VISA CHECK</h4>
      <p>中国护照持有人可享 96 小时卡塔尔过境免签</p>
      <ul><li>持有效护照</li><li>持已确认的续程机票</li><li>停留不超过 96 小时</li></ul>
      <p class="disc">请以航司柜台/机场官方/出入境管理部门为准</p>
    </div>
  </div>
</div>
<div style="margin-top:32px"><div class="divider thick"></div></div>

<!-- 2. Step Flow -->
<div class="section" id="sec-steps">
  <div class="section-hd" data-anim>
    <h2 class="section-title">分步指引</h2>
    <p class="section-sub">TRANSIT STEPS · C18 到达 → B12 出发</p>
  </div>
  {steps_html}
  <p class="sc">via 官方规则 + 旅客经验</p>
</div>
<div class="divider"></div>

<!-- Photo Strip -->
<div class="photo-strip"><div class="photo-strip-track">{filmstrip_html}</div></div>
<div class="divider"></div>

<!-- 3. Airport Map -->
<div class="section" id="sec-map">
  <div class="section-hd" data-anim>
    <h2 class="section-title">航站楼地图</h2>
    <p class="section-sub">TERMINAL MAP · DOH 单航站楼 · 5 Concourse</p>
  </div>
  <div class="map-wrap" data-anim>
    {map_svg}
    <div class="map-legend">
      <span><span class="map-ldot" style="background:#E8F0FA;border:2px solid #3D6494"></span>到达 (C)</span>
      <span><span class="map-ldot" style="background:#DBEAFE;border:2px solid #1E40AF"></span>安检</span>
      <span><span class="map-ldot" style="background:rgba(22,163,74,0.08);border:2px solid #16A34A"></span>出发 (B)</span>
    </div>
    <div class="map-note">单航站楼 · 无需切换 · 5 Concourse (A–E)</div>
  </div>
</div>
<div class="divider"></div>

<!-- 4+5. Queue & Budget -->
<div class="section" id="sec-queue">
  <div class="section-hd" data-anim>
    <h2 class="section-title">排队 & 时间</h2>
    <p class="section-sub">QUEUE & TIME BUDGET · 实时排队预估 + 时间分配</p>
  </div>
  <div class="cards" data-anim>
    <div>
      <div class="card card--queue" style="margin-bottom:16px">
        <div class="card-hd">
          <span class="card-lbl">{IC_SEARCH} 转机安检 Security</span>
          <div><span class="card-val">15</span><span class="card-unit">min</span></div>
        </div>
        <div class="qbar-trk"><div class="qbar-fill" style="width:50%"></div></div>
        <div class="qbar-labels"><span>畅通 5min</span><span>中等繁忙</span><span>拥挤 30min</span></div>
        <div style="margin-top:8px"><span class="badge b-rule">规则</span> <span class="sc" style="display:inline;margin:0">via flightqueue.com</span></div>
      </div>
      <div class="card card--queue">
        <div class="card-hd">
          <span class="card-lbl">{IC_PASSPORT} 入境审查 Immigration</span>
          <div><span class="card-val" style="color:var(--sage)">0</span><span class="card-unit">min</span></div>
        </div>
        <p style="font-size:14px;color:var(--ink-2);margin-top:4px">无需入境，转机通道无排队</p>
        <div style="margin-top:8px"><span class="badge b-rule">规则</span></div>
      </div>
    </div>
    <div class="card card--budget">
      <div class="card-hd"><span class="card-lbl">时间预算</span><span style="font-family:var(--fm);font-size:var(--ts-xs);color:var(--sage)">180 min 转机（含延误调整）</span></div>
      <div class="bar-row"><div class="bar-head"><span class="bar-lbl">总转机时间</span><span class="bar-val">180 min</span></div><div class="bar-trk"><div class="bar-fill f-ink" style="width:100%"></div></div></div>
      <div class="bar-row"><div class="bar-head"><span class="bar-lbl">MCT 最短中转 <span class="bar-ref">REF</span></span><span class="bar-val">60 min</span></div><div class="bar-trk"><div class="bar-fill f-sky" style="width:33%"></div></div></div>
      <div class="bar-row"><div class="bar-head"><span class="bar-lbl">实际所需时间</span><span class="bar-val">55 min</span></div><div class="bar-trk"><div class="bar-fill f-blue" style="width:31%"></div></div></div>
      <div class="bar-row"><div class="bar-head"><span class="bar-lbl">缓冲时间</span><span class="bar-val green">+125 min</span></div><div class="bar-trk"><div class="bar-fill f-sage" style="width:69%"></div></div></div>
      <p class="budget-note">MCT 60 分钟 · 实际需 55 分钟 · 缓冲 125 分钟。充裕的转机时间，可从容通过安检并悠闲前往登机口。</p>
      <p class="sc"><span class="badge b-rule" style="vertical-align:middle">规则</span> via dohahamadairport.com + FlyAI 智能计算</p>
    </div>
  </div>
</div>
<div class="divider"></div>

<!-- 6. Baggage -->
<div class="section" id="sec-baggage">
  <div class="section-hd" data-anim>
    <h2 class="section-title">行李判断</h2>
    <p class="section-sub">BAGGAGE · 直挂状态确认</p>
  </div>
  <div data-anim>
    <div class="verdict">
      <div class="verdict-ic">{IC_CHECK}</div>
      <div>
        <div class="verdict-main">THROUGH CHECK</div>
        <div class="verdict-sub">行李小票终点为 LHR（最终目的地），同航司 QR 联程票，行李将自动直挂</div>
      </div>
    </div>
    <div class="conf"><div class="conf-bar on"></div><div class="conf-bar"></div><div class="conf-bar"></div><span class="conf-txt">判断等级 1 · 规则确认（高可信度）</span></div>
    <div style="display:flex;align-items:center;gap:8px;margin:12px 0">
      <span style="font-size:14px;color:var(--ink-3)">行李小票终点</span>
      <span class="tag-code">LHR</span>
      <span style="font-size:12px;color:var(--ink-4)">· 非联运</span>
    </div>
    <img class="baggage-img" src="{IMG('baggage_tag')}" alt="行李小票示例" loading="lazy">
    <button class="tip-btn" onclick="toggleTip()"><span>{IC_LUGGAGE} 如何确认行李小票？</span>{IC_DOWN}</button>
    <div class="tip-content" id="tip-content">
      <div class="tip-step"><span class="tn">1</span>找到托运行李时收到的行李小票（贴在登机牌背面或单独条形码纸）</div>
      <div class="tip-step"><span class="tn">2</span>查看小票上的三字码序列（如 PVG → DOH → LHR）</div>
      <div class="tip-step"><span class="tn">3</span>若最后一个三字码是最终目的地 LHR → 行李直挂确认</div>
      <div class="tip-step"><span class="tn">4</span>若三字码止于 DOH → 需在中转行李转盘取回再托运</div>
      <div class="confirm-box"><strong>具体操作：</strong>查看行李小票上最后一个三字码是否为 LHR；若为 DOH 则需在转机行李转盘取出再托运</div>
    </div>
    <p class="sc">via 卡塔尔航空联程行李政策 · <span class="badge b-rule" style="display:inline-flex;vertical-align:middle">规则</span></p>
  </div>
</div>
<div class="divider"></div>

<!-- 7. Communication Phrases -->
<div class="section" id="sec-comm">
  <div class="section-hd" data-anim>
    <h2 class="section-title">沟通话术</h2>
    <p class="section-sub">COMMUNICATION · 转机 4 场景常用表达</p>
  </div>
  <div class="comm-grid" data-anim>{comm_html}</div>
</div>
<div class="divider"></div>

<!-- 8. Local Entertainment -->
<div class="section" id="sec-explore">
  <div class="section-hd" data-anim>
    <h2 class="section-title">当地探索</h2>
    <p class="section-sub">LOCAL HIGHLIGHTS · 如有充裕时间可入境探索</p>
  </div>
  <p style="font-size:var(--ts-sm);color:var(--ink-3);margin-bottom:16px" data-anim>中国护照可享 96 小时过境免签 · 以下景点距机场 30–50 分钟车程</p>
  <div class="attract-grid" data-anim>{attractions_html}</div>
</div>
<div class="divider"></div>

<!-- 9. Offline Pack -->
<div class="section compact" id="sec-offline">
  <div class="section-hd" data-anim>
    <h2 class="section-title">离线信息</h2>
    <p class="section-sub">OFFLINE PACK · 关键联系方式 · 截图备用</p>
  </div>
  <div data-anim>
    <div class="off-row">
      <div class="off-ico">{IC_PHONE}</div>
      <div class="off-info"><div class="off-lbl">Qatar Airways 客服热线</div><div class="off-val">+974 4023 0000</div></div>
      <button class="copy" onclick="copyText(this,'+974 4023 0000')">{IC_COPY} 复制</button>
    </div>
    <div class="off-row">
      <div class="off-ico">{IC_INFO}</div>
      <div class="off-info"><div class="off-lbl">机场问讯台</div><div class="off-val">到达厅问讯台 / 转机安检旁服务台</div></div>
      <button class="copy" onclick="copyText(this,'到达厅问讯台 / 转机安检旁服务台')">{IC_COPY} 复制</button>
    </div>
    <div class="off-row">
      <div class="off-ico">{IC_WIFI}</div>
      <div class="off-info"><div class="off-lbl">免费 Wi-Fi</div><div class="off-val">HIA Free WiFi（无需密码，全航站楼覆盖）</div></div>
      <button class="copy" onclick="copyText(this,'HIA Free WiFi')">{IC_COPY} 复制</button>
    </div>
    <button class="copy-all" onclick="copyAll()">{IC_COPY} 一键复制全部离线信息</button>
    <div style="text-align:center;margin-top:14px;padding-top:10px;border-top:1px dashed var(--div-s);font-size:11px;color:var(--ink-4)">建议截图保存 · 离线可用</div>
  </div>
</div>

<!-- Bon Voyage -->
<div style="text-align:center;padding:32px 0;font-family:var(--fd);font-size:24px;color:var(--blue);letter-spacing:0.05em" data-anim>
  {IC_PLANE} 祝旅途愉快，一路顺风！
</div>
<div class="divider thick"></div>
</main>

<!-- ═══ FOOTER ═══ -->
<footer class="footer">
  <div class="footer-brand">FLYAI TRANSIT</div>
  <div class="footer-tag">Your journey, intelligently guided</div>
  <p class="footer-desc">智能中转指南 · 为中国旅客定制 · 仅供参考，请以机场及航司官方为准</p>
  <p class="footer-id">Plan ID: doh-demo · Expires: 2026-04-16T10:00:00Z</p>
</footer>

<script>
gsap.registerPlugin(ScrollTrigger);
var rm=window.matchMedia('(prefers-reduced-motion:reduce)').matches;

// Hero animations
if(!rm){{
  gsap.from('#iata-left',{{x:-80,opacity:0,duration:0.8,ease:'power3.out',delay:0.4}});
  gsap.from('#iata-right',{{x:80,opacity:0,duration:0.8,ease:'power3.out',delay:0.4}});
  gsap.to('#hero-line',{{width:window.innerWidth>=768?200:120,duration:0.8,ease:'power2.out',delay:0.7}});
  gsap.from('#hero-dot',{{scale:0,opacity:0,duration:0.5,ease:'back.out(1.7)',delay:1.2}});
  gsap.from('.hero-label',{{y:20,opacity:0,duration:0.6,delay:0.3}});
  gsap.from('.hero-sub',{{y:20,opacity:0,duration:0.5,delay:1.0}});
  gsap.from('.hero-delay',{{y:20,opacity:0,duration:0.5,delay:1.1}});
  gsap.from('.hero-stat',{{y:20,opacity:0,duration:0.5,stagger:0.1,delay:1.4}});
}}

// Scroll-triggered animations for sections
document.querySelectorAll('[data-anim]').forEach(function(el){{
  gsap.from(el,{{
    scrollTrigger:{{trigger:el,start:'top 85%',toggleActions:'play none none none'}},
    y:30,opacity:0,duration:0.65,ease:'power2.out'
  }});
}});

// Bar fill animations
document.querySelectorAll('.bar-fill').forEach(function(bar){{
  var w=bar.style.width;
  bar.style.width='0';
  ScrollTrigger.create({{
    trigger:bar,start:'top 85%',
    onEnter:function(){{gsap.to(bar,{{width:w,duration:1,ease:'power2.out'}})}}
  }});
}});

// Functions
function toggleTip(){{
  var c=document.getElementById('tip-content');
  c.style.display=c.style.display==='none'||c.style.display===''?'block':'none';
}}
function copyText(btn,text){{
  navigator.clipboard.writeText(text).then(function(){{
    var orig=btn.innerHTML;btn.innerHTML='{IC_CHECK} 已复制';btn.style.color='var(--sage)';btn.style.borderColor='var(--sage)';
    setTimeout(function(){{btn.innerHTML=orig;btn.style.color='';btn.style.borderColor=''}},1500);
  }});
}}
function copyAll(){{
  var t='Qatar Airways: +974 4023 0000\\n机场问讯台: 到达厅问讯台 / 转机安检旁服务台\\nWi-Fi: HIA Free WiFi';
  navigator.clipboard.writeText(t).then(function(){{
    var btn=document.querySelector('.copy-all');var orig=btn.innerHTML;btn.innerHTML='{IC_CHECK} 已复制全部';btn.style.background='var(--sage-bg)';btn.style.color='var(--sage)';btn.style.borderColor='var(--sage)';
    setTimeout(function(){{btn.innerHTML=orig;btn.style.background='';btn.style.color='';btn.style.borderColor=''}},1500);
  }});
}}
</script>
</body>
</html>'''
    return html


# ═══════════════════════════════════════════════════════════════════
# VERSION B: Emotional Warm
# ═══════════════════════════════════════════════════════════════════

def generate_b():
    filmstrip_html = ''
    for i in range(2):
        for k, lab in zip(FILMSTRIP_KEYS, FILMSTRIP_LABELS):
            filmstrip_html += f'<img src="{IMG(k)}" alt="{lab}" loading="lazy">'

    attractions_html = ''
    for a in ATTRACTIONS:
        attractions_html += f'''
        <div class="attract-card">
          <div class="attract-img-wrap"><img src="{IMG(a['img'])}" alt="{a['name_en']}" loading="lazy"></div>
          <div class="attract-info">
            <h4>{a['name']}</h4>
            <span class="attract-en">{a['name_en']}</span>
            <p>{a['desc']}</p>
            <span class="attract-src">via {a['source']}</span>
          </div>
        </div>'''

    comm_html = ''
    for sc in COMM_SCENES:
        phrases_rows = ''
        for p in sc['phrases']:
            phrases_rows += f'''
              <div class="phrase-row">
                <span class="phrase-zh">{p['zh']}</span>
                <span class="phrase-en">{p['en']}</span>
              </div>'''
        comm_html += f'''
        <div class="comm-card">
          <div class="comm-hd">{sc['icon']}<div><div class="comm-title">{sc['title']}</div><div class="comm-sub">{sc['title_en']}</div></div></div>
          {phrases_rows}
        </div>'''

    steps_html = ''
    for s in PLAN['steps']:
        needs_html = ''.join(f'<span class="need-tag">{n}</span>' for n in s.get('needs', []))
        sign_html = f'<div class="step-sign">{IC_SIGN} {s["follow_signs"]}</div>' if s.get('follow_signs') else ''
        mistake_html = f'<div class="step-warn">{IC_ALERT} {s["common_mistake"]}</div>' if s.get('common_mistake') else ''
        src = s.get('source_type', 'rule')
        badge_cls = 'b-rule' if src == 'rule' else 'b-exp' if src == 'experience' else 'b-unk'
        badge_txt = '规则' if src == 'rule' else '经验' if src == 'experience' else '未知'
        line = '<div class="step-vline"></div>' if s['step_number'] < len(PLAN['steps']) else ''
        steps_html += f'''
    <div class="step-item" data-anim>
      <div class="step-num-col">
        <div class="step-circle">{s['step_number']}</div>
        {line}
      </div>
      <div class="step-body">
        <h3 class="step-title">{s['title']}</h3>
        <p class="step-desc">{s['description']}</p>
        {sign_html}
        {mistake_html}
        <div class="step-needs">{needs_html}</div>
        <div class="step-meta">
          <span class="step-time">{IC_CLOCK} 约 {s['estimated_minutes']} 分钟</span>
          <span class="badge {badge_cls}">{badge_txt}</span>
        </div>
      </div>
    </div>'''

    map_svg = SVG_MAP.format(
        bg_warm='#FDF2E9', div_color='#E8D5C4', accent='#0D7C66', accent_pale='#D1FAE5',
        bg='#FDF8F0', ink3='#8B7355', ink4='#B8A48C', sage_bg='rgba(13,124,102,0.08)', sage='#0D7C66'
    )

    html = f'''<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>PVG → DOH → LHR 转机方案 — FlyAI Transit</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Bebas+Neue&family=Nunito:wght@300;400;500;600;700;800&family=DM+Mono:wght@400;500&display=swap" rel="stylesheet">
<script src="https://cdnjs.cloudflare.com/ajax/libs/gsap/3.12.5/gsap.min.js"></script>
<script src="https://cdnjs.cloudflare.com/ajax/libs/gsap/3.12.5/ScrollTrigger.min.js"></script>
<style>
/* ══════════════════════════════════════════════════════════════
   VERSION B — EMOTIONAL WARM
   情感化设计 · 品牌调性温暖 · 贴心服务感
   ══════════════════════════════════════════════════════════════ */
*,*::before,*::after{{margin:0;padding:0;box-sizing:border-box}}
:focus-visible{{outline:2px solid #0D7C66;outline-offset:2px}}
:root{{
  --bg:#FDF8F0;--bg-card:#FFFFFF;--bg-warm:#FDF2E9;--bg-dark:#1A120A;
  --ink:#2D1F10;--ink-2:#5C4A35;--ink-3:#8B7355;--ink-4:#B8A48C;
  --teal:#0D7C66;--teal-l:#14B8A6;--teal-pale:#D1FAE5;--teal-dim:rgba(13,124,102,0.08);
  --coral:#E87D58;--coral-bg:rgba(232,125,88,0.08);
  --sage:#3D8B4C;--sage-bg:rgba(61,139,76,0.08);
  --amber:#C08D16;--amber-bg:rgba(192,141,22,0.08);
  --sky:#5B8DBE;
  --div:#E8D5C4;--div-s:#F0E6D8;
  --fd:'Bebas Neue','Arial Black',sans-serif;
  --fb:'Nunito','Helvetica Neue','PingFang SC',sans-serif;
  --fm:'DM Mono','Courier New',monospace;
  --ts-xs:10px;--ts-sm:12px;--ts-base:15px;--ts-md:17px;
  --ts-lg:22px;--ts-xl:30px;--ts-2xl:48px;
  --r:12px;--r-lg:16px;
}}

html{{scroll-behavior:smooth}}
body{{background:var(--bg);color:var(--ink);font-family:var(--fb);font-weight:400;font-size:var(--ts-base);line-height:1.7;-webkit-font-smoothing:antialiased;overflow-x:hidden}}

/* ══ Topbar ══ */
.topbar{{position:sticky;top:0;z-index:50;background:rgba(253,248,240,0.92);backdrop-filter:blur(20px) saturate(1.8);border-bottom:1px solid var(--div-s);height:56px}}
.topbar-in{{max-width:860px;margin:0 auto;padding:0 24px;height:100%;display:flex;align-items:center;justify-content:space-between}}
.logo{{font-family:var(--fd);font-size:24px;color:var(--ink);letter-spacing:0.04em}}
.logo em{{font-style:normal;color:var(--teal)}}
.topbar-r{{display:flex;align-items:center;gap:8px}}
.topbar-meta{{font-family:var(--fm);font-size:var(--ts-xs);color:var(--ink-4)}}
.btn{{display:inline-flex;align-items:center;gap:5px;padding:8px 16px;border-radius:999px;font-family:var(--fb);font-size:var(--ts-sm);font-weight:700;min-height:36px;cursor:pointer;border:none;transition:all 0.2s}}
.btn-o{{background:var(--bg-card);border:2px solid var(--div);color:var(--ink-3)}}
.btn-o:hover{{border-color:var(--teal);color:var(--teal)}}
.btn-p{{background:var(--teal);color:white;box-shadow:0 4px 16px rgba(13,124,102,0.25)}}
.btn-p:hover{{background:var(--teal-l);transform:translateY(-2px);box-shadow:0 6px 20px rgba(13,124,102,0.3)}}

/* ══ Hero ══ */
.hero{{position:relative;width:100%;min-height:560px;display:flex;flex-direction:column;justify-content:center;align-items:center;overflow:hidden;color:white;padding:80px 24px 60px}}
.hero-bg{{position:absolute;inset:0;background-size:cover;background-position:center;filter:brightness(0.25) saturate(0.8)}}
.hero-overlay{{position:absolute;inset:0;background:linear-gradient(180deg,rgba(26,18,10,0.4) 0%,rgba(26,18,10,0.15) 40%,rgba(26,18,10,0.5) 75%,var(--bg) 100%)}}
.hero-content{{position:relative;z-index:2;text-align:center;max-width:640px}}
.hero-label{{font-family:var(--fm);font-size:var(--ts-sm);font-weight:500;letter-spacing:0.25em;text-transform:uppercase;color:var(--teal-l);margin-bottom:12px}}
.hero-greeting{{font-size:var(--ts-xl);font-weight:300;color:rgba(255,255,255,0.7);margin-bottom:24px}}
.hero-route{{display:flex;align-items:center;justify-content:center;margin-bottom:16px}}
.hero-iata{{font-family:var(--fd);font-size:80px;letter-spacing:-0.02em;line-height:1;color:white}}
@media(min-width:768px){{.hero-iata{{font-size:120px}}}}
.hero-line-wrap{{display:flex;flex-direction:column;align-items:center;padding:0 20px;position:relative}}
.hero-line{{height:2px;width:0;background:linear-gradient(90deg,rgba(20,184,166,0.3),var(--teal-l),rgba(20,184,166,0.3));box-shadow:0 0 12px rgba(20,184,166,0.4)}}
.hero-dot{{width:12px;height:12px;border-radius:50%;background:var(--teal-l);margin-top:-7px;box-shadow:0 0 20px rgba(20,184,166,0.5)}}
.hero-via{{font-family:var(--fd);font-size:var(--ts-lg);color:var(--teal-l);margin-top:5px;letter-spacing:0.08em}}
.hero-sub{{font-size:var(--ts-md);font-weight:300;color:rgba(255,255,255,0.5);margin-bottom:8px}}
.hero-sub .mono{{font-family:var(--fm);font-size:12px;letter-spacing:0.5px}}
.hero-delay{{display:inline-flex;align-items:center;gap:6px;padding:6px 14px;border-radius:999px;color:#FF8A65;font-family:var(--fm);font-size:var(--ts-sm);font-weight:600;letter-spacing:0.05em;background:rgba(232,125,88,0.15);border:1px solid rgba(232,125,88,0.3);margin-bottom:24px}}
.hero-delay-dot{{width:6px;height:6px;border-radius:50%;background:#FF8A65;animation:pulse 1.5s ease-in-out infinite}}
@keyframes pulse{{0%,100%{{opacity:1}}50%{{opacity:0.4}}}}
.hero-stats{{display:flex;gap:28px;justify-content:center;flex-wrap:wrap}}
.hero-stat{{text-align:center;background:rgba(255,255,255,0.08);border-radius:var(--r);padding:12px 16px;min-width:80px;backdrop-filter:blur(8px)}}
.hero-stat-val{{font-family:var(--fm);font-size:var(--ts-lg);font-weight:700}}
.hero-stat-val.green{{color:#6EE7A0}}.hero-stat-val.teal{{color:var(--teal-l)}}.hero-stat-val.amber{{color:#FCD34D}}
.hero-stat-lbl{{font-size:var(--ts-xs);font-weight:600;color:rgba(255,255,255,0.4);margin-top:4px}}

/* ══ Section ══ */
.section{{max-width:860px;margin:0 auto;padding:48px 24px}}
.section.compact{{padding:32px 24px}}
.section-hd{{margin-bottom:32px}}
.section-title{{font-family:var(--fd);font-size:var(--ts-2xl);letter-spacing:0.04em;line-height:1;color:var(--ink);text-align:left}}
.section-sub{{font-family:var(--fm);font-size:var(--ts-xs);letter-spacing:0.12em;text-transform:uppercase;color:var(--ink-4);margin-top:6px;text-align:left}}
.section-note{{font-size:var(--ts-base);color:var(--ink-3);margin-top:8px;font-weight:300;font-style:italic}}

/* ══ Divider ══ */
.divider{{max-width:860px;margin:0 auto;height:1px;background:linear-gradient(90deg,transparent,var(--teal),transparent)}}
.divider.thick{{height:3px;background:linear-gradient(90deg,transparent 5%,var(--teal) 30%,var(--coral) 70%,transparent 95%)}}

/* ══ Badge ══ */
.badge{{display:inline-flex;align-items:center;gap:4px;padding:3px 10px;border-radius:999px;font-family:var(--fm);font-size:var(--ts-xs);font-weight:500;letter-spacing:0.06em}}
.badge::before{{content:'';width:5px;height:5px;border-radius:50%;flex-shrink:0}}
.b-rule{{background:var(--sage-bg);color:var(--sage)}}.b-rule::before{{background:var(--sage)}}
.b-exp{{background:var(--amber-bg);color:var(--amber)}}.b-exp::before{{background:var(--amber)}}
.b-unk{{background:var(--div-s);color:var(--ink-4)}}.b-unk::before{{background:var(--ink-4)}}

/* ══ Conclusion ══ */
.concl-grid{{display:grid;grid-template-columns:1fr 1fr;gap:16px}}
.concl-card{{background:var(--bg-card);padding:22px;border-radius:var(--r);box-shadow:0 2px 12px rgba(45,31,16,0.06);border-bottom:3px solid var(--teal)}}
.concl-card h4{{font-family:var(--fm);font-size:var(--ts-sm);font-weight:500;letter-spacing:0.1em;text-transform:uppercase;color:var(--teal);margin-bottom:10px}}
.concl-card p{{font-size:var(--ts-base);color:var(--ink-2);line-height:1.7}}
.concl-card ul{{margin:8px 0 0 16px;font-size:var(--ts-base);color:var(--ink-3);line-height:1.7}}
.concl-card .disc{{font-size:var(--ts-xs);color:var(--ink-4);font-style:italic;margin-top:8px}}
.concl-emoji{{font-size:28px;margin-bottom:8px;display:block}}

/* ══ Steps ══ */
.step-item{{display:grid;grid-template-columns:64px 1fr;min-height:80px}}
.step-num-col{{display:flex;flex-direction:column;align-items:center;padding-top:2px}}
.step-circle{{width:40px;height:40px;border-radius:50%;background:var(--teal);color:white;font-family:var(--fb);font-size:var(--ts-lg);font-weight:800;display:flex;align-items:center;justify-content:center;box-shadow:0 4px 12px rgba(13,124,102,0.25)}}
.step-vline{{flex:1;width:2px;background:linear-gradient(180deg,var(--teal),var(--div));margin-top:6px}}
.step-body{{border-left:2px solid var(--div);padding:4px 0 32px 20px}}
.step-title{{font-family:var(--fb);font-size:var(--ts-md);font-weight:700;color:var(--ink);margin-bottom:6px}}
.step-desc{{font-size:var(--ts-base);color:var(--ink-2);line-height:1.7}}
.step-sign{{display:inline-flex;align-items:center;gap:4px;margin-top:8px;padding:4px 12px;border-radius:999px;background:rgba(91,141,190,0.1);color:var(--sky);font-family:var(--fm);font-size:var(--ts-xs);font-weight:500}}
.step-warn{{display:flex;align-items:flex-start;gap:6px;margin-top:8px;padding:8px 12px;border-radius:var(--r);background:rgba(232,125,88,0.06);border-left:3px solid var(--coral);font-size:var(--ts-sm);color:var(--ink-3);line-height:1.6}}
.step-warn svg{{flex-shrink:0;margin-top:2px;color:var(--coral)}}
.step-needs{{display:flex;gap:6px;margin-top:8px;flex-wrap:wrap}}
.need-tag{{font-family:var(--fm);font-size:var(--ts-xs);color:var(--ink-3);background:var(--bg-warm);padding:3px 10px;border-radius:999px}}
.step-meta{{display:flex;align-items:center;gap:10px;margin-top:10px}}
.step-time{{display:inline-flex;align-items:center;gap:3px;font-family:var(--fm);font-size:var(--ts-sm);color:var(--teal);font-weight:500}}
.step-time svg{{color:var(--teal)}}
.sc{{font-size:var(--ts-xs);font-style:italic;color:var(--ink-4);text-align:right;margin-top:12px}}

/* ══ Photo Strip ══ */
.photo-strip{{width:100%;overflow:hidden;margin:4px 0;border-radius:var(--r-lg)}}
.photo-strip-track{{display:flex;width:max-content;animation:filmScroll 70s linear infinite}}
.photo-strip-track img{{width:50vw;min-width:320px;height:160px;object-fit:cover;display:block;flex-shrink:0}}
@keyframes filmScroll{{from{{transform:translateX(0)}}to{{transform:translateX(-50%)}}}}

/* ══ Map ══ */
.map-wrap{{display:flex;flex-direction:column;align-items:center;gap:14px;padding:24px 0}}
.map-legend{{display:flex;gap:20px;font-size:var(--ts-sm);color:var(--ink-3)}}
.map-ldot{{width:10px;height:10px;border-radius:50%;display:inline-block;margin-right:4px;vertical-align:middle}}
.map-note{{width:100%;text-align:center;font-size:var(--ts-sm);color:var(--ink-4);background:var(--bg-warm);padding:10px 16px;border-radius:var(--r)}}

/* ══ Queue & Budget ══ */
.cards{{display:grid;grid-template-columns:1fr 1fr;gap:20px}}
.card{{background:var(--bg-card);padding:22px;border-radius:var(--r);box-shadow:0 2px 12px rgba(45,31,16,0.06);transition:all 0.2s}}
.card:hover{{box-shadow:0 6px 24px rgba(45,31,16,0.08);transform:translateY(-2px)}}
.card--queue{{border-top:3px solid var(--teal)}}
.card--budget{{border-top:3px solid var(--coral)}}
.card-hd{{display:flex;justify-content:space-between;align-items:baseline;margin-bottom:10px}}
.card-lbl{{font-family:var(--fb);font-size:var(--ts-base);font-weight:600;color:var(--ink-3);display:flex;align-items:center;gap:6px}}
.card-val{{font-family:var(--fm);font-size:var(--ts-2xl);font-weight:700;color:var(--teal);line-height:1}}
.card-unit{{font-size:var(--ts-md);font-weight:400;color:var(--ink-4);margin-left:4px}}
.qbar-trk{{width:100%;height:10px;background:var(--bg-warm);overflow:hidden;border-radius:999px;margin-top:12px}}
.qbar-fill{{height:100%;border-radius:999px;background:linear-gradient(90deg,var(--teal) 0%,#2DD4BF 40%,#99F6E4 50%,#2DD4BF 60%,var(--teal) 100%);background-size:200% 100%;animation:shimmer 2.5s ease-in-out infinite}}
@keyframes shimmer{{0%{{background-position:200% 0}}100%{{background-position:-200% 0}}}}
.qbar-labels{{display:flex;justify-content:space-between;margin-top:4px;font-family:var(--fm);font-size:var(--ts-xs);color:var(--ink-4)}}

/* ══ Budget ══ */
.bar-row{{margin-bottom:14px}}.bar-row:last-of-type{{margin-bottom:0}}
.bar-head{{display:flex;justify-content:space-between;align-items:baseline;margin-bottom:6px}}
.bar-lbl{{font-size:var(--ts-base);color:var(--ink-2);font-weight:600;display:flex;align-items:center;gap:6px}}
.bar-val{{font-family:var(--fm);font-size:var(--ts-base);font-weight:700;color:var(--ink)}}
.bar-val.green{{color:var(--sage)}}
.bar-trk{{height:10px;background:var(--bg-warm);border-radius:999px;overflow:hidden}}
.bar-fill{{height:100%;border-radius:999px}}
.bar-fill.f-ink{{background:var(--ink)}}.bar-fill.f-sky{{background:var(--sky)}}.bar-fill.f-teal{{background:linear-gradient(90deg,var(--teal),var(--teal-l))}}.bar-fill.f-sage{{background:var(--sage)}}
.bar-ref{{font-family:var(--fm);font-size:9px;padding:2px 8px;background:var(--bg-warm);color:var(--ink-3);letter-spacing:0.08em;border-radius:999px}}
.budget-note{{font-size:14px;color:var(--ink-3);margin-top:16px;line-height:1.7;padding:14px;background:var(--bg-warm);border-radius:var(--r);font-style:italic}}

/* ══ Baggage ══ */
.verdict{{display:flex;align-items:flex-start;gap:14px;padding:22px;background:var(--sage-bg);border-left:4px solid var(--sage);border-radius:0 var(--r) var(--r) 0}}
.verdict-ic{{width:44px;height:44px;border-radius:50%;background:var(--sage);display:flex;align-items:center;justify-content:center;color:white;flex-shrink:0;box-shadow:0 4px 12px rgba(61,139,76,0.25)}}
.verdict-ic svg{{width:22px;height:22px}}
.verdict-main{{font-family:var(--fm);font-size:var(--ts-lg);font-weight:700;color:var(--sage);letter-spacing:0.06em}}
.verdict-sub{{font-size:var(--ts-base);color:var(--ink-2);margin-top:4px;line-height:1.7}}
.conf{{display:flex;align-items:center;gap:4px;margin:12px 0}}
.conf-bar{{width:24px;height:4px;border-radius:999px}}.conf-bar.on{{background:var(--sage)}}.conf-bar:not(.on){{background:var(--div)}}
.conf-txt{{font-size:var(--ts-xs);color:var(--ink-4);margin-left:6px}}
.tag-code{{font-family:var(--fm);font-weight:700;font-size:var(--ts-md);color:var(--ink);background:var(--bg-warm);padding:4px 14px;border-radius:var(--r);border:1px solid var(--div);letter-spacing:0.08em}}
.tip-btn{{width:100%;display:flex;align-items:center;justify-content:space-between;padding:14px 18px;min-height:48px;border:2px dashed var(--div);border-radius:var(--r);background:transparent;cursor:pointer;font-family:var(--fb);font-size:var(--ts-base);font-weight:600;color:var(--ink-2);transition:all 0.2s;margin-top:12px}}
.tip-btn:hover{{border-color:var(--teal);color:var(--teal);background:var(--teal-dim)}}
.tip-content{{display:none;padding-top:12px}}
.tip-step{{display:flex;gap:10px;padding:10px 12px;background:var(--bg-warm);border-radius:var(--r);font-size:var(--ts-base);color:var(--ink-2);line-height:1.7;margin-bottom:8px}}
.tn{{width:24px;height:24px;border-radius:50%;background:var(--teal);color:white;font-size:11px;font-weight:700;display:flex;align-items:center;justify-content:center;flex-shrink:0}}
.confirm-box{{padding:14px;background:rgba(91,141,190,0.08);border:1px solid rgba(91,141,190,0.15);border-radius:var(--r);font-size:var(--ts-base);color:var(--sky);line-height:1.7;margin-top:8px}}
.baggage-img{{width:100%;max-width:400px;border-radius:var(--r);margin:16px auto;display:block;border:1px solid var(--div)}}

/* ══ Communication ══ */
.comm-grid{{display:grid;grid-template-columns:1fr 1fr;gap:16px}}
.comm-card{{background:var(--bg-card);padding:18px;border-radius:var(--r);box-shadow:0 2px 12px rgba(45,31,16,0.06)}}
.comm-hd{{display:flex;align-items:center;gap:10px;margin-bottom:14px;padding-bottom:12px;border-bottom:1px solid var(--div-s)}}
.comm-hd svg{{color:var(--teal);flex-shrink:0}}
.comm-title{{font-weight:700;font-size:var(--ts-md);color:var(--ink)}}
.comm-sub{{font-family:var(--fm);font-size:var(--ts-xs);color:var(--ink-4);letter-spacing:0.08em;margin-top:2px}}
.phrase-row{{display:flex;flex-direction:column;padding:8px 0;border-bottom:1px solid var(--div-s)}}
.phrase-row:last-child{{border-bottom:none}}
.phrase-zh{{font-size:var(--ts-base);font-weight:600;color:var(--ink)}}
.phrase-en{{font-family:var(--fm);font-size:var(--ts-sm);color:var(--ink-3);margin-top:3px}}

/* ══ Attractions ══ */
.attract-grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(240px,1fr));gap:16px}}
.attract-card{{background:var(--bg-card);border-radius:var(--r);overflow:hidden;box-shadow:0 2px 12px rgba(45,31,16,0.06);transition:all 0.2s}}
.attract-card:hover{{box-shadow:0 6px 24px rgba(45,31,16,0.1);transform:translateY(-2px)}}
.attract-img-wrap{{overflow:hidden}}
.attract-card img{{width:100%;height:150px;object-fit:cover;display:block;transition:transform 0.3s}}
.attract-card:hover img{{transform:scale(1.05)}}
.attract-info{{padding:16px}}
.attract-info h4{{font-size:var(--ts-md);font-weight:700;color:var(--ink);margin-bottom:2px}}
.attract-en{{font-family:var(--fm);font-size:var(--ts-xs);color:var(--teal);letter-spacing:0.05em;display:block;margin-bottom:6px}}
.attract-info p{{font-size:var(--ts-sm);color:var(--ink-3);line-height:1.6}}
.attract-src{{font-family:var(--fm);font-size:9px;color:var(--ink-4);margin-top:8px;display:block}}

/* ══ Offline ══ */
.off-row{{display:flex;align-items:center;gap:12px;padding:14px 16px;background:var(--bg);border:1px solid var(--div);border-radius:var(--r);margin-bottom:8px;transition:all 0.2s}}
.off-row:hover{{border-color:var(--teal);background:var(--teal-dim);transform:translateX(4px)}}
.off-ico{{width:28px;text-align:center;flex-shrink:0;color:var(--teal)}}
.off-info{{flex:1;min-width:0}}
.off-lbl{{font-size:var(--ts-xs);color:var(--ink-4);font-weight:600}}
.off-val{{font-size:var(--ts-base);font-weight:700;color:var(--ink);margin-top:2px}}
.copy{{flex-shrink:0;padding:8px 14px;min-height:36px;border:2px solid var(--div);border-radius:999px;font-family:var(--fb);font-size:var(--ts-xs);font-weight:700;cursor:pointer;background:var(--bg-card);color:var(--ink-3);transition:all 0.2s;display:inline-flex;align-items:center;gap:4px}}
.copy:hover{{border-color:var(--teal);color:var(--teal)}}
.copy-all{{display:flex;align-items:center;justify-content:center;gap:6px;width:100%;padding:12px;margin-top:12px;border:2px solid var(--teal);border-radius:999px;background:var(--teal-dim);color:var(--teal);font-family:var(--fb);font-size:14px;font-weight:700;cursor:pointer;transition:all 0.2s}}
.copy-all:hover{{background:var(--teal-pale);transform:translateY(-2px);box-shadow:0 4px 12px rgba(13,124,102,0.15)}}

/* ══ Footer ══ */
.footer{{text-align:center;padding:48px 24px;border-top:1px solid var(--div)}}
.footer-brand{{font-family:var(--fd);font-size:var(--ts-xl);letter-spacing:0.12em;color:var(--teal)}}
.footer-tag{{font-family:var(--fm);font-size:var(--ts-xs);letter-spacing:0.12em;text-transform:uppercase;color:var(--ink-4);margin-top:6px}}
.footer-desc{{font-size:var(--ts-sm);color:var(--ink-4);font-weight:300;margin-top:16px}}
.footer-id{{font-family:var(--fm);font-size:var(--ts-xs);color:var(--div);margin-top:8px}}
.footer-heart{{color:var(--coral);margin:0 4px}}

/* ══ Responsive ══ */
@media(max-width:768px){{
  .hero-iata{{font-size:64px}}
  .concl-grid,.cards,.comm-grid{{grid-template-columns:1fr}}
  .hero-stats{{gap:12px}}
  .hero-stat{{min-width:70px;padding:10px 12px}}
}}
@media(max-width:480px){{
  .hero-iata{{font-size:52px}}
  .section{{padding:32px 16px}}
  .attract-grid{{grid-template-columns:1fr}}
}}

/* ══ Reduced motion ══ */
@media(prefers-reduced-motion:reduce){{
  *,*::before,*::after{{animation-duration:0.01ms!important;animation-iteration-count:1!important;transition-duration:0.01ms!important}}
  .photo-strip-track{{animation:none}}
}}
</style>
</head>
<body>

<!-- ═══ TOPBAR ═══ -->
<header class="topbar">
  <div class="topbar-in">
    <div style="display:flex;align-items:center;gap:8px">
      <div class="logo">FLY<em>AI</em></div>
      <span style="width:1px;height:14px;background:var(--div);display:inline-block"></span>
      <span style="font-size:13px;color:var(--ink-3);font-weight:600">转机指引 · DOH</span>
    </div>
    <div class="topbar-r">
      <span class="topbar-meta">有效至 04/16</span>
      <button class="btn btn-o">{IC_COPY} 复制链接</button>
      <button class="btn btn-p">{IC_CAMERA} 截图分享</button>
    </div>
  </div>
</header>

<!-- ═══ HERO ═══ -->
<section class="hero" id="hero">
  <div class="hero-bg" style="background-image:url('{IMG('hero')}')"></div>
  <div class="hero-overlay"></div>
  <div class="hero-content">
    <p class="hero-label">FlyAI Transit Guide</p>
    <p class="hero-greeting">别担心，我们帮你理好了每一步</p>
    <div class="hero-route">
      <span class="hero-iata" id="iata-left">PVG</span>
      <div class="hero-line-wrap">
        <div class="hero-line" id="hero-line"></div>
        <div class="hero-dot" id="hero-dot"></div>
        <span class="hero-via">DOH</span>
      </div>
      <span class="hero-iata" id="iata-right">LHR</span>
    </div>
    <p class="hero-sub"><span class="mono">QR123</span> Hamad International Airport <span class="mono">QR456</span></p>
    <div class="hero-delay"><span class="hero-delay-dot"></span>QR123 入境航班延误约 20 分钟，别急，时间仍然充裕</div>
    <div class="hero-stats">
      <div class="hero-stat"><div class="hero-stat-val teal">3h</div><div class="hero-stat-lbl">转机时间</div></div>
      <div class="hero-stat"><div class="hero-stat-val green">充裕</div><div class="hero-stat-lbl">时间压力</div></div>
      <div class="hero-stat"><div class="hero-stat-val green">免入境</div><div class="hero-stat-lbl">入境要求</div></div>
      <div class="hero-stat"><div class="hero-stat-val amber">直挂</div><div class="hero-stat-lbl">行李</div></div>
    </div>
  </div>
</section>

<!-- ═══ MAIN CONTENT ═══ -->
<main>

<!-- 1. Conclusion -->
<div class="section compact" style="padding-bottom:0">
  <div class="concl-grid" data-anim>
    <div class="concl-card">
      <span class="concl-emoji">{IC_SHIELD}</span>
      <h4>IMMIGRATION</h4>
      <p>DOH 哈马德机场转机无需入境，设有 airside 转机通道，全程不用填表</p>
      <div style="margin-top:10px"><span class="badge b-rule">规则</span></div>
    </div>
    <div class="concl-card">
      <span class="concl-emoji">{IC_PASSPORT}</span>
      <h4>VISA CHECK</h4>
      <p>中国护照持有人可享 96 小时卡塔尔过境免签</p>
      <ul><li>持有效护照</li><li>持已确认的续程机票</li><li>停留不超过 96 小时</li></ul>
      <p class="disc">请以航司柜台/机场官方/出入境管理部门为准</p>
    </div>
  </div>
</div>
<div style="margin-top:32px"><div class="divider thick"></div></div>

<!-- 2. Step Flow -->
<div class="section" id="sec-steps">
  <div class="section-hd" data-anim>
    <h2 class="section-title">跟着走就好</h2>
    <p class="section-sub">TRANSIT STEPS · C18 到达 → B12 出发</p>
    <p class="section-note">一共只有 4 步，全程有指示牌，不会迷路的</p>
  </div>
  {steps_html}
  <p class="sc">via 官方规则 + 旅客经验</p>
</div>
<div class="divider"></div>

<!-- Photo Strip -->
<div class="photo-strip"><div class="photo-strip-track">{filmstrip_html}</div></div>
<div class="divider"></div>

<!-- 3. Airport Map -->
<div class="section" id="sec-map">
  <div class="section-hd" data-anim>
    <h2 class="section-title">机场一目了然</h2>
    <p class="section-sub">TERMINAL MAP · DOH 单航站楼 · 5 Concourse</p>
  </div>
  <div class="map-wrap" data-anim>
    {map_svg}
    <div class="map-legend">
      <span><span class="map-ldot" style="background:#E8F0FA;border:2px solid #5B8DBE"></span>到达 (C)</span>
      <span><span class="map-ldot" style="background:#D1FAE5;border:2px solid #0D7C66"></span>安检</span>
      <span><span class="map-ldot" style="background:rgba(13,124,102,0.08);border:2px solid #0D7C66"></span>出发 (B)</span>
    </div>
    <div class="map-note">哈马德机场是单航站楼设计，转机全程在同一栋楼内完成</div>
  </div>
</div>
<div class="divider"></div>

<!-- 4+5. Queue & Budget -->
<div class="section" id="sec-queue">
  <div class="section-hd" data-anim>
    <h2 class="section-title">时间很充裕</h2>
    <p class="section-sub">QUEUE & TIME BUDGET · 实时排队预估 + 时间分配</p>
  </div>
  <div class="cards" data-anim>
    <div>
      <div class="card card--queue" style="margin-bottom:16px">
        <div class="card-hd">
          <span class="card-lbl">{IC_SEARCH} 转机安检</span>
          <div><span class="card-val">15</span><span class="card-unit">min</span></div>
        </div>
        <div class="qbar-trk"><div class="qbar-fill" style="width:50%"></div></div>
        <div class="qbar-labels"><span>畅通</span><span>中等</span><span>拥挤</span></div>
        <div style="margin-top:8px"><span class="badge b-rule">规则</span> <span class="sc" style="display:inline;margin:0">via flightqueue.com</span></div>
      </div>
      <div class="card card--queue">
        <div class="card-hd">
          <span class="card-lbl">{IC_PASSPORT} 入境审查</span>
          <div><span class="card-val" style="color:var(--sage)">0</span><span class="card-unit">min</span></div>
        </div>
        <p style="font-size:15px;color:var(--ink-2);margin-top:4px">转机不需要入境，直接走转机通道就好</p>
        <div style="margin-top:8px"><span class="badge b-rule">规则</span></div>
      </div>
    </div>
    <div class="card card--budget">
      <div class="card-hd"><span class="card-lbl">时间预算</span><span style="font-family:var(--fm);font-size:var(--ts-xs);color:var(--sage)">180 min</span></div>
      <div class="bar-row"><div class="bar-head"><span class="bar-lbl">总转机时间</span><span class="bar-val">180 min</span></div><div class="bar-trk"><div class="bar-fill f-ink" style="width:100%"></div></div></div>
      <div class="bar-row"><div class="bar-head"><span class="bar-lbl">最短中转 <span class="bar-ref">MCT</span></span><span class="bar-val">60 min</span></div><div class="bar-trk"><div class="bar-fill f-sky" style="width:33%"></div></div></div>
      <div class="bar-row"><div class="bar-head"><span class="bar-lbl">实际所需</span><span class="bar-val">55 min</span></div><div class="bar-trk"><div class="bar-fill f-teal" style="width:31%"></div></div></div>
      <div class="bar-row"><div class="bar-head"><span class="bar-lbl">富余时间</span><span class="bar-val green">+125 min</span></div><div class="bar-trk"><div class="bar-fill f-sage" style="width:69%"></div></div></div>
      <p class="budget-note">你有整整 2 小时多的富余时间，安检后可以逛逛免税店、喝杯咖啡，完全不用赶</p>
      <p class="sc"><span class="badge b-rule" style="vertical-align:middle">规则</span> via dohahamadairport.com</p>
    </div>
  </div>
</div>
<div class="divider"></div>

<!-- 6. Baggage -->
<div class="section" id="sec-baggage">
  <div class="section-hd" data-anim>
    <h2 class="section-title">行李不用管</h2>
    <p class="section-sub">BAGGAGE · 直挂状态确认</p>
  </div>
  <div data-anim>
    <div class="verdict">
      <div class="verdict-ic">{IC_CHECK}</div>
      <div>
        <div class="verdict-main">THROUGH CHECK</div>
        <div class="verdict-sub">行李小票终点为 LHR（最终目的地），同航司 QR 联程票，行李会自动转到下一班飞机</div>
      </div>
    </div>
    <div class="conf"><div class="conf-bar on"></div><div class="conf-bar"></div><div class="conf-bar"></div><span class="conf-txt">判断等级 1 · 规则确认（高可信度）</span></div>
    <div style="display:flex;align-items:center;gap:8px;margin:12px 0">
      <span style="font-size:15px;color:var(--ink-3)">行李小票终点</span>
      <span class="tag-code">LHR</span>
      <span style="font-size:12px;color:var(--ink-4)">· 非联运</span>
    </div>
    <img class="baggage-img" src="{IMG('baggage_tag')}" alt="行李小票示例" loading="lazy">
    <button class="tip-btn" onclick="toggleTip()"><span>{IC_LUGGAGE} 怎么确认行李有没有直挂？</span>{IC_DOWN}</button>
    <div class="tip-content" id="tip-content">
      <div class="tip-step"><span class="tn">1</span>找到托运行李时收到的行李小票（贴在登机牌背面或单独条形码纸）</div>
      <div class="tip-step"><span class="tn">2</span>查看小票上的三字码序列（如 PVG → DOH → LHR）</div>
      <div class="tip-step"><span class="tn">3</span>若最后一个三字码是最终目的地 LHR → 恭喜，行李直挂了</div>
      <div class="tip-step"><span class="tn">4</span>若三字码止于 DOH → 需在中转行李转盘取回再托运</div>
      <div class="confirm-box"><strong>简单一句话：</strong>看行李小票上最后的三字码，是 LHR 就放心，是 DOH 就要取行李重新托运</div>
    </div>
    <p class="sc">via 卡塔尔航空联程行李政策 · <span class="badge b-rule" style="display:inline-flex;vertical-align:middle">规则</span></p>
  </div>
</div>
<div class="divider"></div>

<!-- 7. Communication Phrases -->
<div class="section" id="sec-comm">
  <div class="section-hd" data-anim>
    <h2 class="section-title">有用的话术</h2>
    <p class="section-sub">COMMUNICATION · 转机 4 场景常用表达</p>
    <p class="section-note">不会英语也没关系，指着给工作人员看就行</p>
  </div>
  <div class="comm-grid" data-anim>{comm_html}</div>
</div>
<div class="divider"></div>

<!-- 8. Local Entertainment -->
<div class="section" id="sec-explore">
  <div class="section-hd" data-anim>
    <h2 class="section-title">多哈值得一逛</h2>
    <p class="section-sub">LOCAL HIGHLIGHTS · 96 小时免签，时间充裕可以出去转转</p>
  </div>
  <p style="font-size:var(--ts-sm);color:var(--ink-3);margin-bottom:16px" data-anim>以下景点距机场 30–50 分钟车程，适合长转机或停留探索</p>
  <div class="attract-grid" data-anim>{attractions_html}</div>
</div>
<div class="divider"></div>

<!-- 9. Offline Pack -->
<div class="section compact" id="sec-offline">
  <div class="section-hd" data-anim>
    <h2 class="section-title">存好这些信息</h2>
    <p class="section-sub">OFFLINE PACK · 关键联系方式 · 截图备用</p>
  </div>
  <div data-anim>
    <div class="off-row">
      <div class="off-ico">{IC_PHONE}</div>
      <div class="off-info"><div class="off-lbl">Qatar Airways 客服热线</div><div class="off-val">+974 4023 0000</div></div>
      <button class="copy" onclick="copyText(this,'+974 4023 0000')">{IC_COPY} 复制</button>
    </div>
    <div class="off-row">
      <div class="off-ico">{IC_INFO}</div>
      <div class="off-info"><div class="off-lbl">机场问讯台</div><div class="off-val">到达厅问讯台 / 转机安检旁服务台</div></div>
      <button class="copy" onclick="copyText(this,'到达厅问讯台 / 转机安检旁服务台')">{IC_COPY} 复制</button>
    </div>
    <div class="off-row">
      <div class="off-ico">{IC_WIFI}</div>
      <div class="off-info"><div class="off-lbl">免费 Wi-Fi</div><div class="off-val">HIA Free WiFi（无需密码，全航站楼覆盖）</div></div>
      <button class="copy" onclick="copyText(this,'HIA Free WiFi')">{IC_COPY} 复制</button>
    </div>
    <button class="copy-all" onclick="copyAll()">{IC_COPY} 一键复制全部离线信息</button>
    <div style="text-align:center;margin-top:14px;padding-top:10px;border-top:1px dashed var(--div-s);font-size:11px;color:var(--ink-4)">建议截图保存 · 没有网也能用</div>
  </div>
</div>

<!-- Bon Voyage -->
<div style="text-align:center;padding:36px 0" data-anim>
  <p style="font-family:var(--fd);font-size:28px;color:var(--teal);letter-spacing:0.05em">{IC_PLANE} 祝旅途愉快！</p>
  <p style="font-size:var(--ts-sm);color:var(--ink-4);margin-top:8px;font-style:italic">一路顺风，伦敦见</p>
</div>
<div class="divider thick"></div>
</main>

<!-- ═══ FOOTER ═══ -->
<footer class="footer">
  <div class="footer-brand">FLYAI TRANSIT</div>
  <div class="footer-tag">Your journey, warmly guided <span class="footer-heart">&hearts;</span></div>
  <p class="footer-desc">智能中转指南 · 为中国旅客定制 · 仅供参考，请以机场及航司官方为准</p>
  <p class="footer-id">Plan ID: doh-demo · Expires: 2026-04-16T10:00:00Z</p>
</footer>

<script>
gsap.registerPlugin(ScrollTrigger);
var rm=window.matchMedia('(prefers-reduced-motion:reduce)').matches;

if(!rm){{
  gsap.from('#iata-left',{{x:-80,opacity:0,duration:0.9,ease:'power3.out',delay:0.5}});
  gsap.from('#iata-right',{{x:80,opacity:0,duration:0.9,ease:'power3.out',delay:0.5}});
  gsap.to('#hero-line',{{width:window.innerWidth>=768?200:120,duration:0.9,ease:'power2.out',delay:0.8}});
  gsap.from('#hero-dot',{{scale:0,opacity:0,duration:0.6,ease:'elastic.out(1,0.5)',delay:1.3}});
  gsap.from('.hero-label',{{y:20,opacity:0,duration:0.6,delay:0.3}});
  gsap.from('.hero-greeting',{{y:20,opacity:0,duration:0.7,delay:0.5}});
  gsap.from('.hero-sub',{{y:20,opacity:0,duration:0.5,delay:1.1}});
  gsap.from('.hero-delay',{{y:20,opacity:0,duration:0.5,delay:1.2}});
  gsap.from('.hero-stat',{{y:30,opacity:0,duration:0.6,stagger:0.12,delay:1.5,ease:'back.out(1.4)'}});
}}

document.querySelectorAll('[data-anim]').forEach(function(el){{
  gsap.from(el,{{
    scrollTrigger:{{trigger:el,start:'top 85%',toggleActions:'play none none none'}},
    y:30,opacity:0,duration:0.7,ease:'power2.out'
  }});
}});

document.querySelectorAll('.bar-fill').forEach(function(bar){{
  var w=bar.style.width;
  bar.style.width='0';
  ScrollTrigger.create({{
    trigger:bar,start:'top 85%',
    onEnter:function(){{gsap.to(bar,{{width:w,duration:1.2,ease:'power2.out'}})}}
  }});
}});

function toggleTip(){{
  var c=document.getElementById('tip-content');
  c.style.display=c.style.display==='none'||c.style.display===''?'block':'none';
}}
function copyText(btn,text){{
  navigator.clipboard.writeText(text).then(function(){{
    var orig=btn.innerHTML;btn.innerHTML='{IC_CHECK} 已复制';btn.style.color='var(--sage)';btn.style.borderColor='var(--sage)';
    setTimeout(function(){{btn.innerHTML=orig;btn.style.color='';btn.style.borderColor=''}},1500);
  }});
}}
function copyAll(){{
  var t='Qatar Airways: +974 4023 0000\\n机场问讯台: 到达厅问讯台 / 转机安检旁服务台\\nWi-Fi: HIA Free WiFi';
  navigator.clipboard.writeText(t).then(function(){{
    var btn=document.querySelector('.copy-all');var orig=btn.innerHTML;btn.innerHTML='{IC_CHECK} 已复制全部';btn.style.background='var(--sage-bg)';btn.style.color='var(--sage)';btn.style.borderColor='var(--sage)';
    setTimeout(function(){{btn.innerHTML=orig;btn.style.background='';btn.style.color='';btn.style.borderColor=''}},1500);
  }});
}}
</script>
</body>
</html>'''
    return html


# ═══════════════════════════════════════════════════════════════════
# MAIN
# ═══════════════════════════════════════════════════════════════════

if __name__ == '__main__':
    out_a = os.path.join(DIR, 'visual-v2-uiux-a.html')
    out_b = os.path.join(DIR, 'visual-v2-uiux-b.html')

    print('Generating Version A (Professional Rational)...')
    html_a = generate_a()
    with open(out_a, 'w', encoding='utf-8') as f:
        f.write(html_a)
    print(f'  → {out_a} ({len(html_a):,} chars)')

    print('Generating Version B (Emotional Warm)...')
    html_b = generate_b()
    with open(out_b, 'w', encoding='utf-8') as f:
        f.write(html_b)
    print(f'  → {out_b} ({len(html_b):,} chars)')

    print('Done!')
