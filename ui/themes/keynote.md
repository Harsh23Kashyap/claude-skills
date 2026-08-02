# Keynote Mode — Technical Presentation Design System

This theme produces information-dense, fact-driven HTML slide decks for engineering audiences. Architecture reviews, design proposals, roadmaps, SDLC flows. Every slide communicates with boxes, arrows, bullets, tables, and diagrams — not marketing fluff.

Output: a single self-contained HTML file. Arrow keys + scroll navigate between slides. Dot indicators on the side. F for fullscreen. Escape for overview grid.

---

## Core Principles

- **Density over decoration.** Every pixel carries information. White space exists to separate ideas, not for aesthetics.
- **Structure IS the message.** Boxes show components. Arrows show flow. Colors show categories. Badges show status. The layout conveys architecture before the reader parses a single word.
- **Projector-safe.** White backgrounds, bold weights, high contrast. No thin fonts, no subtle gradients, no dark themes.
- **Self-contained.** One HTML file with inline SVG diagrams. No external images, no CDN fonts beyond Helvetica Neue. Must work offline.

---

## Typography

**Single font family throughout — no switching:**
```css
font-family: 'Helvetica Neue', Helvetica, Arial, sans-serif;
```

**Monospace for code/paths/commands:**
```css
font-family: 'SF Mono', SFMono-Regular, ui-monospace, Menlo, monospace;
```

### Type Scale

| Element | Size | Weight | Color | Extras |
|---------|------|--------|-------|--------|
| Slide title | 58-65px | 700 | `#1A2B3D` | `letter-spacing: -0.01em` |
| Slide subtitle | 29-32px | 400 | `#6B7B8D` | `line-height: 1.5` |
| Info box header | 22-25px | 700 | Section color | ALL-CAPS, icon prefix |
| Body bullets | 25-29px | 400 | `#374151` | `line-height: 1.6` |
| Box label (primary) | 29-36px | 700 | `#1A2B3D` | Center-aligned |
| Box description | 22-23px | 400 | `#6B7B8D` | Center-aligned, below label |
| Badge text | 18-20px | 700 | White on color | ALL-CAPS, `letter-spacing: 0.08em` |
| Step number | 29px | 700 | `#FFFFFF` | Inside colored circle |
| Code/paths | 22-23px | 500 | `#374151` | Monospace font |
| Table header | 23px | 700 | `#1A2B3D` | ALL-CAPS optional |
| Table cell | 23-25px | 400 | `#374151` | `line-height: 1.5` |

### Text Rules

- Bullets use filled circles (`\u2022`), not dashes or hollow circles
- Bullet text is sentence-case, not title-case
- Slide titles are sentence-case (capitalize first word + proper nouns only)
- No period at end of bullet points
- Sub-bullets indent 20px with smaller circle or dash
- Monospace for: file paths, CLI commands, variable names, API names, config keys

---

## Color Palette

### Primary Colors

| Role | Hex | Usage |
|------|-----|-------|
| Primary Blue | `#007AFF` | Titles, links, primary containers, engine zones |
| Navy Text | `#1A2B3D` | Slide titles, heading text, primary labels |
| Teal Green | `#34C759` | Checkpoints, domain zones, NEW badges, success states |
| Amber Orange | `#FF9500` | WIP states, warnings, experiment modes |
| Warm Yellow | `#FFBE0B` | Parallel zones, caution, stretch goals |
| Alert Red | `#FF3B30` | Critical callouts, errors, human-required gates |
| Purple | `#AF52DE` | Review gates, special annotations |

### Text Colors

| Role | Hex |
|------|-----|
| Primary text | `#1A2B3D` |
| Body text | `#374151` |
| Secondary text | `#6B7B8D` |
| Tertiary/caption | `#9CA3AF` |

### Background Colors

| Role | Hex |
|------|-----|
| Slide background | `#FFFFFF` |
| Diagram zone | `#F5F6F8` |
| Blue tint fill | `#E8F4FD` |
| Green tint fill | `#E8FFF5` |
| Yellow tint fill | `#FFF8E1` |
| Orange tint fill | `#FFF3ED` |
| Red tint fill | `#FFF0F1` |
| Purple tint fill | `#F3EEFF` |

### Color Coding Semantics

| Concept | Border Color | Fill Color | Text Color |
|---------|-------------|-----------|-----------|
| Core/engine | `#007AFF` | `#E8F4FD` | `#007AFF` |
| Domain/output | `#34C759` | `#E8FFF5` | `#34C759` |
| Input/data | `#007AFF` | `#E8F4FD` | `#007AFF` |
| Experiment/parallel | `#FF9500` | `#FFF8E1` | `#FF9500` |
| Critical/highlight | `#FF3B30` | `#FFF0F1` | `#FF3B30` |
| Review/gate | `#AF52DE` | `#F3EEFF` | `#AF52DE` |

---

## Slide Layout

### Dimensions

