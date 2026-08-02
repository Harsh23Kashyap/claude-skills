# Apple Mode — Human Interface Guidelines

This theme overrides ALL Normal Mode guidance. Follow these rules precisely — they codify Apple's HIG for web implementations.

---

## Core Principles

- **Clarity**: Content is paramount. UI recedes. Every pixel serves the content.
- **Deference**: Fluid motion, clean interface, minimal chrome. The interface helps people understand and interact with content but never competes with it.
- **Depth**: Layering, translucency, and motion create spatial hierarchy. Distinct visual layers convey hierarchy and position.

---

## Typography

### Font Stacks

**UI text** (all interface elements):
```css
font-family: -apple-system, BlinkMacSystemFont, 'SF Pro Display', 'SF Pro Text', 'Helvetica Neue', sans-serif;
```

**Monospace** (code, technical content):
```css
font-family: 'SF Mono', SFMono-Regular, ui-monospace, Menlo, monospace;
```

**Serif** (editorial, longform, marketing):
```css
font-family: 'New York', 'Georgia', 'Times New Roman', serif;
```

### When to Use Which

| Font | Context |
|------|---------|
| SF Pro Display | Headings 36px+ (optimized for larger sizes) |
| SF Pro Text | Body text below 36px (optimized for readability) |
| SF Pro Rounded | Playful contexts, widget UIs, casual interfaces |
| SF Mono | Code blocks, data tables, terminal output |
| New York | Editorial headers, marketing pages, longform articles |

### Type Scale

| Style | Size | Weight | Line Height | Letter Spacing |
|-------|------|--------|-------------|----------------|
| Large Title | 61px | 700 | 1.2 | -0.02em |
| Title 1 | 50px | 700 | 1.2 | -0.02em |
| Title 2 | 40px | 700 | 1.2 | -0.01em |
| Title 3 | 36px | 600 | 1.2 | -0.01em |
| Headline | 31px | 600 | 1.47 | normal |
| Body | 31px | 400 | 1.47 | normal |
| Callout | 29px | 400 | 1.47 | normal |
| Subheadline | 27px | 400 | 1.47 | normal |
| Footnote | 23px | 400 | 1.47 | normal |
| Caption 1 | 22px | 400 | 1.47 | normal |
| Caption 2 | 20px | 400 | 1.47 | normal |

### Semantic Usage

- **Large Title**: top-level screen titles (collapsible nav bar)
- **Title 1-3**: section headers, modal titles, card headings
- **Headline**: list row primary text, emphasized body content
- **Body**: all running text, descriptions, form labels
- **Callout/Subheadline**: secondary descriptions, supporting text
- **Footnote/Caption**: timestamps, metadata, helper text, legal

**NEVER use** in Apple Mode: Inter, Roboto, Space Grotesk, Poppins, or any non-system font.

---

## Color System

### Light Mode

| Role | Value |
|------|-------|
| Background | `#FFFFFF` |
| Secondary Background | `#F2F2F7` |
| Tertiary Background | `#FFFFFF` |
| Separator | `#C6C6C8` (0.33 opacity on colored backgrounds) |
| Label (primary) | `#000000` |
| Label (secondary) | `rgba(60,60,67,0.6)` |
| Label (tertiary) | `rgba(60,60,67,0.3)` |
| Label (quaternary) | `rgba(60,60,67,0.18)` |

### Dark Mode

| Role | Value |
|------|-------|
| Background | `#000000` |
| Secondary Background | `#1C1C1E` |
| Tertiary Background | `#2C2C2E` |
| Separator | `#38383A` |
| Label (primary) | `#FFFFFF` |
| Label (secondary) | `rgba(235,235,245,0.6)` |
| Label (tertiary) | `rgba(235,235,245,0.3)` |
| Label (quaternary) | `rgba(235,235,245,0.18)` |

### System Colors

| Color | Light | Dark | Semantic Usage |
|-------|-------|------|---------------|
| Blue | `#007AFF` | `#0A84FF` | Primary actions, links, selection |
| Green | `#34C759` | `#30D158` | Success, completion, positive state |
| Red | `#FF3B30` | `#FF453A` | Destructive actions, errors, alerts |
| Orange | `#FF9500` | `#FF9F0A` | Warnings, attention-needed states |
| Yellow | `#FFCC00` | `#FFD60A` | Caution, in-progress, starred |
| Purple | `#AF52DE` | `#BF5AF2` | Creative, personal, badge highlights |
| Pink | `#FF2D55` | `#FF375F` | Social, favorites, emotional content |
| Teal | `#5AC8FA` | `#64D2FF` | Communication, informational |
| Indigo | `#5856D6` | `#5E5CE6` | Secondary actions, tags |

### Gray Scale

