# Dashboard Mode — Data-Dense Analytics Design System

This theme produces information-dense analytics dashboards, monitoring panels, and KPI displays. Dark by default with light mode support. Every element serves data comprehension.

---

## Core Principles

- **Data first.** Every pixel communicates a metric, trend, or status. Decoration exists only to improve scanability.
- **Glanceable.** A user should understand the system's health in under 3 seconds from the top row of KPI cards.
- **Dense but organized.** Pack information tightly, but use grid lines, separators, and color zones to prevent visual chaos.
- **Dark default.** Dark backgrounds reduce eye strain for always-on monitoring. Light mode is a secondary option.

---

## Typography

**Primary UI font:**
```css
font-family: 'IBM Plex Sans', -apple-system, BlinkMacSystemFont, sans-serif;
```

**Monospace for data/values:**
```css
font-family: 'IBM Plex Mono', 'SF Mono', SFMono-Regular, monospace;
```

Import IBM Plex Sans (400, 500, 600, 700) and IBM Plex Mono (400, 500) from Google Fonts.

### Type Scale

| Element | Size | Weight | Font |
|---------|------|--------|------|
| Page title | 43px | 700 | Sans |
| Section header | 29px | 600 | Sans |
| Card title | 23px | 600 | Sans |
| KPI value (large) | 65-86px | 700 | Mono |
| KPI value (compact) | 43-50px | 700 | Mono |
| KPI label | 20px | 500 | Sans, uppercase, `letter-spacing: 0.08em` |
| Body text | 23px | 400 | Sans |
| Table header | 20px | 600 | Sans, uppercase |
| Table cell | 23px | 400 | Sans or Mono (for numbers) |
| Axis labels | 18px | 400 | Sans |
| Tooltip | 22px | 400 | Sans |

**Rule:** All numeric values use monospace font. All labels use sans. This creates instant visual distinction between data and metadata.

---

## Color System

### Dark Mode (Default)

| Role | Hex |
|------|-----|
| Background (base) | `#0F1117` |
| Background (card) | `#171B24` |
| Background (elevated) | `#1E2330` |
| Background (hover) | `#252B3B` |
| Border | `#2A3040` |
| Border (subtle) | `#1E2330` |
| Text (primary) | `#E8ECF1` |
| Text (secondary) | `#8B95A5` |
| Text (tertiary) | `#5A6478` |

### Light Mode

| Role | Hex |
|------|-----|
| Background (base) | `#F8F9FB` |
| Background (card) | `#FFFFFF` |
| Background (elevated) | `#FFFFFF` |
| Border | `#E2E5EB` |
| Text (primary) | `#1A1F2E` |
| Text (secondary) | `#6B7280` |
| Text (tertiary) | `#9CA3AF` |

### Status Colors

| Status | Dark Mode | Light Mode | Usage |
|--------|-----------|------------|-------|
| Healthy / Up | `#10B981` | `#059669` | Active services, success metrics |
| Warning | `#F59E0B` | `#D97706` | Degraded, approaching threshold |
| Critical / Down | `#EF4444` | `#DC2626` | Outages, errors, breached SLAs |
| Info | `#3B82F6` | `#2563EB` | Neutral data, links, active selection |
| Neutral | `#6B7280` | `#9CA3AF` | Inactive, disabled, no data |

### Chart Colors (Ordered Palette)

Use in sequence for multi-series charts:
```css
--chart-1: #3B82F6;  /* blue */
--chart-2: #10B981;  /* green */
--chart-3: #F59E0B;  /* amber */
--chart-4: #8B5CF6;  /* purple */
--chart-5: #EC4899;  /* pink */
--chart-6: #06B6D4;  /* cyan */
--chart-7: #F97316;  /* orange */
--chart-8: #6366F1;  /* indigo */
```

### Mode Toggle

Always implement both modes:
```css
@media (prefers-color-scheme: light) { /* light overrides */ }
```
Default to dark. Optionally include a manual toggle button (sun/moon icon, top-right).

---

## Layout

### Grid System

Dashboard uses CSS Grid with a 12-column base:
```css
.dashboard {
  display: grid;
  grid-template-columns: repeat(12, 1fr);
  gap: 16px;
  padding: 24px;
}
```

### Common Spans