- **Aspect ratio**: 16:9 (1920x1080 logical, scale with `vw`/`vh`)
- **Slide padding**: `48px 64px` (top/bottom, left/right)
- **Title area**: top 120px of each slide
- **Content area**: remaining space below title
- **Max content width**: 100% of slide (no centering constraint — use full width)

### Grid System

Use CSS Grid for all layouts. Common patterns:

**Two-column (sidebar + diagram):**
```css
display: grid;
grid-template-columns: 380px 1fr;
gap: 40px;
```

**Three-column equal:**
```css
display: grid;
grid-template-columns: repeat(3, 1fr);
gap: 24px;
```

**Step flow (horizontal):**
```css
display: flex;
align-items: flex-start;
gap: 16px;
```

---

## Slide Types

### 1. Title Slide

- Slide title: 65px, bold, navy
- Subtitle: 32px, regular, gray, below title with 14px gap
- Optional colored line divider (2px, primary blue) below subtitle
- Optional pill tags row below divider (like hero pills but minimal)
- Content starts below

### 2. Bullet / Checkpoint Slide

**Standard bullets:**
- Left-aligned bullet list, 25-29px body text
- Filled circle bullets, `#374151`
- Sub-bullets indented 65px

**Timeline checkpoints (like your Week 1/2/3):**
```
[Colored pill badge]  Heading (32-36px bold)
│                     • Bullet point 1
│  4px colored        • Bullet point 2
│  left border        • Bullet point 3
│                     [Optional: dashed yellow callout for stretch goals]
```

- Pill badge: 32px tall, rounded-full, solid color, white text (e.g., "Week 1")
- Left border: 4px solid, same color as pill
- Card background: `#F9FAFB` with subtle border
- Stack vertically with 24px gap between phases

### 3. Architecture Diagram Slide

**Container group:**
```css
.container-group {
  border: 2px solid [zone-color];
  border-radius: 12px;
  padding: 24px;
  background: [zone-tint];
  position: relative;
}
```
Header pill at top (inside or overlapping the border):
```css
.container-label {
  position: absolute;
  top: -25px;
  left: 24px;
  padding: 4px 16px;
  border-radius: 20px;
  background: [zone-tint];
  border: 2px solid [zone-color];
  color: [zone-color];
  font-size: 25px;
  font-weight: 700;
}
```

**Component boxes (inside containers):**
```css
.component-box {
  background: #FFFFFF;
  border: 1.5px solid #D1D5DB;
  border-radius: 10px;
  padding: 16px 20px;
  text-align: center;
  position: relative;
  min-width: 140px;
}
.component-box .label {
  font-size: 31px;
  font-weight: 700;
  color: #1A2B3D;
}
.component-box .description {
  font-size: 22px;
  color: #6B7B8D;
  margin-top: 4px;
}
```

**Grid of component boxes within a container:**
```css
display: grid;
grid-template-columns: repeat(2, 1fr);
gap: 16px;
```

### 4. Step Flow Slide

Horizontal sequence of steps connected by arrows:

```
  ●1 ────────→ ●2 ────────→ ●3 ────────→ ●4
  Research      Planning      Implement     Review
  [card]        [card]        [card]        [card]
```

**Step circle:**
```css
.step-circle {
  width: 36px;
  height: 36px;
  border-radius: 50%;
  background: #007AFF;
  color: #FFFFFF;
  font-size: 29px;
  font-weight: 700;
  display: flex;
  align-items: center;
  justify-content: center;
}
```

Color the connecting line segment between circles to match the source step's color. Use 3px solid lines with `→` arrowhead markers.

**Step card below each circle:**
```css
.step-card {
  border: 1.5px solid #E5E7EB;
  border-radius: 10px;
  padding: 16px;
  background: #FFFFFF;
  min-width: 160px;
  max-width: 220px;
}
```

For steps with special status, use colored top-border:
- Active/current: `border-top: 3px solid #007AFF`
- Critical: `border: 2px solid #FF3B30`
- Complete: `border-top: 3px solid #34C759`

### 5. Info Box Sidebar

Left-column structured info boxes (Background, Goal, Scope):

```css
.info-box {
  border: 1px solid #E5E7EB;
  border-radius: 8px;
  padding: 20px;
  background: #FFFFFF;
  margin-bottom: 16px;
}
.info-box-header {
  font-size: 23px;
  font-weight: 700;
  text-transform: uppercase;
  letter-spacing: 0.06em;
  color: [section-color];
  margin-bottom: 12px;
  display: flex;
  align-items: center;
  gap: 8px;
}
```

Header icon prefixes (inline SVG, 16px):
- Background: `\u26A0` triangle or info icon, blue
- Goal: `\u2605` star, green
- Scope & Assumptions: `\u25C6` diamond, orange

---

## SVG Diagram Elements

All diagrams are inline SVGs within each slide. Hardcode hex colors (never CSS variables in SVG attributes).

### Thick Block Arrows (Primary Flow)

```xml
<svg width="60" height="24" viewBox="0 0 60 24">
  <polygon points="0,8 44,8 44,0 60,12 44,24 44,16 0,16"
           fill="#007AFF" opacity="0.8"/>
</svg>
```

