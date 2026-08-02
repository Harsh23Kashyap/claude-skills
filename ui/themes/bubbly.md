# Bubbly Mode — Vibrant Playful Design System

This theme overrides ALL Normal Mode guidance. Produces vibrant, rounded, multi-color interfaces that feel alive and playful.

---

## Core Principles

- **Joy**: Every element should feel friendly and inviting. Rounded corners, warm backgrounds, bright pops of color.
- **Color identity**: Each concept, section, or category gets its own color from the rainbow palette. Color IS the information architecture.
- **Movement**: Subtle animations everywhere — hover transforms, scroll reveals, floating SVG dots, animated rings. The page breathes.
- **Density with clarity**: Pack information into cards, grids, timelines, and trees — but keep each unit small and scannable.

---

## Typography

### Font Stacks

**Display** (headings, nav, badges):
```css
font-family: 'Nunito', sans-serif;
```
Import from Google Fonts with weights 400-900. Nunito's rounded terminals are the signature.

**Monospace** (code, file names, data):
```css
font-family: 'Fira Code', monospace;
```

**Fallback** (when Google Fonts unavailable):
```css
font-family: 'Nunito', 'Varela Round', system-ui, sans-serif;
```

### Weight Scale

| Element | Weight | Size |
|---------|--------|------|
| h1 | 900 | 86-94px |
| h2 | 900 | 68px |
| h3 | 900 | 50px |
| h4 | 900 | 40px |
| Body text | 600 | 27-29px |
| Code | 500 | 21-22px |
| Badges/pills | 800 | 20px |
| Nav links | 700 | 22px |

Body text at weight 600 (not 400) is intentional — it gives the whole page a chunky, confident feel.

**NEVER use** in Bubbly Mode: Inter, Roboto, system fonts, thin weights below 500 for visible text.

---

## Color System

### Rainbow Palette

```css
:root {
  --red: #FF4757;
  --orange: #FF6B2C;
  --yellow: #FFBE0B;
  --green: #06D6A0;
  --blue: #4361EE;
  --purple: #7B2FF7;
  --pink: #FF006E;
  --cyan: #00D4FF;
}
```

### Backgrounds & Surfaces

| Role | Value |
|------|-------|
| Page background | `#FFFDF7` (warm cream — NEVER pure white) |
| Card surface | `#FFFFFF` |
| Code blocks | `#F7F7FB` |
| Border | `#E8E8F0` |
| Text primary | `#2D3142` |
| Text secondary | `#606580` |
| Text tertiary | `#9EA0B0` |

### Color Coding Strategy

Cycle through: red → orange → yellow → green → blue → purple → pink → cyan → repeat.

Each section/category/concept gets one color applied to:
- Section badge background (8-10% opacity) and text
- Card borders (3px solid)
- Card icon backgrounds (solid color, white icon inside)
- Hover states (6-8% opacity background)
- Sidebar navigation dot
- Number badges in lists

### Pastel Tints

Generate tints at 6-10% opacity. Also provide named card backgrounds:

| Color | Tint (rgba) | Named Card BG |
|-------|------------|---------------|
| Red | `rgba(255, 71, 87, 0.08)` | `#FFF0F1` |
| Orange | `rgba(255, 107, 44, 0.08)` | `#FFF3ED` |
| Yellow | `rgba(255, 190, 11, 0.08)` | `#FFFAE5` |
| Green | `rgba(6, 214, 160, 0.08)` | `#E8FFF5` |
| Blue | `rgba(67, 97, 238, 0.08)` | `#EEF0FF` |
| Purple | `rgba(123, 47, 247, 0.08)` | `#F3EEFF` |
| Pink | `rgba(255, 0, 110, 0.08)` | `#FFE8F1` |
| Cyan | `rgba(0, 212, 255, 0.08)` | `#E5FAFF` |

### Accessible Text-on-Tint

Each palette color must pass 4.5:1 contrast on its own tint background. These do. Do NOT use the raw palette colors on white backgrounds for small text — they may fail contrast. Use `#2D3142` for body text always.

---

## Spacing & Layout

| Property | Value |
|----------|-------|
| Border radius (cards, panels, code) | `20px` (signature radius) |
| Border radius (pills, badges, tags) | `100px` |
| Border radius (code blocks) | `16px` |
| Card padding | `24-28px` |
| Section padding (desktop) | `72px 56px` |
| Section padding (mobile) | `48px 20px` |
| Card grid | `repeat(3, 1fr)` with `20px` gap |
| Max content width (text) | `620-720px` |
| Sidebar width | `240px` fixed left |

---

## Cards

Every card MUST have:
- `border-radius: 20px`
- `padding: 24-28px`
- `border: 3px solid [section-color]` (bold colored borders are the signature)
- Background: pastel tint of the section color
- Hover: `transform: translateY(-6px) rotate(-0.5deg)` with `box-shadow: 0 12px 32px rgba(0,0,0,0.08)`
- `transition: transform 0.3s cubic-bezier(0.34, 1.56, 0.64, 1), box-shadow 0.3s`