| Level | Light | Dark |
|-------|-------|------|
| Gray | `#8E8E93` | `#8E8E93` |
| Gray 2 | `#AEAEB2` | `#636366` |
| Gray 3 | `#C7C7CC` | `#48484A` |
| Gray 4 | `#D1D1D6` | `#3A3A3C` |
| Gray 5 | `#E5E5EA` | `#2C2C2E` |
| Gray 6 | `#F2F2F7` | `#1C1C1E` |

### Tint Color Generation

To create tinted backgrounds from system colors:
```css
/* Light mode tint */
background: rgba(0, 122, 255, 0.08);  /* Blue at 8% */

/* Dark mode tint */
background: rgba(10, 132, 255, 0.16); /* Blue at 16% — needs more opacity on dark */
```

**Accent color**: System Blue is the default accent. Use ONE accent color per interface. The accent tints buttons, links, toggles, selection highlights, and active tab indicators.

---

## Spacing & Layout

- **8pt grid**: All spacing in multiples of 8 (4pt for tight spacing only).
- **Horizontal margins**: 16px on mobile, 20px on larger screens.
- **Content width**: Max 1024px for reading content, full-bleed for immersive media.
- **Card radius**: 12px (small), 16px (medium), 20px (large/sheets).
- **Grouped table radius**: 10px.
- **Button radius**: Pill/capsule for primary CTAs, 8-12px for secondary.
- **Section spacing**: 35px between grouped sections.
- **List row height**: 44px minimum (touch target).
- **Navigation bar height**: 44px (compact), 96px (large title).

### Elevation System

| Level | Element | Background | Shadow |
|-------|---------|-----------|--------|
| Ground | Page background | `#FFFFFF` / `#000000` | None |
| Raised | Cards, grouped tables | `#FFFFFF` / `#1C1C1E` | Primary shadow |
| Floating | Popovers, dropdowns | `#FFFFFF` / `#2C2C2E` | Elevated shadow |
| Modal | Sheets, alerts, modals | `#FFFFFF` / `#2C2C2E` | Modal shadow + backdrop blur |

### Wide Screen Layouts

For screens > 1024px, use sidebar-detail pattern:
```css
.layout {
  display: grid;
  grid-template-columns: 320px 1fr;  /* sidebar | detail */
  height: 100vh;
}
```

---

## Visual Effects

### Vibrancy / Glass

```css
backdrop-filter: blur(20px) saturate(180%);
-webkit-backdrop-filter: blur(20px) saturate(180%);
```

### Materials (thin to thick)

| Material | Background | Blur | When to Use |
|----------|-----------|------|------------|
| Ultra-thin | `rgba(255,255,255,0.3)` | `blur(20px)` | Full-screen overlays, background toolbars |
| Thin | `rgba(255,255,255,0.5)` | `blur(20px)` | Sidebars with content behind |
| Regular | `rgba(255,255,255,0.7)` | `blur(20px)` | Navigation bars, tab bars |
| Thick | `rgba(255,255,255,0.85)` | `blur(20px)` | Popovers, tooltips, menus |

### Shadows

| Level | Value | Usage |
|-------|-------|-------|
| Primary | `0 1px 3px rgba(0,0,0,0.1)` | Cards, grouped tables |
| Elevated | `0 4px 12px rgba(0,0,0,0.08), 0 1px 3px rgba(0,0,0,0.06)` | Popovers, dropdowns |
| Modal | `0 20px 60px rgba(0,0,0,0.15), 0 4px 12px rgba(0,0,0,0.1)` | Sheets, dialogs |

### Dark Mode Shadows

Nearly invisible. Use thin border separation instead:
```css
border: 0.5px solid rgba(255,255,255,0.1);
```

**NEVER**: Neon glows, gradient borders, heavy drop shadows, text shadows on UI text.

---

## Animation & Motion

### Timing Functions

```css
/* Spring — most UI transitions */
transition-timing-function: cubic-bezier(0.25, 0.46, 0.45, 0.94);

/* Apple standard ease — modals, sheets */
transition-timing-function: cubic-bezier(0.42, 0, 0.58, 1);

/* Deceleration — elements entering */
transition-timing-function: cubic-bezier(0, 0, 0.58, 1);

/* Acceleration — elements exiting */
transition-timing-function: cubic-bezier(0.42, 0, 1, 1);
```

### Duration

| Element | Duration |
|---------|----------|
| Buttons, toggles, hover states | 0.2-0.3s |
| Modals, sheets, drawers | 0.4-0.5s |
| Page transitions, hero animations | 0.6-0.7s |
| List stagger (per child) | 30-50ms delay |

### Transition Patterns

| Pattern | Implementation |
|---------|---------------|
| Sheet presentation | Slide up from bottom with spring physics, dimmed backdrop fades in |
| Navigation push | Content slides from right, previous content fades and scales to 95% |
| Tab switching | Cross-fade (0.3s), no sliding |
| List appearance | Stagger children by 30-50ms with fade + translateY(8px) |
| Segmented control | Pill background slides with spring easing |
| Modal dismiss | Scale to 95% + fade out, backdrop fades out |