- Width: 48-80px depending on gap
- Height: 20-28px
- Color matches the source zone
- Use for: input→component, component→output, phase→phase

### Medium Stroke Arrows (Secondary)

```xml
<line x1="0" y1="12" x2="50" y2="12" stroke="#6B7B8D" stroke-width="3"/>
<polygon points="50,6 62,12 50,18" fill="#6B7B8D"/>
```

- Stroke: 3-4px
- Color: gray `#6B7B8D` or contextual color at 60% opacity
- Use for: feedback loops, reads/writes, secondary connections

### Dashed Connectors (Optional/Feedback)

```xml
<line x1="0" y1="12" x2="50" y2="12"
      stroke="#FF9500" stroke-width="2" stroke-dasharray="6,4"/>
```

- Dashed pattern: `6,4` or `8,5`
- Color: orange for optional, gray for feedback
- Use for: feedback loops, parallel execution boundaries, stretch connections

### Connecting Lines Between Steps

```xml
<line x1="0" y1="0" x2="100" y2="0"
      stroke="#007AFF" stroke-width="3"/>
```

Color each segment to match the source step circle. Horizontal for step flows, vertical for timelines.

---

## Badge System

All badges are pill-shaped with bold uppercase text:

```css
.badge {
  display: inline-block;
  font-size: 18px;
  font-weight: 700;
  text-transform: uppercase;
  letter-spacing: 0.08em;
  padding: 3px 10px;
  border-radius: 100px;
  line-height: 1.4;
}
```

### Badge Types

| Badge | Background | Text | Border |
|-------|-----------|------|--------|
| NEW | `#34C759` | `#FFFFFF` | none |
| WIP | `#1A2B3D` | `#FFFFFF` | none |
| PARALLEL | `#007AFF` | `#FFFFFF` | none |
| ITERATIVE LOOP | `#FF9500` | `#FFFFFF` | none |
| TDD CYCLE | `#34C759` | `#FFFFFF` | none |
| HUMAN REQUIRED | `#FF3B30` | `#FFFFFF` | none |
| AUTO | `#9CA3AF` | `#FFFFFF` | none |
| DETAILED REVIEW | `#AF52DE` | `#FFFFFF` | none |
| STRETCH | transparent | `#FF9500` | `2px dashed #FF9500` |

**Placement:**
- NEW badges: absolute positioned top-right of component boxes (`top: -8px; right: -8px`)
- WIP badges: top-right corner of the slide
- Process badges: inline with step card headings
- Gate badges: below step cards or inline with flow labels

---

## Callout Boxes

### Critical Highlight (Red)

```css
.callout-critical {
  border: 13px solid #FF3B30;
  border-radius: 10px;
  padding: 12px 20px;
  background: #FFF0F1;
  font-weight: 700;
  font-size: 25px;
  color: #FF3B30;
  text-align: center;
}
```

### Stretch Goal (Yellow Dashed)

```css
.callout-stretch {
  border: 2px dashed #FFBE0B;
  border-radius: 10px;
  padding: 12px 20px;
  background: #FFF8E1;
  font-size: 25px;
  color: #92741A;
}
```

### Output / Result Banner

Full-width bottom banner:
```css
.output-banner {
  background: linear-gradient(135deg, #E8FFF5, #E8F4FD);
  border-radius: 12px;
  padding: 20px 32px;
  text-align: center;
  font-size: 32px;
  font-weight: 700;
  color: #1A2B3D;
  margin-top: 24px;
}
```

---

## Tables

Technical tables are common in this mode:

```css
.slide-table {
  width: 100%;
  border-collapse: collapse;
  font-size: 23px;
}
.slide-table th {
  background: #F5F6F8;
  font-weight: 700;
  text-align: left;
  padding: 10px 16px;
  border-bottom: 2px solid #E5E7EB;
  color: #1A2B3D;
  font-size: 22px;
  text-transform: uppercase;
  letter-spacing: 0.04em;
}
.slide-table td {
  padding: 10px 16px;
  border-bottom: 1px solid #F0F0F0;
  color: #374151;
  vertical-align: top;
}
.slide-table tr:hover td {
  background: #FAFBFC;
}
```

---

## HTML Slide Deck Structure

### Navigation

```javascript
// Arrow keys: left/right to navigate slides horizontally
// Scroll: horizontal scroll-snap (left-to-right like PowerPoint)
// Dot indicators: fixed right side (or bottom)
// F: toggle fullscreen
// Escape: overview grid (all slides as thumbnails)
// T: cycle transition effect (none, fade, slide, zoom, flip, blur)
```

### Slide Container

```css
.slide {
  width: 100vw;
  height: 100vh;
  padding: 48px 64px;
  background: #FFFFFF;
  display: flex;
  flex-direction: column;
  overflow: hidden;
  position: relative;
  flex-shrink: 0;
}
.slide-deck {
  display: flex;
  flex-direction: row;
  width: 100vw;
  height: 100vh;
  overflow: hidden;
}
```