| Component | Columns | Rows |
|-----------|---------|------|
| KPI card (compact) | 2-3 | 1 |
| KPI card (wide) | 4 | 1 |
| Chart (small) | 4-6 | 2 |
| Chart (large) | 6-8 | 2-3 |
| Table | 6-12 | 2-4 |
| Status bar | 12 | 1 |
| Sidebar | 2-3 (fixed) | full height |

### Spacing

| Property | Value |
|----------|-------|
| Grid gap | `16px` |
| Card padding | `16px 20px` |
| Card radius | `8px` |
| Section gap | `24px` |
| Page padding | `24px` |
| Sidebar width | `240px` (collapsible) |

---

## Components

### KPI Card

```css
.kpi-card {
  background: var(--card-bg);
  border: 1px solid var(--border);
  border-radius: 8px;
  padding: 16px 20px;
}
.kpi-label {
  font-size: 20px;
  font-weight: 500;
  text-transform: uppercase;
  letter-spacing: 0.08em;
  color: var(--text-secondary);
  margin-bottom: 8px;
}
.kpi-value {
  font-family: 'IBM Plex Mono', monospace;
  font-size: 65px;
  font-weight: 700;
  color: var(--text-primary);
}
.kpi-trend {
  font-size: 22px;
  font-weight: 500;
  margin-top: 4px;
}
.kpi-trend.up { color: #10B981; }
.kpi-trend.down { color: #EF4444; }
.kpi-trend.flat { color: var(--text-tertiary); }
```

Optional: sparkline SVG (40px tall, 100% width) below the value.

### Sparkline SVG

```xml
<svg viewBox="0 0 120 30" preserveAspectRatio="none" width="100%" height="30">
  <polyline points="0,25 10,20 20,22 30,15 40,18 50,10 60,12 70,8 80,14 90,6 100,9 110,4 120,7"
            fill="none" stroke="#3B82F6" stroke-width="2" stroke-linecap="round"/>
  <linearGradient id="sparkFill" x1="0" x2="0" y1="0" y2="1">
    <stop offset="0%" stop-color="#3B82F6" stop-opacity="0.15"/>
    <stop offset="100%" stop-color="#3B82F6" stop-opacity="0"/>
  </linearGradient>
  <polyline points="0,25 10,20 20,22 30,15 40,18 50,10 60,12 70,8 80,14 90,6 100,9 110,4 120,7 120,30 0,30"
            fill="url(#sparkFill)" stroke="none"/>
</svg>
```

### Chart Area

Charts are inline SVGs with:
- Axis lines: `1px solid var(--border)`
- Grid lines: `1px dashed` at 15% opacity
- Data series: 2px stroke, colored per chart palette
- Fill area: 10-15% opacity gradient below line
- Axis labels: 18px, secondary text color
- Legend: pills with colored dots, 20px

**Chart types to support:**
- Line chart (time series)
- Bar chart (categorical comparison)
- Area chart (cumulative)
- Donut / ring (proportion)
- Horizontal bar (ranked lists)

### Data Table

```css
.data-table {
  width: 100%;
  border-collapse: collapse;
  font-size: 23px;
}
.data-table th {
  font-size: 20px;
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 0.04em;
  color: var(--text-secondary);
  text-align: left;
  padding: 10px 12px;
  border-bottom: 1px solid var(--border);
  background: var(--elevated-bg);
  position: sticky;
  top: 0;
}
.data-table td {
  padding: 10px 12px;
  border-bottom: 1px solid var(--border-subtle);
  color: var(--text-primary);
}
.data-table tr:hover td {
  background: var(--hover-bg);
}
```

Numeric columns: right-aligned, monospace font.
Status columns: colored dot (8px circle) + label.

### Status Indicator

```css
.status-dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  display: inline-block;
  margin-right: 8px;
}
.status-dot.healthy { background: #10B981; box-shadow: 0 0 6px rgba(16,185,129,0.4); }
.status-dot.warning { background: #F59E0B; box-shadow: 0 0 6px rgba(245,158,11,0.4); }
.status-dot.critical { background: #EF4444; box-shadow: 0 0 6px rgba(239,68,68,0.4); }
```

The glow `box-shadow` is dark-mode only. Remove in light mode.

### Sidebar Navigation

```css
.sidebar {
  width: 240px;
  background: var(--card-bg);
  border-right: 1px solid var(--border);
  height: 100vh;
  position: fixed;
  padding: 16px 0;
  overflow-y: auto;
}
.sidebar-item {
  padding: 8px 20px;
  font-size: 23px;
  font-weight: 500;
  color: var(--text-secondary);
  cursor: pointer;
  border-left: 2px solid transparent;
}
.sidebar-item:hover { color: var(--text-primary); background: var(--hover-bg); }
.sidebar-item.active { color: #3B82F6; border-left-color: #3B82F6; background: rgba(59,130,246,0.08); }
```

