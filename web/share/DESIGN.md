# FlyAI Transit Share — Design System

> **Style:** Cinematic Widescreen Light
> **Generated:** 2026-04-11

---

## Typography

| Token    | Size  | Usage                        | Font Stack                                  |
|----------|-------|------------------------------|---------------------------------------------|
| `--ts-xs`  | 10px  | Labels, captions             | —                                           |
| `--ts-sm`  | 12px  | Badges, meta                 | —                                           |
| `--ts-base`| 14px  | Body text                    | —                                           |
| `--ts-md`  | 16px  | Card labels, emphasis        | —                                           |
| `--ts-lg`  | 20px  | Card titles, h3              | —                                           |
| `--ts-xl`  | 28px  | Section subtitles            | —                                           |
| `--ts-2xl` | 48px  | Section titles               | —                                           |
| Hero IATA  | 96–140px | Hero route codes          | —                                           |

### Font Stacks

| Role    | Variable | Fonts                                          |
|---------|----------|-------------------------------------------------|
| Display | `--fd`   | Bebas Neue, Arial Black, sans-serif             |
| Body    | `--fb`   | Barlow Semi Condensed, Helvetica Neue, sans-serif|
| Data    | `--fm`   | Roboto Mono, Courier New, monospace             |

---

## Color Palette

### Surfaces
| Token         | Hex       | Usage                   |
|---------------|-----------|-------------------------|
| `--bg`        | `#F8F5EF` | Page background         |
| `--bg-card`   | `#FFFFFF` | Card background         |
| `--bg-warm`   | `#F0EBE2` | Warm tint, progress bar track |
| `--bg-dark`   | `#0A0A0A` | Hero overlay, dark UI   |

### Ink (Text)
| Token     | Hex       | Usage          |
|-----------|-----------|----------------|
| `--ink`   | `#1A1715` | Primary text   |
| `--ink-2` | `#3A3530` | Body text      |
| `--ink-3` | `#6E655C` | Secondary text |
| `--ink-4` | `#9E9590` | Caption text   |

### Accent
| Token         | Hex / Value                    | Usage              |
|---------------|--------------------------------|--------------------|
| `--gold`      | `#946A10`                      | Primary accent (4.5:1 on --bg) |
| `--gold-b`    | `#E8B82E`                      | Bright gold        |
| `--gold-dim`  | `rgba(212,160,32,0.15)`        | Gold hover bg      |
| `--gold-pale` | `#FDF5DC`                      | Gold pale bg       |
| `--sage`      | `#3D8B4C`                      | Success / baggage OK |
| `--sage-bg`   | `rgba(61,139,76,0.08)`         | Sage background    |
| `--amber`     | `#C08D16`                      | Warning / experience |
| `--amber-bg`  | `rgba(192,141,22,0.08)`        | Amber background   |

### Structure
| Token      | Hex       | Usage               |
|------------|-----------|----------------------|
| `--div`    | `#DDD6CC` | Divider lines        |
| `--div-s`  | `#E8E2D8` | Soft divider / border|

---

## Card Border Differentiation

Each card type has a unique visual treatment to avoid uniform AI slop:

| Card Type        | Border                                  |
|------------------|-----------------------------------------|
| Queue cards      | `border-top: 3px solid var(--gold)`     |
| Budget card      | `border-top: 3px solid var(--gold-b)`   |
| Conclusion cells | `border-bottom: 2px solid var(--gold)`  |
| Step content     | `border-left: 2px solid var(--div)` (gray) |
| Baggage verdict  | `border-left: 4px solid var(--sage)` (green) |
| Offline          | No border decoration                    |

---

## Layout

- **Max content width:** 860px
- **Section padding:** 48px vertical, 24px horizontal
- **Compact section:** 32px vertical
- **Hero:** Full viewport height, dark cinematic overlay
- **Queue + Budget:** Side-by-side on md+ (`grid-cols-2`)
- **Conclusion:** 2-column grid on sm+

### Breakpoints
| Breakpoint | Width  | Changes                         |
|------------|--------|---------------------------------|
| Mobile     | < 640px | Single column, smaller type     |
| Tablet     | 768px  | Hero IATA 140px, wider route line |
| Desktop    | 1280px | Content comfortably within 860px |

---

## Animations

All animations respect `prefers-reduced-motion: reduce`.

| Animation        | CSS Keyframe       | Usage                              |
|------------------|--------------------|------------------------------------|
| Hero IATA slide  | `slideL` / `slideR`| IATA codes enter from sides        |
| Route line draw  | `drawLine`         | Gold line grows from center        |
| DOH dot pulse    | `dotGlow`          | Transit hub pulses                 |
| Step numbers     | `slamIn`           | Numbers slam in with overshoot     |
| Queue digits     | `flipIn`           | Digits flip from bottom            |
| Budget bars      | `barFill`          | Bars animate to width              |
| Gold shimmer     | `shimmer`          | Shimmer on queue progress bars     |
| Section dividers | `divGrow`          | Dividers scale from center         |
| Photo strip      | `filmScroll`       | Continuous horizontal scroll       |
| Scroll reveal    | `slideUp` / `fadeUp` | Elements appear on scroll        |
| Delay pulse      | `delayPulse`       | Delay badge dot pulses             |
| Hero zoom        | `heroZoom`         | Background image slow zoom         |

---

## Bilingual Strategy

- **Chinese:** Primary labels, descriptions, section titles
- **English:** Mono uppercase subtitles, badge labels, IATA codes, data values
- **Display font (Bebas Neue):** Used for IATA codes, section titles, verdict labels
- **Mono font (Roboto Mono):** Used for data, timestamps, tracking labels

---

## Source Badge

Three states based on `source_type` field:

| Type       | Label | Colors                          |
|------------|-------|---------------------------------|
| `rule`     | 规则  | Green dot, sage bg, sage text   |
| `experience` | 经验 | Amber dot, amber bg, amber text |
| `unknown`  | 未知  | Gray dot, warm bg, muted text   |

---

## DOH Airport Images

10 images in `public/images/doh/`:
- `hero-banner.jpg` — Hero background (1920x1080)
- `departures.jpg`, `lounges.jpg`, `shop.jpg`, `dine.jpg`, `relax.jpg`, `discover.jpg`, `hotel.jpg`, `arrivals.jpg`, `services.jpg`
- All used in the photo strip filmstrip