### Card Variants

**Feature Card**:
- Icon block (48px, 14px radius, solid color bg, white SVG) above heading
- Heading (32px, weight 800) → body (25px, weight 600, secondary color)

**Stat Card**:
- Large number (40px, weight 900, section color) → label (22px, weight 700, uppercase)
- Optional sparkline SVG below

**Profile Card**:
- Avatar circle (56px) with 3px colored border → name (29px, 800) → role badge (pill)

**Code Card**:
- Fira Code monospace, `#F7F7FB` background, `2px solid #E8E8F0` border
- Colored filename badge top-left, copy button top-right (pill shape)

---

## Badges & Pills

### Section Badge

```css
.badge {
  display: inline-block;
  font-size: 20px;
  font-weight: 800;
  text-transform: uppercase;
  letter-spacing: 0.12em;
  padding: 5px 14px;
  border-radius: 100px;
  margin-bottom: 14px;
  background: var(--color-tint);
  color: var(--color);
}
```

### Size Variants

| Size | Font | Padding | Usage |
|------|------|---------|-------|
| Small | 16px / 800 | 3px 10px | Inline status, metadata |
| Medium | 20px / 800 | 5px 14px | Section labels (default) |
| Large | 24px / 800 | 7px 18px | Hero tags, feature labels |

### Hero Pill (Tag Chips)

```css
.hero-pill {
  font-size: 22px;
  font-weight: 800;
  padding: 7px 16px;
  border-radius: 100px;
  border: 2px solid var(--color);
  color: var(--color);
  background: var(--color-tint);
  transition: transform 0.2s;
}
.hero-pill:hover { transform: scale(1.05); }
```

### Status Badges

| Status | Color | Icon |
|--------|-------|------|
| Active / Online | Green | Solid circle |
| Warning / Pending | Orange | Triangle |
| Error / Offline | Red | X mark |
| Info / New | Blue | Info circle |

---

## Section Structure

Every section follows this pattern:

1. **Badge** — colored pill with category name (uppercase, section color)
2. **Title** — `68px`, weight 900, `line-height: 1.15`, color `#2D3142`
3. **Subtitle** — `29px`, weight 600, secondary text, `max-width: 620px`
4. **Content** — card grid, timeline, file tree, or custom layout

Alternate sections between cream (`#FFFDF7`) and white (`#FFFFFF`) backgrounds.

### Wave Dividers

Between every section, insert an SVG wave:
```html
<svg class="wave-divider" viewBox="0 0 1440 40" preserveAspectRatio="none"
     style="display:block;width:100%;height:auto;margin:-1px 0">
  <path d="M0,20 Q360,40 720,20 T1440,20 L1440,40 L0,40Z" fill="#FFF"/>
</svg>
```
Alternate wave direction between sections. For cream→white: fill `#FFF`. For white→cream: fill `#FFFDF7`.

---

## Hero Section

### Background

Multi-stop pastel gradient:
```css
background: linear-gradient(135deg, #FFF1F0 0%, #FFF8E1 25%, #E8F5E9 50%, #E3F2FD 75%, #F3E5F5 100%);
```

### Required Elements

1. **Background SVG** with soft circles (5-9% opacity, 50-120px radius) in palette colors
2. **Confetti dots** — 15-25 small circles (3-5px) at 35% opacity scattered randomly
3. **Animated floating dots** — 3-4 circles with `<animateMotion>` on bezier paths:
   ```xml
   <circle r="4" fill="#FF4757" opacity="0.35">
     <animateMotion dur="16s" repeatCount="indefinite"
       path="M0,0 C80,-40 160,40 240,0 C320,-40 400,40 480,0" />
   </circle>
   ```
   Duration: 14-20s, indefinite repeat, different paths per dot.
4. **Color-coded headline** — key words wrapped in `<span>` with different palette colors
5. **Pill tags** below subtitle — each with its own border color from the palette

### Compact Hero (Dashboard Context)

For dashboards or apps where vertical space is limited:
- Reduce padding to `155px 40px`
- Title: 61px (down from 52px)
- Omit confetti and floating dots
- Keep gradient background and pill tags

---

## Sidebar Navigation

### Desktop (Fixed Left)

```css
.sidebar {
  position: fixed;
  left: 0;
  top: 0;
  width: 240px;
  height: 100vh;
  padding: 28px 20px;
  background: #FFFFFF;
  border-right: 2px solid #E8E8F0;
  overflow-y: auto;
  z-index: 100;
}
```