### Dot Indicators

```css
.slide-dots {
  position: fixed;
  right: 20px;
  top: 50%;
  transform: translateY(-50%);
  display: flex;
  flex-direction: column;
  gap: 8px;
  z-index: 100;
}
.slide-dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  background: #D1D5DB;
  cursor: pointer;
  transition: background 0.2s, transform 0.2s;
}
.slide-dot.active {
  background: #007AFF;
  transform: scale(1.3);
}
```

### Slide Number

Bottom-right of each slide:
```css
.slide-number {
  position: absolute;
  bottom: 20px;
  right: 32px;
  font-size: 22px;
  color: #9CA3AF;
  font-weight: 500;
}
```

---

## Diagram Layout Patterns

### Pattern: Input → Processor → Output (Horizontal)

```
[Input boxes]  →  [Central processor group]  →  [Output box]
  (left col)       (center, container)           (right col)
```

Grid: `grid-template-columns: 200px 1fr 200px`

### Pattern: Numbered Step Sequence (Horizontal)

```
●1 ─── ●2 ─── ●3 ─── ●4 ─── ●5 ─── ●6
│       │       │       │       │       │
[card]  [card]  [card]  [card]  [card]  [card]
│       │       │       │       │       │
[I/O]   [I/O]   [I/O]   [I/O]   [I/O]   [I/O]
```

Flex row with equal-width columns. Step circles on a shared horizontal line, cards below.

### Pattern: Timeline / Roadmap (Vertical)

```
Phase pill ── [Card with bullets] ── optional badge
    │
Phase pill ── [Card with bullets] ── optional badge
    │
Phase pill ── [Card with bullets] ── stretch callout
```

Vertical layout with colored left border connecting phases.

### Pattern: Container Grid (Architecture)

```
┌─── Container Header ──────────────────────┐
│  [Box] [Box]                               │
│  [Box] [Box]                               │
│  [Box] [Box]                               │
└───────────────────────────────────────────┘
```

2-column grid of component boxes inside a bordered container group.

### Pattern: Two-Zone Comparison

```
┌── Zone A (blue) ─────┐   ┌── Zone B (green) ────┐
│  [components]         │ ↔ │  [components]         │
└──────────────────────┘   └──────────────────────┘
```

Side-by-side container groups with bidirectional arrows between them.

---

## Slide Component Catalog (30 Patterns)

A complete menu of static components. Mix and match per slide.

### Structure Slides

| # | Component | Layout | When to Use |
|---|-----------|--------|-------------|
| 1 | **Hero Title** | Big title (65px) + subtitle (58px) + optional gradient bg | Opening slide, section opener |
| 2 | **Section Divider** | One bold word/phrase centered, tons of whitespace | Between major sections |
| 3 | **Agenda** | Numbered list (01, 02, 03...) with clean spacing | After title slide |
| 4 | **Closing** | "Thank You" / CTA + contact links | Final slide |

### Content Layouts

| # | Component | Layout | When to Use |
|---|-----------|--------|-------------|
| 5 | **Two-Column Split** | `grid: 1fr 1fr` — text left, visual right | Feature + diagram pairs |
| 6 | **Three-Column Grid** | `grid: repeat(3, 1fr)` — equal width | Comparisons, feature sets |
| 7 | **Zig-Zag** | Alternating left-right rows | Multi-step explanations |
| 8 | **Full-Bleed Image + Overlay** | Background image, text on gradient overlay | Impact statements, demos |

### Card Components

| # | Component | Layout | When to Use |
|---|-----------|--------|-------------|
| 9 | **Feature Cards** | Icon (48px colored square) + title + short text | Feature overviews |
| 10 | **Profile Cards** | Avatar circle + name + role badge | Team slides |
| 11 | **Stat Cards** | Big number (36px mono) + label (20px uppercase) | KPI summaries |
| 12 | **Quote Card** | 4px left border + italic text + attribution | Testimonials, key quotes |

### Data & Comparison

| # | Component | Layout | When to Use |
|---|-----------|--------|-------------|
| 13 | **Big Number Highlight** | One huge number (48-64px mono) + context line | Single metric emphasis |
| 14 | **Icon + Label Grid** | 4-8 icons in grid, short caption each | Capability overviews |
| 15 | **Comparison Table** | Styled table, highlighted column, check/cross marks | Feature comparison |
| 16 | **Before vs After** | Side-by-side boxes, red(before) / green(after), arrow between | Improvement demonstrations |

### Flow & Process

| # | Component | Layout | When to Use |
|---|-----------|--------|-------------|
| 17 | **Timeline** | Vertical line + colored markers + content cards | Roadmaps, history |
| 18 | **Step-by-Step** | Numbered circles + connecting arrows + cards below | Processes, SDLC |
| 19 | **Funnel Diagram** | Progressively narrower blocks stacked vertically | Conversion flows, filtering |
| 20 | **Layered Stack** | Horizontal blocks stacked (like tech stack layers) | Architecture layers |