### Top Header Bar

```css
.header {
  height: 56px;
  background: var(--card-bg);
  border-bottom: 1px solid var(--border);
  display: flex;
  align-items: center;
  padding: 0 24px;
  position: sticky;
  top: 0;
  z-index: 50;
}
```

Contains: logo/title (left), search bar (center, optional), time range selector + refresh button + mode toggle (right).

### Time Range Selector

Pill group:
```css
.time-range {
  display: flex;
  background: var(--elevated-bg);
  border-radius: 11px;
  padding: 2px;
}
.time-option {
  padding: 4px 12px;
  font-size: 22px;
  font-weight: 500;
  border-radius: 4px;
  color: var(--text-secondary);
  cursor: pointer;
}
.time-option.active {
  background: var(--card-bg);
  color: var(--text-primary);
  box-shadow: 0 1px 3px rgba(0,0,0,0.2);
}
```

Options: 1h, 6h, 24h, 7d, 30d, Custom.

### Alert / Notification Banner

```css
.alert-banner {
  padding: 10px 20px;
  border-radius: 6px;
  font-size: 23px;
  font-weight: 500;
  display: flex;
  align-items: center;
  gap: 10px;
}
.alert-banner.critical { background: rgba(239,68,68,0.12); color: #EF4444; border: 1px solid rgba(239,68,68,0.2); }
.alert-banner.warning { background: rgba(245,158,11,0.12); color: #F59E0B; border: 1px solid rgba(245,158,11,0.2); }
.alert-banner.info { background: rgba(59,130,246,0.12); color: #3B82F6; border: 1px solid rgba(59,130,246,0.2); }
```

---

## SVG Charts — Construction

All charts are inline SVGs. Hardcode hex colors (never CSS variables in SVG attributes).

### Line Chart Template

```xml
<svg viewBox="0 0 600 200" width="100%" height="200">
  <!-- Grid -->
  <line x1="50" y1="10" x2="50" y2="180" stroke="#2A3040" stroke-width="1"/>
  <line x1="50" y1="180" x2="590" y2="180" stroke="#2A3040" stroke-width="1"/>
  <!-- Horizontal grid lines -->
  <line x1="50" y1="52" x2="590" y2="52" stroke="#2A3040" stroke-width="0.5" stroke-dasharray="4,4" opacity="0.5"/>
  <line x1="50" y1="95" x2="590" y2="95" stroke="#2A3040" stroke-width="0.5" stroke-dasharray="4,4" opacity="0.5"/>
  <line x1="50" y1="137" x2="590" y2="137" stroke="#2A3040" stroke-width="0.5" stroke-dasharray="4,4" opacity="0.5"/>
  <!-- Data line -->
  <polyline points="..." fill="none" stroke="#3B82F6" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
  <!-- Area fill -->
  <polygon points="..." fill="#3B82F6" opacity="0.1"/>
  <!-- Axis labels (text elements) -->
  <text x="50" y="195" font-size="10" fill="#5A6478">00:00</text>
</svg>
```

### Donut Chart Template

```xml
<svg viewBox="0 0 120 120" width="120" height="120">
  <circle cx="60" cy="60" r="50" fill="none" stroke="#2A3040" stroke-width="12"/>
  <circle cx="60" cy="60" r="50" fill="none" stroke="#10B981" stroke-width="12"
          stroke-dasharray="235 79" stroke-dashoffset="-20" stroke-linecap="round"/>
  <text x="60" y="56" text-anchor="middle" font-size="24" font-weight="700" fill="#E8ECF1"
        font-family="IBM Plex Mono, monospace">75%</text>
  <text x="60" y="72" text-anchor="middle" font-size="10" fill="#5A6478"
        font-family="IBM Plex Sans, sans-serif">uptime</text>
</svg>
```

---

## Additional Layout Patterns

### Comparison Grid

Side-by-side metric cards comparing two time periods or segments:
```css
.comparison-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 29px; }
.comparison-card { background: var(--card-bg); border: 1px solid var(--border); border-radius: 8px; padding: 16px; }
.comparison-label { font-size: 20px; text-transform: uppercase; color: var(--text-secondary); }
.comparison-value { font-family: 'IBM Plex Mono', monospace; font-size: 50px; font-weight: 700; }
.comparison-delta { font-size: 22px; font-weight: 500; } /* green for up, red for down */
```