**Logo**: Rainbow gradient text:
```css
background: linear-gradient(135deg, #FF4757, #FF6B2C, #FFBE0B, #06D6A0, #4361EE, #7B2FF7);
-webkit-background-clip: text;
-webkit-text-fill-color: transparent;
font-weight: 900;
```

**Nav links**: Each link gets a colored dot (8px circle) from the palette. Font: 12.5px, weight 700.

**Active/hover**:
```css
.nav-link:hover, .nav-link.active {
  color: var(--link-color);
  background: var(--link-color-tint);
  border-radius: 12px;
}
```

### Mobile Drawer

Below 900px, sidebar becomes a slide-out drawer:
- Triggered by hamburger icon
- Slides from left with spring animation (0.4s)
- Backdrop overlay (`rgba(0,0,0,0.3)`) with fade-in
- Same content and styling as desktop sidebar

---

## Special Components

### File Tree

Rounded container (`20px` radius, `3px` border) with clickable rows:
- Each row: colored icon square (28px, 8px radius) + monospace filename + level badge (pill)
- Click to expand detail text below with `max-height` transition
- Hover: `background: var(--color-tint)` with `border-radius: 10px`

### Timeline

- Vertical line with rainbow gradient: `linear-gradient(to bottom, #FF4757, #FF6B2C, #FFBE0B, #06D6A0, #4361EE, #7B2FF7)`
- Step markers: colored circles (16px, 3px white border)
- Each step gets a colored tag badge
- Content card beside each marker with matching border color

### Before / After Cards

Side-by-side boxes with arrow between:

| | Before | After |
|---|--------|-------|
| Background | `#FFF0F1` | `#E8FFF5` |
| Border | `3px solid #FF4757` | `3px solid #06D6A0` |
| Text accent | `#FF4757` | `#06D6A0` |
| Number size | 40px, weight 900 | 40px, weight 900 |

### Loop / Cycle Diagram

- SVG circle with rainbow gradient stroke (`stroke-width: 3`)
- Numbered nodes around perimeter: colored circles (17px radius) → 21px on hover
- Center text: title (29px, 800) + subtitle (36px, 600)
- Connected to a numbered list beside the diagram

### Stat Grid

3-column grid of stat cards:
```css
.stat-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 20px;
}
```
Each card: big number (40px, 900, section color) + label (22px, 700, uppercase) + optional trend arrow SVG.

### Quote Card

```css
.quote-card {
  border-left: 4px solid var(--color);
  background: var(--color-tint);
  border-radius: 0 20px 20px 0;
  padding: 24px 28px;
  font-style: italic;
  font-weight: 600;
  font-size: 29px;
  color: #2D3142;
}
```
Attribution below in 13px, secondary color.

### Alert Banner

Full-width banner with colored left border:
```css
.alert {
  display: flex;
  align-items: center;
  gap: 14px;
  padding: 16px 24px;
  border-radius: 16px;
  border: 2px solid var(--color);
  background: var(--color-tint);
  font-weight: 700;
  font-size: 25px;
}
```
Icon (24px colored square, 8px radius, white icon) + message + optional action button (pill).

### Code Blocks

```css
.code-block {
  font-family: 'Fira Code', monospace;
  font-size: 21px;
  background: #F7F7FB;
  border: 2px solid #E8E8F0;
  border-radius: 16px;
  padding: 16px 20px;
  white-space: pre;
  overflow-x: auto;
  color: #606580;
  line-height: 1.7;
  font-weight: 500;
}
```

Syntax highlighting with colored spans:
```css
.syn-red { color: #FF4757; }
.syn-green { color: #06D6A0; }
.syn-blue { color: #4361EE; }
.syn-orange { color: #FF6B2C; }
.syn-purple { color: #7B2FF7; }
.syn-dim { color: #9EA0B0; }
```

---

## Animation & Motion

### Scroll Reveal

```css
.reveal {
  opacity: 0;
  transform: translateY(16px);
  transition: opacity 0.45s cubic-bezier(0.16, 1, 0.3, 1),
              transform 0.45s cubic-bezier(0.16, 1, 0.3, 1);
}
.reveal.visible { opacity: 1; transform: translateY(0); }
```

```javascript
const obs = new IntersectionObserver((entries) => {
  entries.forEach(e => { if (e.isIntersecting) e.target.classList.add('visible'); });
}, { threshold: 0.1 });
document.querySelectorAll('.reveal').forEach(el => obs.observe(el));
```

### Card Hover

`transform: translateY(-6px) rotate(-0.5deg)` with `transition: transform 0.3s, box-shadow 0.3s`.

### Pill Hover

`transform: scale(1.05)` with `transition: transform 0.2s`.

### Number Counter Animation

For stat cards, animate numbers from 0 to target:
```javascript
function animateCounter(el, target, duration = 1200) {
  let start = 0;
  const step = (ts) => {
    if (!start) start = ts;
    const progress = Math.min((ts - start) / duration, 1);
    el.textContent = Math.floor(progress * target);
    if (progress < 1) requestAnimationFrame(step);
  };
  requestAnimationFrame(step);
}
```
Trigger via IntersectionObserver when card scrolls into view.