### Technical Diagrams

| # | Component | Layout | When to Use |
|---|-----------|--------|-------------|
| 21 | **Architecture Diagram** | Container groups + component boxes + thick arrows | System overview |
| 22 | **Data Flow** | Input → Processing → Output with labeled arrows | Pipeline explanations |
| 23 | **Component Breakdown** | Outer container split into labeled inner boxes | Module decomposition |
| 24 | **API Interaction** | Client ↔ Server with request/response labels | Interface documentation |

### Emphasis & Narrative

| # | Component | Layout | When to Use |
|---|-----------|--------|-------------|
| 25 | **Quote Slide** | One strong line (28px), lots of whitespace | Key insights, emphasis |
| 26 | **Callout Box** | Colored background box with icon + bold text | Highlighting key ideas |
| 27 | **Problem Statement** | Large problem text (red tint bg) + supporting context | Setting up the challenge |
| 28 | **Solution Slide** | Mirrors problem slide (green tint bg) + resolution | Answering the challenge |

### Design Enhancers

| # | Component | Layout | When to Use |
|---|-----------|--------|-------------|
| 29 | **Background Pattern** | Subtle dot grid or line pattern at 3-5% opacity | Adding depth to simple slides |
| 30 | **Gradient Divider** | Thin horizontal gradient line between sections | Visual section breaks |

### Component CSS Quick-Reference

**Feature Card:**
```css
.feature-card { background: #F5F6F8; border: 1.5px solid #E5E7EB; border-radius: 10px; padding: 24px; }
.feature-card .icon { width: 48px; height: 48px; border-radius: 10px; background: #007AFF; }
.feature-card .title { font-size: 32px; font-weight: 700; margin-top: 16px; }
.feature-card .desc { font-size: 25px; color: #6B7B8D; margin-top: 8px; }
```

**Before/After:**
```css
.before { background: #FFF0F1; border: 2px solid #FF3B30; border-radius: 10px; padding: 24px; }
.after { background: #E8FFF5; border: 2px solid #34C759; border-radius: 10px; padding: 24px; }
.vs-arrow { font-size: 58px; color: #6B7B8D; align-self: center; } /* → */
```

**Funnel:**
```css
.funnel-step { text-align: center; padding: 16px; border-radius: 8px; font-weight: 600; }
.funnel-step:nth-child(1) { width: 100%; background: #E8F4FD; }
.funnel-step:nth-child(2) { width: 80%; background: #E8FFF5; margin: 4px auto; }
.funnel-step:nth-child(3) { width: 60%; background: #FFF8E1; margin: 4px auto; }
.funnel-step:nth-child(4) { width: 40%; background: #FFF0F1; margin: 4px auto; }
```

**Layered Stack:**
```css
.stack-layer { padding: 12px 24px; text-align: center; font-weight: 600; font-size: 25px; border: 1px solid #E5E7EB; }
/* Color each layer differently, top-to-bottom */
```

---

## Slide Transitions

Default transition is **slide-left** (horizontal, like PowerPoint). Users can cycle transitions with the `T` key or pick from a dropdown in edit mode.

### 6 Available Transitions

| Name | CSS Effect | Key |
|------|-----------|-----|
| `none` | Instant switch, no animation | — |
| `fade` | Cross-fade (opacity 0→1, 0.4s) | — |
| `slide` | Slide from right (translateX, 0.4s) — **DEFAULT** | — |
| `zoom` | Scale up from 0.85 (transform: scale, 0.4s) | — |
| `flip` | 3D flip on Y-axis (rotateY, 0.5s) | — |
| `blur` | Blur out old → blur in new (filter: blur, 0.4s) | — |

### Transition CSS

```css
.slide { position: absolute; inset: 0; opacity: 0; pointer-events: none; transition: all 0.4s ease; }
.slide.active { opacity: 1; pointer-events: all; }

/* Transition: slide (default — horizontal left-to-right) */
[data-transition="slide"] .slide { transform: translateX(100%); }
[data-transition="slide"] .slide.active { transform: translateX(0); }
[data-transition="slide"] .slide.prev { transform: translateX(-100%); }

/* Transition: fade */
[data-transition="fade"] .slide { opacity: 0; }
[data-transition="fade"] .slide.active { opacity: 1; }

/* Transition: zoom */
[data-transition="zoom"] .slide { transform: scale(0.85); opacity: 0; }
[data-transition="zoom"] .slide.active { transform: scale(1); opacity: 1; }

/* Transition: flip */
[data-transition="flip"] .slide-deck { perspective: 1200px; }
[data-transition="flip"] .slide { transform: rotateY(90deg); opacity: 0; }
[data-transition="flip"] .slide.active { transform: rotateY(0); opacity: 1; }

/* Transition: blur */
[data-transition="blur"] .slide { filter: blur(8px); opacity: 0; }
[data-transition="blur"] .slide.active { filter: blur(0); opacity: 1; }

/* Transition: none */
[data-transition="none"] .slide { transition: none; opacity: 0; }
[data-transition="none"] .slide.active { opacity: 1; }
```