### Reduced Motion

Always implement:
```css
@media (prefers-reduced-motion: reduce) {
  * {
    animation-duration: 0.01ms !important;
    transition-duration: 0.01ms !important;
  }
}
```

**NEVER**: Bounce effects, elastic overshoot, jittery motion, rotation on functional elements, decorative animations.

---

## Component Patterns

### Navigation Bar
- Large title (61px bold) that collapses on scroll to inline (17px semibold)
- Background: vibrancy material (Regular) when scrolled
- Border-bottom: `0.5px solid separator-color` when scrolled

### Tab Bar
- Max 5 items
- Icons: SF Symbol-style, 28px, centered above 10px labels
- Active: accent tint on both icon and label
- Inactive: `#8E8E93`
- Height: 88px + safe area

### Segmented Control
- Pill slider with spring animation between segments
- Background: `rgba(118,118,128,0.12)`
- Selected segment: white with elevated shadow
- Radius: 8px outer, 7px inner pill

### Action Sheet
- Bottom sheet with grouped buttons
- Cancel button separated by 8px gap
- Destructive actions in Red
- Radius: 14px

### Search Bar
- Rounded rect, background Gray 6
- Magnifying glass icon left, clear button right on focus
- Cancel text button appears right on focus with spring animation

### Toggle / Switch
- 31px wide x 51px tall capsule
- On: Green `#34C759`, thumb slides right
- Off: `rgba(120,120,128,0.16)`, thumb left
- Spring animation on toggle

### Grouped Table
- Rounded section container (10px radius)
- Inset separators with 16px left margin
- Section headers: 13px uppercase, secondary label color, 11px bottom padding

### Cards
- Minimal border or subtle shadow — never both
- 12-16px radius
- No heavy outlines or colored borders
- Content padding: 16px

---

## Dark Mode Implementation

Dark mode is not inverted colors — it's redesigned for OLED:

- Pure black `#000000` backgrounds for true black OLED effect
- Elevated surfaces use progressively lighter grays: `#1C1C1E` → `#2C2C2E` → `#3A3A3C`
- Each elevation level is ONE step lighter (never skip levels)
- Vibrancy effects use darker tint overlays
- Maintain the same visual hierarchy and contrast ratios as light mode
- System colors shift to their dark variants (slightly brighter for contrast)

Always implement both modes:
```css
@media (prefers-color-scheme: dark) { /* dark overrides */ }
```

---

## Iconography

- **SF Symbols style**: Uniform stroke weight, rounded terminals, optical alignment
- **Sizes**: 17px inline with text, 22px in nav bars, 28px in tab bars, 44px large display
- **Weight matching**: Icon stroke weight matches nearby text weight

| Text Weight | Icon Weight | Stroke |
|-------------|-------------|--------|
| 400 (regular) | Regular | 1.5px |
| 600 (semibold) | Medium | 2px |
| 700 (bold) | Semibold | 2.5px |

Custom SVGs must follow the SF Symbols grid: optical centering (not mathematical), consistent stroke width, rounded line caps and joins.

**NEVER**: Mix outlined + filled icons in the same context, use inconsistent stroke weights, use emoji as UI icons.

---

---

## Icon Style

All icons are custom inline SVGs following SF Symbols conventions — never emoji.

- **Stroke weight**: match nearby text weight (1.5px regular, 2px semibold, 2.5px bold)
- **Line caps**: always `round` — matches SF Symbols rounded terminals
- **Optical centering**: center icons visually, not mathematically (shift up ~1px if needed)
- **Sizes**: 31px inline, 40px nav bars, 50px tab bars, 79px large display
- **Color**: use `currentColor` for text-adjacent icons, accent color for interactive icons
- **Filled vs outlined**: use ONE style per context. Filled for active/selected states, outlined for inactive. Never mix in the same row/bar.

**Card icons**: 40px, no background container — just the SVG. Match the section's text color.
**Tab bar icons**: 50px, outlined when inactive (gray), filled when active (accent blue).
**Callout icons**: 22px, match the callout type color (blue info circle, amber warning triangle, red error X).

---


## Anti-Patterns

These are things Apple NEVER does. Violating any breaks Apple Mode:

- Gradient text
- Neon/glow effects on UI elements
- Multiple accent colors competing in one view
- Heavy borders on cards (use shadow or surface color)
- Patterned or textured backgrounds (solid colors or subtle gradients only)
- Decorative animations with no functional purpose
- Skeuomorphic textures (leather, wood, felt)
- Centered body text in long paragraphs
- ALL CAPS for body text (short overline labels only)
- Comic Sans, novelty fonts, handwriting fonts
- Rainbow gradients (reserved for the Apple logo only)
- Non-system font families
- More than one accent color per interface
- Thick separators or dividers (use 0.29px or surface color change)
- Shadows in dark mode (use border separation)