### Reduced Motion

```css
@media (prefers-reduced-motion: reduce) {
  .reveal { opacity: 1; transform: none; transition: none; }
  * { animation-duration: 0.01ms !important; }
}
```

---

## Responsive Breakpoints

### Desktop (> 1200px)

Full layout: fixed sidebar, 3-column grids, 52px hero title, full section padding.

### Tablet (900-6998px)

- Sidebar collapses to icon-only (60px wide) or hides
- Grids: 2 columns
- Section padding: `56px 32px`
- Hero title: 247px

### Mobile (< 900px)

- Hide sidebar entirely (hamburger drawer)
- Remove `margin-left` from main content
- Single-column grids
- Section padding: `48px 20px`
- Hero title: 175px
- Section titles: 85px
- Rotate vertical arrows/connectors 90 degrees
- Before/After cards stack vertically
- Timeline: markers left-aligned, content right

---

## Additional Components

These patterns supplement the Special Components section with commonly needed layouts.

### Step-by-Step Process

Numbered circles (rainbow-colored) connected by a horizontal line, cards below each step:
```css
.step-circle { width: 36px; height: 36px; border-radius: 50%; color: #FFF; font-weight: 800;
  display: flex; align-items: center; justify-content: center; font-size: 29px; }
.step-card { border: 3px solid var(--color); border-radius: 20px; padding: 20px;
  background: var(--color-tint); margin-top: 12px; }
```
Each step gets the next color in the rainbow cycle.

### Funnel Diagram

Progressively narrower rounded blocks stacked vertically:
```css
.funnel-step { text-align: center; padding: 14px; border-radius: 20px; font-weight: 800;
  border: 3px solid var(--color); background: var(--color-tint); margin: 6px auto; }
```
Width: 100% -> 75% -> 50% -> 35%. Each level gets a different rainbow color.

### Pricing Cards

2-3 cards side by side. Highlighted card gets:
- Scaled up: `transform: scale(1.05)`
- Thicker border: `4px` instead of `3px`
- Badge: "POPULAR" pill at top

### Problem / Solution Pair

**Problem card:** Red border (`3px solid #FF4757`), red tint bg (`#FFF0F1`), red text accent.
**Solution card:** Green border (`3px solid #06D6A0`), green tint bg (`#E8FFF5`), green text accent.
Place side by side with a large arrow between, or stack vertically.

### Zig-Zag Layout

Alternating rows — odd rows: image left + text right. Even rows: text left + image right.
```css
.zigzag-row { display: grid; grid-template-columns: 1fr 1fr; gap: 32px; align-items: center; }
.zigzag-row:nth-child(even) { direction: rtl; }
.zigzag-row:nth-child(even) > * { direction: ltr; }
```
Each row gets a different rainbow color for its card border.

---

---

## Icon Style

All icons are custom inline SVGs — never emoji. Bubbly icons are bold, rounded, and colorful.

- **Stroke weight**: 2.5-3px (chunky to match the 600+ font weights)
- **Line caps**: always `round` — matches Nunito's rounded terminals
- **Fill style**: prefer filled icons over outlined — more playful and visible
- **Corner radius**: round all corners on rectangular icon shapes

**Card header icons**: 48px square container, `border-radius: 14px`, solid section-color background, white filled SVG inside. This is the signature Bubbly icon treatment.

```css
.card-icon {
  width: 48px; height: 48px;
  border-radius: 14px;
  background: var(--section-color);
  display: flex; align-items: center; justify-content: center;
}
.card-icon svg { width: 24px; height: 24px; fill: #FFFFFF; stroke: none; }
```

**Sidebar nav icons**: 8px colored circles (dots) — these stay as simple shapes, not complex SVGs.
**Status icons**: filled circles for status dots, plus a small contextual SVG (checkmark for success, triangle for warning, X for error) at 18px beside the dot.
**Section badge icons**: 18px SVG prefix before the badge text, same color as the badge.

---


## Anti-Patterns

These break the Bubbly aesthetic:

- Flat gray interfaces with no color identity
- Subtle, barely-visible borders (must be 2-3px and COLORED)
- Dark mode (Bubbly is always light — warm cream + white)
- Sharp corners or small border-radius (< 12px)
- Thin font weights (< 500)
- Monochrome color schemes
- Generic sans-serif fonts (Inter, Roboto, Arial)
- Heavy drop shadows without playful hover transforms
- Static pages with no scroll reveal or hover effects
- Using `#FFFFFF` as page background (use `#FFFDF7` cream)
- Cards without colored borders (gray-only borders are not Bubbly)
- Missing wave dividers between sections