### Transition JavaScript

```javascript
const transitions = ['slide', 'fade', 'zoom', 'flip', 'blur', 'none'];
let currentTransition = localStorage.getItem('slide-transition') || 'slide';
document.documentElement.setAttribute('data-transition', currentTransition);

function cycleTransition() {
  const idx = (transitions.indexOf(currentTransition) + 1) % transitions.length;
  currentTransition = transitions[idx];
  document.documentElement.setAttribute('data-transition', currentTransition);
  localStorage.setItem('slide-transition', currentTransition);
  showTransitionToast(currentTransition);
}

function setTransition(name) {
  currentTransition = name;
  document.documentElement.setAttribute('data-transition', name);
  localStorage.setItem('slide-transition', name);
}

function showTransitionToast(name) {
  const toast = document.createElement('div');
  toast.textContent = 'Transition: ' + name;
  toast.style.cssText = 'position:fixed;bottom:60px;left:50%;transform:translateX(-50%);padding:8px 16px;background:#1A2B3D;color:#FFF;border-radius:8px;font-size:14px;font-weight:600;z-index:9999;opacity:0;transition:opacity 0.2s;';
  document.body.appendChild(toast);
  requestAnimationFrame(() => toast.style.opacity = '1');
  setTimeout(() => { toast.style.opacity = '0'; setTimeout(() => toast.remove(), 200); }, 1500);
}
```

### Navigation (Horizontal — like PowerPoint)

Slides navigate **left to right** using arrow keys. No vertical scrolling.

```javascript
let current = 0;
const slides = document.querySelectorAll('.slide');

function go(n) {
  if (n < 0 || n >= slides.length) return;
  slides[current].classList.remove('active');
  slides[current].classList.add('prev');
  current = n;
  slides.forEach((s, i) => {
    s.classList.remove('prev');
    if (i === current) s.classList.add('active');
    else s.classList.remove('active');
  });
  updateDots();
}

document.addEventListener('keydown', e => {
  if (e.key === 'ArrowRight' || e.key === 'ArrowDown') go(current + 1);
  if (e.key === 'ArrowLeft' || e.key === 'ArrowUp') go(current - 1);
  if (e.key === 't' || e.key === 'T') cycleTransition();
  if (e.key === 'f' || e.key === 'F') toggleFullscreen();
});

// Initialize: first slide active
slides[0].classList.add('active');
```

### Transition Picker in Edit Mode

When edit mode is active, add a transition dropdown to the edit bar:

```html
<!-- Inside edit bar, after other tools -->
<select onchange="setTransition(this.value)" title="Slide transition" style="height:28px;border:none;border-radius:6px;background:rgba(0,0,0,0.04);color:#374151;font-size:12px;padding:0 8px;cursor:pointer;outline:none;">
  <option value="slide" selected>Slide →</option>
  <option value="fade">Fade</option>
  <option value="zoom">Zoom</option>
  <option value="flip">Flip</option>
  <option value="blur">Blur</option>
  <option value="none">None</option>
</select>
```

---

## Animation

Minimal — this is for projected presentations, not web browsing:

- **Slide transitions**: horizontal slide-left (0.4s) by default, user-selectable from 6 options
- **No scroll reveal, no hover effects, no floating elements**
- **No decorative animation whatsoever**
- **Cursor**: default everywhere (no pointer on non-interactive elements)

The only JS-driven behavior is slide navigation (arrow keys, transitions, dot indicators, fullscreen, overview grid, thumbnails, build animations, laser pointer).

---

## Slide Thumbnails Sidebar

A vertical strip on the left showing miniature versions of all slides. Toggle with `G` key. Click any thumbnail to jump to that slide.

```html
<div id="slide-sidebar" style="display:none;position:fixed;left:0;top:0;bottom:0;width:160px;
  background:rgba(0,0,0,0.95);z-index:9998;overflow-y:auto;padding:12px 8px;"></div>
```

```javascript
function toggleSidebar() {
  const sb = document.getElementById('slide-sidebar');
  if (sb.style.display === 'none') { sb.style.display = 'block'; renderThumbnails(); }
  else { sb.style.display = 'none'; }
}

function renderThumbnails() {
  const sb = document.getElementById('slide-sidebar');
  sb.innerHTML = '';
  slides.forEach((slide, i) => {
    const thumb = document.createElement('div');
    thumb.style.cssText = 'width:140px;height:79px;margin-bottom:8px;border-radius:4px;overflow:hidden;cursor:pointer;border:2px solid ' + (i === current ? '#007AFF' : 'transparent') + ';position:relative;background:#fff;';
    thumb.innerHTML = '<div style="transform:scale(0.073);transform-origin:top left;width:1920px;height:1080px;pointer-events:none;">' + slide.innerHTML + '</div>';
    thumb.innerHTML += '<div style="position:absolute;bottom:4px;right:6px;font-size:10px;color:#fff;background:rgba(0,0,0,0.6);padding:1px 4px;border-radius:3px;">' + (i+1) + '</div>';
    thumb.onclick = () => { go(i); toggleSidebar(); };
    sb.appendChild(thumb);
  });
}
```