### Funnel Visualization

Progressively narrower bars for conversion/pipeline funnels:
```css
.funnel-step { height: 40px; border-radius: 4px; display: flex; align-items: center; padding: 0 16px;
  font-size: 23px; font-weight: 600; color: var(--text-primary); margin: 4px auto; transition: width 0.6s; }
```
Each step: different width (100% -> 75% -> 50% -> 30%), colored from chart palette. Show value + percentage on the right.

### Progress Bar Row

Horizontal bar showing completion against target:
```css
.progress-row { display: flex; align-items: center; gap: 12px; margin: 8px 0; }
.progress-label { font-size: 22px; width: 120px; color: var(--text-secondary); }
.progress-track { flex: 1; height: 6px; background: var(--border); border-radius: 3px; }
.progress-fill { height: 100%; border-radius: 3px; background: var(--chart-1); }
.progress-value { font-family: 'IBM Plex Mono', monospace; font-size: 22px; font-weight: 600; width: 48px; text-align: right; }
```

### Layered Stack (Architecture Overview)

Horizontal bars stacked vertically showing system layers:
```css
.stack-layer { padding: 10px 20px; text-align: center; font-size: 23px; font-weight: 600;
  border: 1px solid var(--border); color: var(--text-primary); }
```
Top layer (UI) -> middle (API) -> bottom (infra). Color each layer using chart palette at 10% opacity fill.

---

## Animation

Minimal — dashboards need to feel stable, not flashy:

- **Number transitions**: CSS `transition` on opacity when values update (0.3s)
- **Chart load**: fade in (0.4s) on initial render
- **Status dot pulse**: subtle `animation: pulse 2s infinite` for critical status only
- **No hover animations on cards** — cards are for reading, not interacting
- **Sparklines**: draw-on effect via `stroke-dasharray` animation (0.8s) on load

```css
@keyframes pulse {
  0%, 100% { opacity: 1; }
  50% { opacity: 0.5; }
}
```

---

## Responsive

| Breakpoint | Layout |
|-----------|--------|
| > 1440px | Full sidebar + 12-column grid |
| 1024-1440px | Collapsed sidebar (icons only, 60px) + 12-column grid |
| 768-1024px | No sidebar (hamburger) + 6-column grid |
| < 768px | Single column, KPI cards stack, charts full-width |

---

---

## Icon Style

All icons are custom inline SVGs — never emoji. Dashboard icons are minimal, monochrome, and data-functional.

- **Stroke weight**: 1.5-2px (thin and precise — dashboards are dense)
- **Line caps**: `round`
- **Color**: `var(--text-secondary)` by default, status colors for status-specific icons
- **Fill**: outlined style for all icons (filled style is too heavy for dense dashboards)

**Sidebar nav icons**: 20px, outlined, `var(--text-secondary)`. Active: `#3B82F6` (info blue).

**KPI card icons**: optional 20px icon to the right of the KPI label (not above the number). Subtle, secondary color. Represents the metric type (trending arrow, clock, users silhouette).

**Table row status**: 8px colored dot + optional 16px contextual SVG (checkmark, warning triangle, X circle). The dot is primary; the SVG is supplementary.

**Chart legend icons**: 10px colored circles (dots, not SVGs) next to series labels — simple is better here.

**Alert banner icons**: 22px, filled style, matching the alert color. Info = circle-i, Warning = triangle-!, Critical = circle-X, Success = circle-check.

```css
.alert-icon { width: 22px; height: 22px; flex-shrink: 0; }
.alert-icon.critical svg { fill: #EF4444; }
.alert-icon.warning svg { fill: #F59E0B; }
.alert-icon.info svg { fill: #3B82F6; }
```

---


## Anti-Patterns

- Decorative gradients, mesh backgrounds, or grain overlays
- Rounded corners above 8px (dashboards are utilitarian, not playful)
- Card shadows in dark mode (use borders)
- Colorful card backgrounds (cards are `var(--card-bg)` always — color goes to data, not containers)
- Animated transitions on data values beyond a simple fade
- Marketing copy, hero sections, or decorative illustrations
- Fonts other than IBM Plex Sans/Mono
- Status colors used decoratively (red = critical, green = healthy, always)
- Charts with more than 8 series (unreadable — aggregate or filter)