**In edit mode**, thumbnails become draggable to reorder slides:

```javascript
function enableReorder() {
  const thumbs = document.querySelectorAll('#slide-sidebar > div');
  thumbs.forEach((thumb, i) => {
    thumb.draggable = true;
    thumb.ondragstart = e => e.dataTransfer.setData('text/plain', i);
    thumb.ondragover = e => { e.preventDefault(); thumb.style.borderTop = '3px solid #007AFF'; };
    thumb.ondragleave = () => thumb.style.borderTop = '';
    thumb.ondrop = e => {
      e.preventDefault(); thumb.style.borderTop = '';
      const from = parseInt(e.dataTransfer.getData('text/plain'));
      if (from !== i) reorderSlide(from, i);
    };
  });
}

function reorderSlide(from, to) {
  const deck = document.querySelector('.slide-deck') || document.getElementById('deck');
  const arr = Array.from(deck.children).filter(el => el.classList.contains('slide'));
  const moved = arr[from];
  if (to > from) arr[to].after(moved); else arr[to].before(moved);
  renderThumbnails();
}
```

---

## Element Build Animations (Bullet-by-Bullet Reveal)

Wrap list items or any children in a container with class `.build`. Arrow keys reveal children one-by-one before advancing to the next slide.

```css
.build > * { opacity: 0; transform: translateY(10px); transition: all 0.3s ease; }
.build > .revealed { opacity: 1; transform: translateY(0); }
```

```javascript
function advanceSlide() {
  const activeSlide = slides[current];
  const buildItems = activeSlide.querySelectorAll('.build > *:not(.revealed)');
  if (buildItems.length > 0) {
    buildItems[0].classList.add('revealed');
  } else {
    go(current + 1);
  }
}

function retreatSlide() {
  const activeSlide = slides[current];
  const revealedItems = activeSlide.querySelectorAll('.build > .revealed');
  if (revealedItems.length > 0) {
    revealedItems[revealedItems.length - 1].classList.remove('revealed');
  } else {
    go(current - 1);
    const prevSlide = slides[current];
    prevSlide.querySelectorAll('.build > *').forEach(el => el.classList.add('revealed'));
  }
}
```

**Usage:** Arrow Right/Down calls `advanceSlide()` (not `go()` directly). Arrow Left/Up calls `retreatSlide()`.

```html
<!-- In a slide: bullets appear one-by-one -->
<ul class="build">
  <li>First point — appears on first arrow press</li>
  <li>Second point — appears on second arrow press</li>
  <li>Third point — third press advances to next slide</li>
</ul>
```

---

## Laser Pointer

A red dot that follows the mouse when `L` is pressed. Visible during screen-share presentations.

```css
#laser-pointer {
  display: none; position: fixed;
  width: 12px; height: 12px;
  background: #FF3B30; border-radius: 50%;
  box-shadow: 0 0 8px 4px rgba(255,59,48,0.4);
  pointer-events: none; z-index: 9999;
  transform: translate(-50%, -50%);
}
```

```javascript
let laserActive = false;
const laser = document.createElement('div');
laser.id = 'laser-pointer';
document.body.appendChild(laser);

function toggleLaser() {
  laserActive = !laserActive;
  laser.style.display = laserActive ? 'block' : 'none';
  document.body.style.cursor = laserActive ? 'none' : '';
}

document.addEventListener('mousemove', e => {
  if (laserActive) { laser.style.left = e.clientX + 'px'; laser.style.top = e.clientY + 'px'; }
});
```

---

## Black Screen (Pause Presentation)

Press `B` to blank the screen — a solid black overlay hides slides. Press `B` again (or any key) to resume. Standard presenter behavior for pausing attention.

```css
#black-screen { display:none; position:fixed; inset:0; background:#000; z-index:9997; }
```

```javascript
let blackScreenActive = false;
const blackScreen = document.createElement('div');
blackScreen.id = 'black-screen';
document.body.appendChild(blackScreen);

function toggleBlackScreen() {
  blackScreenActive = !blackScreenActive;
  blackScreen.style.display = blackScreenActive ? 'block' : 'none';
}
// Key: B toggles. Any other key while black also dismisses.
```

---

## Progress Bar

A thin bar at the very bottom of the viewport showing how far through the deck you are.

```css
#slide-progress { position:fixed; bottom:0; left:0; height:3px; background:#007AFF; z-index:9996; transition:width 0.3s; }
```

```javascript
const progressBar = document.createElement('div');
progressBar.id = 'slide-progress';
document.body.appendChild(progressBar);

function updateProgress() {
  const pct = ((current + 1) / slides.length) * 100;
  progressBar.style.width = pct + '%';
}
// Call updateProgress() inside go() after changing current
```

---

## Presentation Timer

A small elapsed-time counter in the bottom-left corner. Starts when first slide advance happens. Shows MM:SS.

```css
#slide-timer { position:fixed; bottom:8px; left:12px; font-size:13px; font-weight:500; color:#9CA3AF; z-index:9996; font-family:'SF Mono',monospace; }
```

```javascript
let timerStarted = false, timerStart = 0;
const timerEl = document.createElement('div');
timerEl.id = 'slide-timer';
timerEl.textContent = '00:00';
document.body.appendChild(timerEl);

function startTimer() {
  if (timerStarted) return;
  timerStarted = true; timerStart = Date.now();
  setInterval(() => {
    const elapsed = Math.floor((Date.now() - timerStart) / 1000);
    const m = String(Math.floor(elapsed / 60)).padStart(2, '0');
    const s = String(elapsed % 60).padStart(2, '0');
    timerEl.textContent = m + ':' + s;
  }, 1000);
}
// Call startTimer() on first advanceSlide()
```

---

## Slide Count ("N of M")

Update the slide number display to show current/total instead of just the number:

```javascript
// In the slide number element, instead of just (i+1):
slideNumberEl.textContent = (current + 1) + ' / ' + slides.length;
```

```css
.slide-number { position:absolute; bottom:20px; right:32px; font-size:18px; color:#9CA3AF; font-weight:500; }
```

---

## Speaker Notes

Per-slide notes stored as `data-notes` attributes. Visible via a presenter popup (Ctrl+Shift+P) or printed separately.

```html
<div class="slide" data-notes="Key point: emphasize the 3x improvement. Mention Q3 timeline.">
  <!-- slide content -->
</div>
```

```javascript
function openPresenterView() {
  const win = window.open('', 'presenter', 'width=600,height=400');
  win.document.title = 'Presenter Notes';
  function updateNotes() {
    const notes = slides[current].getAttribute('data-notes') || 'No notes for this slide.';
    win.document.body.innerHTML = '<div style="font-family:system-ui;padding:24px;"><h3 style="color:#6B7B8D;font-size:14px;margin:0;">Slide ' + (current+1) + ' / ' + slides.length + '</h3><p style="font-size:18px;line-height:1.6;margin-top:12px;">' + notes + '</p><div style="margin-top:24px;color:#9CA3AF;font-size:13px;">Next: ' + (slides[current+1] ? slides[current+1].querySelector('h2,h1')?.textContent || 'End' : 'End') + '</div></div>';
  }
  updateNotes();
  // Update on slide change — poll or use postMessage
  setInterval(updateNotes, 500);
}
// Key: Ctrl+Shift+P opens presenter view
```

---

## Full Keyboard Shortcut Map

| Key | Action |
|-----|--------|
| Arrow Right / Down | Advance (build items first, then next slide) |
| Arrow Left / Up | Retreat (un-build first, then prev slide) |
| `T` | Cycle transition effect |
| `G` | Toggle slide thumbnails sidebar |
| `L` | Toggle laser pointer |
| `F` | Toggle fullscreen |
| `B` | Black screen (toggle) |
| `Ctrl+Shift+P` | Open presenter view (notes + timer + next slide) |
| `Escape` | Overview grid / exit fullscreen |

---

## Icon Style

All icons are custom inline SVGs — never emoji. Keynote icons are clean, utilitarian, and projector-readable.

- **Stroke weight**: 2px (clean and visible at distance)
- **Line caps**: `round` for general icons, `square` for technical/architectural icons
- **Color**: hardcoded hex matching the slide's color palette — never `currentColor` (projectors are unpredictable)
- **Minimum size**: 24px (anything smaller disappears on projected slides)

**Info box prefix icons**: 20px, colored to match the section header. Examples:
- Background section: info-circle icon in `#007AFF`
- Goal section: star icon in `#34C759`
- Scope section: diamond icon in `#FF9500`

**Component box icons**: optional 32px icon above the box label, white on colored background (same as the container zone color).

**Badge icons**: no icon inside badge pills — text-only for badges. Icons go beside badges, not inside them.

**Step flow icons**: the numbered circles ARE the icons. Don't add additional icons to step cards unless the step represents a specific action (code, test, deploy).

**Architecture diagram icons**: for input/output boxes, use simple 24px contextual icons (database cylinder, cloud shape, terminal bracket, arrow set) in the box's accent color.

---


## Anti-Patterns

These break the Keynote aesthetic:

- Dark backgrounds or dark themes (kills projector readability)
- Decorative gradients, mesh backgrounds, grain overlays
- Rounded corners above 12px (this isn't Bubbly)
- Thin font weights below 400 for any visible text
- Emojis used as icons (use inline SVG icons or Unicode symbols)
- Marketing language in slide titles ("Revolutionize", "Transform")
- Centered body text in paragraphs (left-align everything)
- Placeholder images or external image URLs
- CSS animations on slide content
- Cards with drop shadows (use borders instead — cleaner on projectors)
- Colored backgrounds on entire slides (white only, gray zones for diagrams)
- Font switching between slides (Helvetica Neue everywhere)
- Gradients on text
- Border-radius on slides themselves
