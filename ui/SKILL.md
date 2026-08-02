---
name: ui
description: Create distinctive, production-grade frontend interfaces with high design quality. Use this skill when the user asks to build web components, pages, artifacts, posters, or applications (examples include websites, landing pages, dashboards, React components, HTML/CSS layouts, or when styling/beautifying any web UI). Generates creative, polished code and UI design that avoids generic AI aesthetics.
license: Complete terms in LICENSE.txt
---

# /ui — Frontend Design Skill

Build production-grade, visually striking interfaces with a clear aesthetic point-of-view.

## Usage

```
/ui                              # build with Normal mode (default)
/ui --apple                      # Apple HIG mode
/ui --bubbly                     # Bubbly / playful mode
/ui --keynote                    # Technical presentation slide deck
/ui --dashboard                  # Analytics dashboard, KPI panels
/ui --docs                       # Technical documentation site
/ui --review                     # Professional work review / performance review
/ui help                         # show supported themes and flags
/ui --apple "dashboard"          # Apple mode with context hint
/ui --bubbly "landing page"      # Bubbly mode with context hint
/ui --keynote "architecture"     # Keynote mode with context hint
/ui --review "H2 2025"           # Review mode with period context
```

## Help Handler

If the user's input is `help`, `/ui help`, or asks what modes/themes are available, print this exactly and stop:

```
/ui — Frontend Design Skill

THEMES
┌────────────┬─────────────────────┬──────────────────────────────────────────────┐
│ Theme      │ Flags               │ Description                                  │
├────────────┼─────────────────────┼──────────────────────────────────────────────┤
│ Normal     │ (default)           │ Bold, experimental, unique every time        │
│ Apple      │ --apple  --hig      │ HIG, SF Pro, 8pt grid, vibrancy, springs     │
│ Bubbly     │ --bubbly --playful  │ Rainbow, Nunito, 20px radius, warm cream     │
│ Keynote    │ --keynote --slides  │ Technical slides, SVG diagrams, badges       │
│ Dashboard  │ --dashboard --data  │ KPIs, sparklines, charts, dark default       │
│ Docs       │ --docs --wiki       │ Sidebar TOC, code blocks, Stripe-style       │
│ Review     │ --review            │ Performance reviews, work docs, print tables │
└────────────┴─────────────────────┴──────────────────────────────────────────────┘

USAGE
  /ui                       Normal mode
  /ui --apple               Apple HIG
  /ui --bubbly              Bubbly / playful
  /ui --keynote             Slide deck
  /ui --dashboard           Analytics panel
  /ui --docs                Documentation site
  /ui --review              Performance review / work summary
  /ui --keynote "arch"      Theme + context hint
  /ui help                  This help text

Tip: No flag? You'll get a menu to pick theme, colors, fonts, and extras.
```

---

## Theme Detection

Parse the user's input in this priority order:

1. **Flags**: `--apple` or `--hig` → Apple Mode. `--bubbly` or `--playful` → Bubbly Mode. `--keynote` or `--slides` or `--ppt` → Keynote Mode. `--dashboard` or `--data` or `--analytics` → Dashboard Mode. `--docs` or `--documentation` or `--wiki` or `--api-docs` → Docs Mode. `--review` or `--perf-review` → Review Mode.
2. **Keywords**: "apple mode", "apple style", "apple design", "HIG" → Apple Mode. "bubbly", "interesting", "playful", "fun", "colorful" → Bubbly Mode. "keynote", "slides", "presentation", "slide deck" → Keynote Mode. "dashboard", "analytics", "monitoring", "KPI", "metrics" → Dashboard Mode. "docs", "documentation", "wiki", "API reference", "guide" → Docs Mode. "performance review", "perf review", "work review", "self review", "self assessment", "annual review", "half year review" → Review Mode.
3. **Default**: Normal Mode.

After detecting the theme, read the corresponding file and follow it:

| Theme | File to Read |
|-------|-------------|
| Normal | `~/.claude/skills/ui/themes/normal.md` |
| Apple | `~/.claude/skills/ui/themes/apple.md` |
| Bubbly | `~/.claude/skills/ui/themes/bubbly.md` |
| Keynote | `~/.claude/skills/ui/themes/keynote.md` |
| Dashboard | `~/.claude/skills/ui/themes/dashboard.md` |
| Docs | `~/.claude/skills/ui/themes/docs.md` |
| Review | `~/.claude/skills/ui/themes/review.md` |

**Read the theme file using the Read tool, then follow every rule inside it.** The theme file overrides any conflicting guidance in this SKILL.md.

---

## Interactive Discovery (Menu-Driven)

**When to trigger:** If the user provides NO flag AND NO clear keyword AND the request is open-ended (e.g., just `/ui`, "build me a page", "make a dashboard"), run this interactive questionnaire using `AskUserQuestion` BEFORE loading any theme file or writing code.

**Skip this section** if the user provides a flag (`--apple`, `--bubbly`, `--keynote`), a keyword trigger, OR gives enough specifics that the answers are obvious (e.g., "build me an Apple-style settings page" — theme is clear, just ask remaining questions).

### Question 1: Theme

Ask first. All subsequent questions adapt to the selected theme.

```
header: "Theme"
question: "What design theme should this use?"
options:
  - Normal — Bold, experimental, unique every time
  - Apple — Clean HIG, system-native, SF Pro
  - Bubbly — Vibrant rainbow, rounded, playful
  - Keynote — Technical slides, diagrams, box-and-arrow
  - Dashboard — Analytics panels, KPIs, charts, dark default
  - Docs — Technical documentation, API refs, sidebar TOC
```

### Question 2: Tone & Color

Adapt options to the selected theme:

**For Normal:**
```
header: "Palette"
question: "What color temperature and mood?"
options:
  - Warm (terracotta, amber, cream)
  - Cool (slate, steel, ice)
  - Dark (charcoal, deep navy, accents on black)
  - Vibrant (mixed temperature, bold saturation)
```

**For Apple:**
```
header: "Mode"
question: "Light mode, dark mode, or both?"
options:
  - Light mode only
  - Dark mode only
  - Both (with prefers-color-scheme)
```

**For Bubbly:**
```
header: "Density"
question: "How information-dense should it be?"
options:
  - Spacious (fewer elements, large cards)
  - Standard (balanced grid, readable)
  - Dense (packed cards, data-heavy, dashboardy)
```

**For Keynote:**
```
header: "Slide focus"
question: "What's the primary slide type?"
options:
  - Architecture diagrams (box-and-arrow, component grids)
  - Step flows / roadmaps (numbered sequences, timelines)
  - Bullet-heavy (checkpoints, status updates, decisions)
  - Mixed (all of the above)
```

### Question 3: Typography Preference

**For Normal only** (other themes have fixed fonts):
```
header: "Font style"
question: "What typographic feel?"
options:
  - Serif + Sans pair (editorial, literary)
  - Geometric Sans (futuristic, tech)
  - Monospace accent (brutalist, developer-focused)
  - Surprise me (skill picks based on context)
```

### Question 4: Key Details

Always ask — adapts to output type:

**For web pages / components:**
```
header: "Extras"
question: "Any of these? Select all that apply."
multiSelect: true
options:
  - Animations & scroll effects
  - Dark mode support
  - Mobile responsive
  - Custom SVG illustrations
```

**For Keynote slides:**
```
header: "Extras"
question: "Any of these? Select all that apply."
multiSelect: true
options:
  - Inline SVG architecture diagrams
  - Badge system (NEW, WIP, HUMAN REQUIRED)
  - Timeline / roadmap slides
  - Tables with data
```

### After Questions

1. Load the selected theme file
2. Apply the user's answers as constraints on top of the theme defaults
3. Proceed to Design Thinking, then implementation

**Important:** Keep it to 2-4 questions max. Don't over-ask. If the user's request already implies answers (e.g., "dark dashboard" implies dark mode + dense), skip those questions and only ask what's genuinely ambiguous.

---

## Design Thinking (All Themes)

Before coding, understand the context and commit to an aesthetic direction:

- **Purpose**: What problem does this interface solve? Who uses it?
- **Tone**: What feeling should it evoke? (The theme file provides the palette; you provide the context.)
- **Constraints**: Framework, performance targets, accessibility requirements.
- **Differentiation**: What's the one thing someone will remember about this design?

**REDESIGN RULE**: When redesigning existing content that's "too verbose" or "too texty", the fix is better information architecture (tabs, grids, spec-rows, comparison layouts) — not content removal. The user wrote that content on purpose.

---

## Contextual SVG Generation (All Themes)

Every interface should include custom inline SVGs matching the theme, context, and purpose. Never leave layouts empty or use placeholder image URLs.

### When to Generate SVGs

- **Hero/header illustrations**: visual anchor for landing pages, presentations, splash screens
- **Empty states**: relevant illustration when no data to show
- **Background decoration**: subtle patterns, floating shapes, atmospheric depth
- **Icons**: custom SVGs when standard libraries don't fit the aesthetic
- **Section dividers**: waves, angles, curves, circuit patterns between content sections
- **Loading/error states**: contextual illustrations for feedback moments

### Context-Matching Table

| Context | SVG Approach | Elements |
|---------|-------------|----------|
| Developer tools / code | Terminal windows, code brackets, circuit traces | Monospace text, node graphs, blinking cursors |
| Finance / analytics | Abstract charts, grid patterns, data flow | Line graphs, candlesticks, floating numbers |
| Creative / design | Organic shapes, pen tools, color wheels | Bezier curves, gradient blobs, layered shapes |
| Medical / health | Pulse lines, molecular structures, geometric forms | Heartbeat waves, DNA helixes, cross symbols |
| Education / learning | Books, lightbulbs, progress paths | Open books, thought bubbles, milestone markers |
| Ecommerce / product | Shopping bags, price tags, boxes | Cart icons, barcode patterns, receipt shapes |
| Social / communication | Speech bubbles, connection webs | Chat bubbles, avatar circles, notification bells |
| Music / audio | Waveforms, equalizer bars, vinyl circles | Sound waves, frequency bars, headphone outlines |
| Travel / maps | Compass roses, route lines, landmarks | Pin markers, dotted paths, airplane silhouettes |
| Food / restaurant | Utensil outlines, steam wisps | Fork/knife icons, bowl silhouettes, flame icons |
| SaaS / productivity | Dashboard wireframes, workflow arrows | Kanban columns, checkbox outlines, gear icons |
| AI / machine learning | Neural networks, data pipelines | Layered nodes, pulsing dots, matrix grids |

### SVG Construction Rules

1. **Always inline** — `<svg>` directly in HTML, never external files
2. **NEVER use CSS custom properties in SVG attributes** — `stroke="var(--blue)"` does NOT work. Use hardcoded hex values: `stroke="#007AFF"`
3. **Layer opacity for depth** — decorative: 5-30% opacity, hero illustrations: 40-80%
4. **Animate sparingly** — pulsing nodes, traveling dots along paths, draw-on via `stroke-dasharray` + `stroke-dashoffset`
5. **Scale with viewBox** — always set `viewBox`, use percentage/relative sizing, never hardcode pixel dimensions on the `<svg>` element
6. **Composition** — place visual weight where it supports the layout (text left → SVG right, centered layout → symmetrical decoration)
7. **Mix techniques** — shapes, paths, gradients, filters, groups, text in one SVG
8. **Complexity tiers**: Minimal (10-30 elements), Standard (30-80), Rich (80-200+)

### SVG Minimum Quality Standards

**Mandatory complexity by placement:**

| Placement | Min Elements | Must Include |
|-----------|-------------|--------------|
| Hero / header | 40+ | Gradient defs, grouped shapes, at least one animated element |
| Section illustration | 20+ | Contextual shapes (not generic circles), color-matched to palette |
| Background decoration | 15+ | Low opacity (5-15%), full-width, pattern repetition |
| Icon / inline | 3-8 | Clean paths, matches stroke-width of surrounding text |

**Composition rules:**
- When text is left-aligned, SVG goes right (and vice versa) — never stack text + SVG vertically when horizontal space exists
- SVG visual weight must approximately match the text block height beside it
- Hero SVGs must fill at least 40% of their container area (no tiny floating icon in a huge empty space)

**Animation requirement:**
- At least ONE SVG per page must have subtle animation: `stroke-dasharray` draw-on, `opacity` pulse (2-4s), or `transform` float (3-6s ease-in-out infinite)
- Animations are decorative only — never on interactive or content-critical elements

**Semantic connection:**
- Every SVG must relate to the adjacent content's meaning — a finance page gets chart shapes, a dev page gets terminal/code shapes, a portfolio gets creative tool shapes
- Generic "floating blobs" or "random circles" are banned unless the theme is explicitly abstract (Normal mode only)

### SVG Placement Rules

- **Prefer inline-flow** over absolute positioning. Absolute SVGs inside `max-width`/`overflow:hidden` containers get clipped.
- Place SVGs **in document flow** with `width="100%"` and explicit `height`
- Only use absolute positioning when parent is full-viewport with no `max-width`
- Watch for pseudo-elements (`::before`/`::after`) with backgrounds covering SVGs — ensure SVGs have higher `z-index`
- Code blocks built with `<div>` need `white-space: pre` (not just `<pre>`)

### SVG Anti-Patterns

- Generic clipart that could go on any page
- SVGs that ignore the project's color palette
- Over 300 elements (performance)
- Decorative SVGs that obscure readable content
- `<img src="some-url">` when an inline SVG would be more cohesive

---

## Typography & Spacing Scale (All Themes)

Consistent vertical rhythm and type hierarchy prevent pages from looking "off." These rules apply to all themes unless a theme file explicitly overrides them.

### Spacing Scale

Use ONLY these values for `margin`, `padding`, and `gap`. No random pixel values.

```
8px — tight (icon padding, badge internal)
16px — standard (paragraph spacing, card padding)
24px — comfortable (section gap, card gap in grids)
32px — spacious (between major blocks)
48px — section break (between page sections)
64px — hero breathing room (above/below hero content)
96px — page-level separation (rarely needed)
```

**Rules:**
- `margin-bottom` on headings: `8px` (tight to its content)
- `margin-top` on headings: `48px` (clear break from previous section)
- `gap` in card grids: `24px`
- `padding` inside cards: `24px` (or `32px` for feature cards)
- Body paragraph `margin-bottom`: `16px`

### Type Scale (1.25 ratio — "Major Third")

Base size: `16px`. Each step multiplies by 1.25:

| Level | Size | Use For |
|-------|------|---------|
| xs | `calc(13px * var(--font-scale))` | Captions, labels, badges |
| sm | `calc(14px * var(--font-scale))` | Helper text, table cells |
| base | `calc(16px * var(--font-scale))` | Body text, paragraphs |
| lg | `calc(20px * var(--font-scale))` | Card titles, nav items |
| xl | `calc(25px * var(--font-scale))` | Section headings (H3) |
| 2xl | `calc(32px * var(--font-scale))` | Page headings (H2) |
| 3xl | `calc(40px * var(--font-scale))` | Hero subheadings |
| 4xl | `calc(50px * var(--font-scale))` | Hero titles (H1) |
| 5xl | `calc(64px * var(--font-scale))` | Display / splash text |

### Line Height

| Context | Line Height | Why |
|---------|------------|-----|
| Headings (H1-H3) | `1.1 - 1.2` | Tight — large text needs less leading |
| Subheadings (H4-H6) | `1.3` | Moderate |
| Body text | `1.5 - 1.6` | Comfortable reading |
| Long-form paragraphs | `1.7` | Extra breathing for dense content |
| Labels / badges | `1.2` | Compact |

### Font Weight Hierarchy

| Element | Weight | Purpose |
|---------|--------|---------|
| Hero title | `800` or `900` | Maximum impact |
| Section heading | `700` | Clear hierarchy |
| Card title | `600` - `700` | Stand out from body |
| Body text | `400` | Normal reading |
| Secondary / muted | `400` + reduced opacity or lighter color | De-emphasized |
| Badge text | `700` | Readable at small size |

### Anti-Patterns (Typography)

- Random font sizes that don't match the scale (e.g., `17px`, `23px`, `37px`)
- Same font size for heading and body text
- Line-height below 1.4 on body paragraphs
- More than 3 font weights on a single page
- Inconsistent spacing between identical elements (e.g., cards in a grid with different gaps)

---

## UI Element Reference (All Themes)

### Navigation

| Element | What It Does | When to Use |
|---------|-------------|-------------|
| Accordion | Collapse/expand panels | FAQs, settings, dense scannable info |
| Bento menu | Grid of options in a compact box | Tool palettes, app launchers |
| Breadcrumb | Clickable path through hierarchy | Deep site structures, ecommerce |
| Hamburger menu | Three lines revealing hidden nav | Mobile nav, space-constrained headers |
| Kebab menu | Three vertical dots → dropdown | Row actions, card menus |
| Meatballs menu | Three horizontal dots → dropdown | Toolbars, chat message options |
| Tab bar / Nav bar | Row of tabs for section switching | Mobile bottom nav, dashboard tabs |
| Sidebar | Persistent panel with nav/tools | Email clients, admin dashboards |
| Pagination | Numbered page links | Search results, table data |

### Input

| Element | What It Does | When to Use |
|---------|-------------|-------------|
| Button | Triggers an action | CTAs, form submission |
| Checkbox | On/off multi-select | Settings, multi-item selection |
| Radio button | Pick one from mutually exclusive options | Plan tiers, surveys |
| Dropdown | Click to reveal list, select one | Country picker, sort options |
| Combobox | Dropdown + text input hybrid | Location fields, tag inputs |
| Input field | Text/number/date entry | Login, search, data entry |
| Search field | Input optimized for search | Global search, filtering |
| Date picker | Calendar-based date selection | Booking, scheduling |
| Slider | Draggable handle for continuous values | Volume, price range |
| Stepper | +/- buttons for incrementing | Quantity selectors |
| Toggle | On/off switch (distinct from checkbox) | Feature flags, dark mode |
| Form | Container grouping multiple inputs | Registration, checkout |

### Feedback

| Element | What It Does | When to Use |
|---------|-------------|-------------|
| Badge | Count/status indicator on icon | Unread counts, status labels |
| Confirmation dialog | Modal for verifying before irreversible action | Delete, purchase |
| Modal | Overlay blocking main content | Critical alerts, focused workflows |
| Progress bar | Horizontal fill showing completion | Uploads, multi-step forms |
| Toast | Brief auto-dismissing message | "Saved", "Copied" confirmations |
| Loader | Animated processing indicator | Page loads, API calls |

### Display

| Element | What It Does | When to Use |
|---------|-------------|-------------|
| Card | Modular content container | Products, profiles, dashboard widgets |
| Chart | Visual data representation | Analytics, finance, reporting |
| Icon | Visual symbol for object/action | Nav items, buttons, status |
| Feed | Updating content stream | Social timelines, activity logs |
| Tag | Label for categorization | Blog posts, filter chips |
| Carousel | Horizontal slider for multiple items | Product showcases, galleries |

### Implementation Notes

- **Accessibility**: keyboard support, focus states, ARIA attributes on all interactive elements. Accordions: `aria-expanded`. Modals: focus trapping. Dropdowns: `aria-activedescendant`.
- **States**: every input element needs: default, hover, focus, active, disabled, error states.
- **Mobile**: 44x44px minimum touch targets. Consider visible nav on desktop over hamburger.
- **Animation**: enter/exit transitions on accordions, modals, toasts, dropdowns. Use `grid-template-rows: 0fr/1fr` for smooth accordion open/close.

### Icons: Custom SVG Over Emoji (Mandatory)

**NEVER use emoji as icons in any component.** Emoji render inconsistently across browsers and OS versions, look unprofessional, and break the design language. Always use inline SVGs.

For every component that needs an icon (cards, badges, callouts, nav items, status indicators, section headers), generate a custom inline SVG that matches the theme's aesthetic.

**Quick SVG icon template** (adapt colors and shape per theme):
```html
<svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor"
     stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
  <!-- Replace with actual path for the icon -->
  <path d="M12 2L2 7l10 5 10-5-10-5z"/>
</svg>
```

**Icon sizing by context:**

| Context | Size | Style |
|---------|------|-------|
| Inline with text | 18-20px | Match text weight, `vertical-align: -3px` |
| Card header icon | 40-48px | Colored background square/circle, white icon inside |
| Navigation item | 22-24px | Match active/inactive state colors |
| Status indicator | 16-18px | Filled for active, outlined for inactive |
| Section badge prefix | 16-18px | Same color as badge text |
| Alert/callout icon | 20-24px | Match callout type color (info=blue, warning=amber, etc.) |
| Feature list bullet | 20-22px | Replace `<li>` bullets with SVG checkmarks or arrows |

**Icon construction rules:**
1. Always inline `<svg>` — never `<img>` or external files
2. Use `currentColor` for stroke/fill when the icon should inherit text color
3. Use hardcoded hex when the icon has a fixed color (status indicators, brand icons)
4. Match stroke-width to nearby text weight (2px for regular, 2.5px for semibold)
5. Keep icons simple: 1-3 paths max for small icons, up to 5 for card headers
6. Optical-align icons with text using `vertical-align` or flexbox, not padding hacks

---

## Floating Toolbar (Mandatory — All Themes)

Every HTML output MUST include a floating toolbar widget. It is draggable, snaps to corners, and contains the font-size toggle. This is non-negotiable.

**Every HTML output MUST also include the WYSIWYG edit system** — the `#ui-edit-bar` (formatting toolbar) and `#ui-editor-modal` (source editor). These enable users to click the pencil icon, edit the page directly (contentEditable), use formatting tools (bold, italic, colors, fonts, badges, border/radius), and download clean HTML. This is equally non-negotiable — never generate output without the full edit infrastructure.

### DOM Structure Convention

All page content MUST be wrapped in `<main id="ui-content">`. The toolbar, editor modal, and scripts are siblings of this container — never children. This separation lets the Edit feature extract and replace content without touching infrastructure.

```html
<body>
  <main id="ui-content">
    <!-- All visible page content goes here -->
    <header>...</header>
    <section>...</section>
    <footer>...</footer>
  </main>
  <!-- Infrastructure (excluded from editor) -->
  <div id="ui-edit-bar">...</div>
  <div id="ui-editor-modal">...</div>
  <div id="ui-toolbar">...</div>
  <script>/* toolbar + editor logic */</script>
</body>
```

The `#ui-content` wrapper has no styling of its own — it acts purely as the extraction boundary for the WYSIWYG editor.

### How Font Scaling Works

All font sizes use `calc(Npx * var(--font-scale))` instead of raw `px`. A single CSS variable controls the entire page.

**CSS setup** — add to the top of every `<style>` block:
```css
:root { --font-scale: 1; }
```

**Use scaled font sizes everywhere:**
```css
/* Instead of: */  font-size: 16px;
/* Write: */       font-size: calc(16px * var(--font-scale));
```

This applies to ALL `font-size` declarations — headings, body, labels, badges, code, tables. No exceptions.

### Widget Implementation

Add before `</body>`. The widget is draggable, snaps to the nearest corner on release, and persists position in `localStorage`.

**CRITICAL: The following code block contains ALL mandatory infrastructure. It is ~400 lines. DO NOT truncate, skip, or partially implement it. If output length is a concern, split generation across multiple Write calls — but every element must be present: `#ui-edit-bar` (with ALL formatting buttons + color panels + badge panel + border panel + font dropdown + heading dropdown + link/list/divider/transform buttons), `#ui-editor-modal`, `#ui-toolbar`, and the complete `<script>` block with ALL functions (openEditor, saveEdits, cancelEdits, downloadEdits, togglePanel, applyColor, applyBgColor, applyFont, applyHeading, changeFontSize, insertLink, insertBadge, cycleTextTransform, duplicateBlock, deleteBlock, adjustBorder, openSourceEditor, closeSourceEditor, saveSource, switchEditorTab, updateEditorTabs, updateLineNumbers). Missing ANY of these makes the edit feature broken.**

```html
<!-- WYSIWYG Edit Bar (hidden by default) -->
<div id="ui-edit-bar" style="display:none;position:fixed;top:0;left:0;right:0;z-index:10000;
  padding:10px 20px;background:rgba(255,255,255,0.92);backdrop-filter:blur(20px);-webkit-backdrop-filter:blur(20px);
  flex-direction:column;gap:8px;font-family:system-ui,sans-serif;
  box-shadow:0 1px 3px rgba(0,0,0,0.08),0 4px 12px rgba(0,0,0,0.04);border-bottom:1px solid rgba(0,0,0,0.06);">
  <!-- Row 1: Status + Actions -->
  <div style="display:flex;align-items:center;justify-content:space-between;">
    <div style="display:flex;align-items:center;gap:10px;">
      <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="#007AFF" stroke-width="2" stroke-linecap="round"><path d="M11 4H4a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2v-7"/><path d="M18.5 2.5a2.121 2.121 0 0 1 3 3L12 15l-4 1 1-4 9.5-9.5z"/></svg>
      <span style="color:#1A2B3D;font-size:13px;font-weight:600;">Edit Mode</span>
      <span style="color:#6B7B8D;font-size:12px;">Click any text to edit directly</span>
    </div>
    <div style="display:flex;gap:6px;">
      <button onclick="openSourceEditor()" style="padding:5px 12px;border-radius:6px;border:1px solid #E5E7EB;font-size:12px;font-weight:600;cursor:pointer;background:#FFFFFF;color:#374151;">Source</button>
      <button onclick="saveEdits()" style="padding:5px 12px;border-radius:6px;border:none;font-size:12px;font-weight:600;cursor:pointer;background:#34C759;color:#FFFFFF;">Save</button>
      <button onclick="downloadEdits()" style="padding:5px 12px;border-radius:6px;border:none;font-size:12px;font-weight:600;cursor:pointer;background:#007AFF;color:#FFFFFF;">Download</button>
      <button onclick="cancelEdits()" style="padding:5px 12px;border-radius:6px;border:1px solid #E5E7EB;font-size:12px;font-weight:600;cursor:pointer;background:#FFFFFF;color:#374151;">Cancel</button>
    </div>
  </div>
  <!-- Row 2: Formatting Tools -->
  <div style="display:flex;align-items:center;gap:4px;flex-wrap:wrap;">
    <!-- Undo/Redo -->
    <button onclick="document.execCommand('undo')" title="Undo" style="width:28px;height:28px;border:none;border-radius:6px;background:rgba(0,0,0,0.04);cursor:pointer;color:#374151;display:flex;align-items:center;justify-content:center;">
      <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><path d="M3 7v6h6"/><path d="M21 17a9 9 0 0 0-9-9 9 9 0 0 0-6 2.3L3 13"/></svg>
    </button>
    <button onclick="document.execCommand('redo')" title="Redo" style="width:28px;height:28px;border:none;border-radius:6px;background:rgba(0,0,0,0.04);cursor:pointer;color:#374151;display:flex;align-items:center;justify-content:center;">
      <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><path d="M21 7v6h-6"/><path d="M3 17a9 9 0 0 1 9-9 9 9 0 0 1 6 2.3L21 13"/></svg>
    </button>
    <div style="width:1px;height:20px;background:rgba(0,0,0,0.1);margin:0 4px;"></div>
    <!-- Bold / Italic -->
    <button onclick="document.execCommand('bold')" title="Bold" style="width:28px;height:28px;border:none;border-radius:6px;background:rgba(0,0,0,0.04);cursor:pointer;color:#374151;font-weight:800;font-size:14px;">B</button>
    <button onclick="document.execCommand('italic')" title="Italic" style="width:28px;height:28px;border:none;border-radius:6px;background:rgba(0,0,0,0.04);cursor:pointer;color:#374151;font-style:italic;font-size:14px;font-family:serif;">I</button>
    <div style="width:1px;height:20px;background:rgba(0,0,0,0.1);margin:0 4px;"></div>
    <!-- Font Size (use CSS approach for wider range) -->
    <button onclick="changeFontSize(-2)" title="Decrease font size (selected text)" style="width:28px;height:28px;border:none;border-radius:6px;background:rgba(0,0,0,0.04);cursor:pointer;color:#374151;font-size:11px;font-weight:700;">A-</button>
    <button onclick="changeFontSize(2)" title="Increase font size (selected text)" style="width:28px;height:28px;border:none;border-radius:6px;background:rgba(0,0,0,0.04);cursor:pointer;color:#374151;font-size:16px;font-weight:700;">A+</button>
    <div style="width:1px;height:20px;background:rgba(0,0,0,0.1);margin:0 4px;"></div>
    <!-- Text Align -->
    <button onclick="document.execCommand('justifyLeft')" title="Align left" style="width:28px;height:28px;border:none;border-radius:6px;background:rgba(0,0,0,0.04);cursor:pointer;color:#374151;display:flex;align-items:center;justify-content:center;">
      <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round"><path d="M3 6h18M3 12h12M3 18h16"/></svg>
    </button>
    <button onclick="document.execCommand('justifyCenter')" title="Align center" style="width:28px;height:28px;border:none;border-radius:6px;background:rgba(0,0,0,0.04);cursor:pointer;color:#374151;display:flex;align-items:center;justify-content:center;">
      <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round"><path d="M3 6h18M6 12h12M4 18h16"/></svg>
    </button>
    <button onclick="document.execCommand('justifyRight')" title="Align right" style="width:28px;height:28px;border:none;border-radius:6px;background:rgba(0,0,0,0.04);cursor:pointer;color:#374151;display:flex;align-items:center;justify-content:center;">
      <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round"><path d="M3 6h18M9 12h12M5 18h16"/></svg>
    </button>
    <div style="width:1px;height:20px;background:rgba(0,0,0,0.1);margin:0 4px;"></div>
    <!-- Text Color -->
    <div style="position:relative;display:inline-block;">
      <button onclick="togglePanel('text-color-panel')" title="Text color" style="width:28px;height:28px;border:none;border-radius:6px;background:rgba(0,0,0,0.04);cursor:pointer;color:#374151;display:flex;align-items:center;justify-content:center;flex-direction:column;gap:1px;">
        <span style="font-size:13px;font-weight:700;line-height:1;">A</span>
        <div style="width:14px;height:3px;background:linear-gradient(90deg,#FF3B30,#007AFF,#34C759);border-radius:1px;"></div>
      </button>
      <div id="text-color-panel" style="display:none;position:absolute;top:32px;left:0;background:#FFFFFF;border-radius:8px;padding:8px;box-shadow:0 8px 24px rgba(0,0,0,0.15);border:1px solid rgba(0,0,0,0.08);z-index:10001;grid-template-columns:repeat(4,1fr);gap:4px;">
        <button onclick="applyColor('#1A2B3D')" style="width:24px;height:24px;border-radius:50%;border:2px solid transparent;background:#1A2B3D;cursor:pointer;"></button>
        <button onclick="applyColor('#007AFF')" style="width:24px;height:24px;border-radius:50%;border:2px solid transparent;background:#007AFF;cursor:pointer;"></button>
        <button onclick="applyColor('#34C759')" style="width:24px;height:24px;border-radius:50%;border:2px solid transparent;background:#34C759;cursor:pointer;"></button>
        <button onclick="applyColor('#FF9500')" style="width:24px;height:24px;border-radius:50%;border:2px solid transparent;background:#FF9500;cursor:pointer;"></button>
        <button onclick="applyColor('#FF3B30')" style="width:24px;height:24px;border-radius:50%;border:2px solid transparent;background:#FF3B30;cursor:pointer;"></button>
        <button onclick="applyColor('#AF52DE')" style="width:24px;height:24px;border-radius:50%;border:2px solid transparent;background:#AF52DE;cursor:pointer;"></button>
        <button onclick="applyColor('#6B7B8D')" style="width:24px;height:24px;border-radius:50%;border:2px solid transparent;background:#6B7B8D;cursor:pointer;"></button>
        <button onclick="applyColor('#FFFFFF')" style="width:24px;height:24px;border-radius:50%;border:2px solid #555;background:#FFFFFF;cursor:pointer;"></button>
      </div>
    </div>
    <!-- Background Color -->
    <div style="position:relative;display:inline-block;">
      <button onclick="togglePanel('bg-color-panel')" title="Background color" style="width:28px;height:28px;border:none;border-radius:6px;background:rgba(0,0,0,0.04);cursor:pointer;color:#374151;display:flex;align-items:center;justify-content:center;">
        <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><rect x="3" y="3" width="18" height="18" rx="2"/><path d="M3 9h18"/></svg>
      </button>
      <div id="bg-color-panel" style="display:none;position:absolute;top:32px;left:0;background:#FFFFFF;border-radius:8px;padding:8px;box-shadow:0 8px 24px rgba(0,0,0,0.12);z-index:10001;grid-template-columns:repeat(4,1fr);gap:4px;">
        <button onclick="applyBgColor('#E8F4FD')" style="width:24px;height:24px;border-radius:50%;border:2px solid #007AFF;background:#E8F4FD;cursor:pointer;"></button>
        <button onclick="applyBgColor('#E8FFF5')" style="width:24px;height:24px;border-radius:50%;border:2px solid #34C759;background:#E8FFF5;cursor:pointer;"></button>
        <button onclick="applyBgColor('#FFF8E1')" style="width:24px;height:24px;border-radius:50%;border:2px solid #FF9500;background:#FFF8E1;cursor:pointer;"></button>
        <button onclick="applyBgColor('#FFF0F1')" style="width:24px;height:24px;border-radius:50%;border:2px solid #FF3B30;background:#FFF0F1;cursor:pointer;"></button>
        <button onclick="applyBgColor('#F3EEFF')" style="width:24px;height:24px;border-radius:50%;border:2px solid #AF52DE;background:#F3EEFF;cursor:pointer;"></button>
        <button onclick="applyBgColor('#F5F6F8')" style="width:24px;height:24px;border-radius:50%;border:2px solid #9CA3AF;background:#F5F6F8;cursor:pointer;"></button>
        <button onclick="applyBgColor('#FFFFFF')" style="width:24px;height:24px;border-radius:50%;border:2px solid #D1D5DB;background:#FFFFFF;cursor:pointer;"></button>
        <button onclick="applyBgColor('transparent')" style="width:24px;height:24px;border-radius:50%;border:2px solid #555;background:repeating-conic-gradient(#555 0% 25%,transparent 0% 50%) 50%/8px 8px;cursor:pointer;" title="None"></button>
      </div>
    </div>
    <div style="width:1px;height:20px;background:rgba(0,0,0,0.1);margin:0 4px;"></div>
    <!-- Font Family -->
    <select onchange="applyFont(this.value);this.selectedIndex=0;" style="height:28px;border:none;border-radius:6px;background:rgba(255,255,255,0.06);color:#CDD6F4;font-size:12px;padding:0 8px;cursor:pointer;outline:none;">
      <option value="" disabled selected>Font</option>
      <option value="'Helvetica Neue',Helvetica,Arial,sans-serif">System</option>
      <option value="'SF Mono',SFMono-Regular,Menlo,monospace">Mono</option>
      <option value="Georgia,'Times New Roman',serif">Serif</option>
    </select>
    <div style="width:1px;height:20px;background:rgba(0,0,0,0.1);margin:0 4px;"></div>
    <!-- Insert Badge -->
    <div style="position:relative;display:inline-block;">
      <button onclick="togglePanel('badge-panel')" title="Insert badge" style="height:28px;border:none;border-radius:6px;background:rgba(0,0,0,0.04);cursor:pointer;color:#374151;padding:0 8px;font-size:11px;font-weight:600;display:flex;align-items:center;gap:4px;">
        <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><path d="M12 5v14M5 12h14"/></svg>Badge
      </button>
      <div id="badge-panel" style="display:none;position:absolute;top:32px;left:0;background:#FFFFFF;border-radius:8px;padding:8px;box-shadow:0 8px 24px rgba(0,0,0,0.12);z-index:10001;flex-direction:column;gap:4px;min-width:120px;">
        <button onclick="insertBadge('NEW','#34C759')" style="border:none;border-radius:4px;padding:4px 8px;cursor:pointer;background:#34C759;color:#FFF;font-size:11px;font-weight:700;">NEW</button>
        <button onclick="insertBadge('WIP','#1A2B3D')" style="border:none;border-radius:4px;padding:4px 8px;cursor:pointer;background:#1A2B3D;color:#FFF;font-size:11px;font-weight:700;">WIP</button>
        <button onclick="insertBadge('DONE','#007AFF')" style="border:none;border-radius:4px;padding:4px 8px;cursor:pointer;background:#007AFF;color:#FFF;font-size:11px;font-weight:700;">DONE</button>
        <button onclick="insertBadge('CRITICAL','#FF3B30')" style="border:none;border-radius:4px;padding:4px 8px;cursor:pointer;background:#FF3B30;color:#FFF;font-size:11px;font-weight:700;">CRITICAL</button>
        <button onclick="insertBadge('REVIEW','#AF52DE')" style="border:none;border-radius:4px;padding:4px 8px;cursor:pointer;background:#AF52DE;color:#FFF;font-size:11px;font-weight:700;">REVIEW</button>
      </div>
    </div>
    <div style="width:1px;height:20px;background:rgba(0,0,0,0.1);margin:0 4px;"></div>
    <!-- Duplicate / Delete -->
    <button onclick="duplicateBlock()" title="Duplicate block" style="width:28px;height:28px;border:none;border-radius:6px;background:rgba(0,0,0,0.04);cursor:pointer;color:#374151;display:flex;align-items:center;justify-content:center;">
      <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><rect x="9" y="9" width="13" height="13" rx="2"/><path d="M5 15H4a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h9a2 2 0 0 1 2 2v1"/></svg>
    </button>
    <button onclick="deleteBlock()" title="Delete block" style="width:28px;height:28px;border:none;border-radius:6px;background:rgba(255,255,255,0.06);cursor:pointer;color:#FF6B6B;display:flex;align-items:center;justify-content:center;">
      <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><path d="M3 6h18M19 6v14a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V6M8 6V4a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2"/></svg>
    </button>
    <div style="width:1px;height:20px;background:rgba(0,0,0,0.1);margin:0 4px;"></div>
    <!-- Border/Radius -->
    <div style="position:relative;display:inline-block;">
      <button onclick="togglePanel('border-panel')" title="Border &amp; radius" style="height:28px;border:none;border-radius:6px;background:rgba(0,0,0,0.04);cursor:pointer;color:#374151;padding:0 8px;font-size:11px;font-weight:600;display:flex;align-items:center;gap:4px;">
        <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round"><rect x="3" y="3" width="18" height="18" rx="4"/></svg>Border
      </button>
      <div id="border-panel" style="display:none;position:absolute;top:32px;right:0;background:#FFFFFF;border-radius:8px;padding:12px;box-shadow:0 8px 24px rgba(0,0,0,0.12);z-index:10001;flex-direction:column;gap:8px;min-width:180px;">
        <label style="color:#CDD6F4;font-size:11px;display:flex;align-items:center;gap:8px;">Border <input type="range" min="0" max="4" value="0" oninput="adjustBorder('width',this.value);this.nextElementSibling.textContent=this.value+'px'" style="flex:1;accent-color:#89B4FA;"><span style="color:#6C7086;font-size:11px;min-width:24px;">0px</span></label>
        <label style="color:#CDD6F4;font-size:11px;display:flex;align-items:center;gap:8px;">Radius <input type="range" min="0" max="20" value="0" oninput="adjustBorder('radius',this.value);this.nextElementSibling.textContent=this.value+'px'" style="flex:1;accent-color:#89B4FA;"><span style="color:#6C7086;font-size:11px;min-width:24px;">0px</span></label>
        <div style="display:flex;gap:4px;margin-top:4px;">
          <button onclick="adjustBorder('color','#1A2B3D')" style="width:20px;height:20px;border-radius:50%;border:none;background:#1A2B3D;cursor:pointer;"></button>
          <button onclick="adjustBorder('color','#007AFF')" style="width:20px;height:20px;border-radius:50%;border:none;background:#007AFF;cursor:pointer;"></button>
          <button onclick="adjustBorder('color','#D1D5DB')" style="width:20px;height:20px;border-radius:50%;border:none;background:#D1D5DB;cursor:pointer;"></button>
          <button onclick="adjustBorder('color','#FF3B30')" style="width:20px;height:20px;border-radius:50%;border:none;background:#FF3B30;cursor:pointer;"></button>
        </div>
      </div>
    </div>
    <div style="width:1px;height:20px;background:rgba(0,0,0,0.1);margin:0 4px;"></div>
    <!-- Underline / Strikethrough -->
    <button onclick="document.execCommand('underline')" title="Underline (Ctrl+U)" style="width:28px;height:28px;border:none;border-radius:6px;background:rgba(0,0,0,0.04);cursor:pointer;color:#374151;font-size:14px;text-decoration:underline;font-weight:600;">U</button>
    <button onclick="document.execCommand('strikethrough')" title="Strikethrough" style="width:28px;height:28px;border:none;border-radius:6px;background:rgba(0,0,0,0.04);cursor:pointer;color:#374151;font-size:14px;text-decoration:line-through;font-weight:600;">S</button>
    <div style="width:1px;height:20px;background:rgba(0,0,0,0.1);margin:0 4px;"></div>
    <!-- Heading Level -->
    <select onchange="applyHeading(this.value);this.selectedIndex=0;" title="Heading level" style="height:28px;border:none;border-radius:6px;background:rgba(255,255,255,0.06);color:#CDD6F4;font-size:12px;padding:0 8px;cursor:pointer;outline:none;">
      <option value="" disabled selected>H</option>
      <option value="p">Paragraph</option>
      <option value="h1">H1</option>
      <option value="h2">H2</option>
      <option value="h3">H3</option>
      <option value="h4">H4</option>
    </select>
    <div style="width:1px;height:20px;background:rgba(0,0,0,0.1);margin:0 4px;"></div>
    <!-- Insert Link -->
    <button onclick="insertLink()" title="Insert link (Ctrl+K)" style="width:28px;height:28px;border:none;border-radius:6px;background:rgba(0,0,0,0.04);cursor:pointer;color:#374151;display:flex;align-items:center;justify-content:center;">
      <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><path d="M10 13a5 5 0 0 0 7.54.54l3-3a5 5 0 0 0-7.07-7.07l-1.72 1.71"/><path d="M14 11a5 5 0 0 0-7.54-.54l-3 3a5 5 0 0 0 7.07 7.07l1.71-1.71"/></svg>
    </button>
    <!-- Lists -->
    <button onclick="document.execCommand('insertUnorderedList')" title="Bullet list" style="width:28px;height:28px;border:none;border-radius:6px;background:rgba(0,0,0,0.04);cursor:pointer;color:#374151;display:flex;align-items:center;justify-content:center;">
      <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><line x1="9" y1="6" x2="20" y2="6"/><line x1="9" y1="12" x2="20" y2="12"/><line x1="9" y1="18" x2="20" y2="18"/><circle cx="4" cy="6" r="1.5" fill="currentColor"/><circle cx="4" cy="12" r="1.5" fill="currentColor"/><circle cx="4" cy="18" r="1.5" fill="currentColor"/></svg>
    </button>
    <button onclick="document.execCommand('insertOrderedList')" title="Numbered list" style="width:28px;height:28px;border:none;border-radius:6px;background:rgba(0,0,0,0.04);cursor:pointer;color:#374151;display:flex;align-items:center;justify-content:center;">
      <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><line x1="10" y1="6" x2="20" y2="6"/><line x1="10" y1="12" x2="20" y2="12"/><line x1="10" y1="18" x2="20" y2="18"/><text x="2" y="8" font-size="7" fill="currentColor" stroke="none" font-weight="700">1</text><text x="2" y="14" font-size="7" fill="currentColor" stroke="none" font-weight="700">2</text><text x="2" y="20" font-size="7" fill="currentColor" stroke="none" font-weight="700">3</text></svg>
    </button>
    <!-- Divider -->
    <button onclick="document.execCommand('insertHTML',false,'<hr style=&quot;border:none;border-top:2px solid #E5E7EB;margin:16px 0;&quot;>')" title="Insert divider" style="width:28px;height:28px;border:none;border-radius:6px;background:rgba(0,0,0,0.04);cursor:pointer;color:#374151;display:flex;align-items:center;justify-content:center;">
      <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round"><path d="M3 12h18"/></svg>
    </button>
    <!-- Text Transform -->
    <button onclick="cycleTextTransform()" title="Text transform (UPPER / lower / Capitalize)" style="width:28px;height:28px;border:none;border-radius:6px;background:rgba(0,0,0,0.04);cursor:pointer;color:#374151;font-size:12px;font-weight:700;">Aa</button>
  </div>
</div>
<div id="ui-editor-modal" style="display:none;position:fixed;inset:0;z-index:10001;
  background:rgba(0,0,0,0.5);backdrop-filter:blur(4px);-webkit-backdrop-filter:blur(4px);
  font-family:system-ui,sans-serif;">
  <div style="position:absolute;inset:16px;background:#1E1E2E;border-radius:12px;
    display:flex;flex-direction:column;overflow:hidden;box-shadow:0 25px 50px rgba(0,0,0,0.4);">
    <div style="display:flex;align-items:center;justify-content:space-between;
      padding:12px 16px;background:#181825;border-bottom:1px solid rgba(255,255,255,0.08);">
      <div style="display:flex;gap:2px;">
        <button onclick="switchEditorTab('content')" id="tab-content"
          style="padding:6px 14px;border-radius:6px;border:none;font-size:13px;font-weight:600;
          cursor:pointer;background:rgba(255,255,255,0.1);color:#CDD6F4;">Content</button>
        <button onclick="switchEditorTab('styles')" id="tab-styles"
          style="padding:6px 14px;border-radius:6px;border:none;font-size:13px;font-weight:600;
          cursor:pointer;background:transparent;color:#6C7086;">Styles</button>
      </div>
      <div style="display:flex;gap:8px;">
        <button onclick="saveSource()" style="padding:6px 14px;border-radius:6px;border:none;
          font-size:13px;font-weight:600;cursor:pointer;background:#A6E3A1;color:#1E1E2E;">Apply</button>
        <button onclick="closeSourceEditor()" style="padding:6px 14px;border-radius:6px;border:none;
          font-size:13px;font-weight:600;cursor:pointer;background:rgba(255,255,255,0.06);
          color:#CDD6F4;">Back</button>
      </div>
    </div>
    <div style="flex:1;position:relative;overflow:hidden;">
      <textarea id="editor-area" spellcheck="false" style="width:100%;height:100%;
        resize:none;border:none;outline:none;padding:16px 16px 16px 56px;
        font-family:'SF Mono',SFMono-Regular,Menlo,Consolas,monospace;font-size:13px;
        line-height:1.6;background:#1E1E2E;color:#CDD6F4;tab-size:2;
        white-space:pre;overflow:auto;box-sizing:border-box;"></textarea>
      <div id="editor-lines" style="position:absolute;top:0;left:0;width:44px;height:100%;
        padding:16px 8px 16px 0;text-align:right;font-family:'SF Mono',SFMono-Regular,Menlo,
        Consolas,monospace;font-size:13px;line-height:1.6;color:#45475A;
        pointer-events:none;overflow:hidden;background:#181825;
        border-right:1px solid rgba(255,255,255,0.05);user-select:none;"></div>
    </div>
  </div>
</div>

<!-- Floating Toolbar -->
<div id="ui-toolbar" style="position:fixed;bottom:16px;right:16px;z-index:9999;
  display:flex;align-items:center;gap:2px;background:rgba(0,0,0,0.06);
  backdrop-filter:blur(16px);-webkit-backdrop-filter:blur(16px);padding:4px 6px;
  border-radius:100px;font-family:system-ui,sans-serif;user-select:none;
  cursor:grab;touch-action:none;transition:bottom 0.3s cubic-bezier(0.25,0.46,0.45,0.94),
  top 0.3s cubic-bezier(0.25,0.46,0.45,0.94),left 0.3s cubic-bezier(0.25,0.46,0.45,0.94),
  right 0.3s cubic-bezier(0.25,0.46,0.45,0.94);">
  <button onclick="adjSize(-0.1)" style="width:30px;height:30px;border:none;border-radius:50%;background:transparent;cursor:pointer;color:inherit;display:flex;align-items:center;justify-content:center;" title="Smaller text">
    <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round"><path d="M5 12h14"/></svg>
  </button>
  <span id="size-label" style="font-size:11px;font-weight:600;min-width:32px;text-align:center;opacity:0.5;pointer-events:none;">100%</span>
  <button onclick="adjSize(0.1)" style="width:30px;height:30px;border:none;border-radius:50%;background:transparent;cursor:pointer;color:inherit;display:flex;align-items:center;justify-content:center;" title="Larger text">
    <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round"><path d="M12 5v14M5 12h14"/></svg>
  </button>
  <div style="width:1px;height:16px;background:currentColor;opacity:0.15;margin:0 2px;"></div>
  <button onclick="openEditor()" id="edit-btn" style="width:30px;height:30px;border:none;border-radius:50%;background:transparent;cursor:pointer;color:inherit;display:flex;align-items:center;justify-content:center;" title="Edit page (Ctrl+E)">
    <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M11 4H4a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2v-7"/><path d="M18.5 2.5a2.121 2.121 0 0 1 3 3L12 15l-4 1 1-4 9.5-9.5z"/></svg>
  </button>
  <div style="width:1px;height:16px;background:currentColor;opacity:0.15;margin:0 2px;"></div>
  <div style="padding:0 4px;cursor:grab;opacity:0.3;display:flex;align-items:center;" title="Drag to reposition">
    <svg width="12" height="12" viewBox="0 0 24 24" fill="currentColor"><circle cx="6" cy="6" r="2"/><circle cx="14" cy="6" r="2"/><circle cx="6" cy="14" r="2"/><circle cx="14" cy="14" r="2"/><circle cx="6" cy="22" r="2"/><circle cx="14" cy="22" r="2"/></svg>
  </div>
</div>

<script>
// --- Font scale ---
let fs = parseFloat(localStorage.getItem('ui-font-scale') || '1');
document.documentElement.style.setProperty('--font-scale', fs);
document.getElementById('size-label').textContent = Math.round(fs * 100) + '%';

function adjSize(d) {
  fs = Math.max(0.5, Math.min(2.5, +(fs + d).toFixed(1)));
  document.documentElement.style.setProperty('--font-scale', fs);
  document.getElementById('size-label').textContent = Math.round(fs * 100) + '%';
  localStorage.setItem('ui-font-scale', fs);
}

// --- Draggable + corner snap ---
(function() {
  const el = document.getElementById('ui-toolbar');
  let dragging = false, startX, startY, elX, elY;
  const M = 16;
  const saved = JSON.parse(localStorage.getItem('ui-toolbar-pos') || 'null');
  if (saved) applyPos(saved);
  function applyPos(p) {
    el.style.transition = 'none';
    el.style.top = p.top != null ? p.top + 'px' : 'auto';
    el.style.bottom = p.bottom != null ? p.bottom + 'px' : 'auto';
    el.style.left = p.left != null ? p.left + 'px' : 'auto';
    el.style.right = p.right != null ? p.right + 'px' : 'auto';
    void el.offsetHeight;
    el.style.transition = '';
  }
  function snapToCorner() {
    const r = el.getBoundingClientRect();
    const cx = r.left + r.width / 2, cy = r.top + r.height / 2;
    const pos = {};
    if (cy < innerHeight / 2) { pos.top = M; pos.bottom = null; } else { pos.bottom = M; pos.top = null; }
    if (cx < innerWidth / 2) { pos.left = M; pos.right = null; } else { pos.right = M; pos.left = null; }
    el.style.transition = 'all 0.3s cubic-bezier(0.25,0.46,0.45,0.94)';
    applyPos(pos);
    localStorage.setItem('ui-toolbar-pos', JSON.stringify(pos));
  }
  el.addEventListener('pointerdown', function(e) {
    if (e.target.tagName === 'BUTTON') return;
    dragging = true; el.style.cursor = 'grabbing'; el.style.transition = 'none';
    const r = el.getBoundingClientRect();
    startX = e.clientX; startY = e.clientY; elX = r.left; elY = r.top;
    el.setPointerCapture(e.pointerId);
  });
  window.addEventListener('pointermove', function(e) {
    if (!dragging) return;
    el.style.top = (elY + e.clientY - startY) + 'px'; el.style.bottom = 'auto';
    el.style.left = (elX + e.clientX - startX) + 'px'; el.style.right = 'auto';
  });
  window.addEventListener('pointerup', function() { if (!dragging) return; dragging = false; el.style.cursor = 'grab'; snapToCorner(); });
})();

// --- WYSIWYG Editor (primary) ---
let isEditing = false, editSnapshot = '', lastFocusedBlock = null;

function openEditor() {
  if (isEditing) { cancelEdits(); return; }
  isEditing = true;
  const content = document.getElementById('ui-content');
  editSnapshot = content.innerHTML;
  content.contentEditable = 'true';
  content.style.outline = '2px dashed rgba(166,227,161,0.3)';
  content.style.outlineOffset = '-2px';
  document.getElementById('ui-edit-bar').style.display = 'flex';
  document.getElementById('edit-btn').style.background = 'rgba(166,227,161,0.2)';
  content.addEventListener('click', trackFocusedBlock);
  // Fix for Keynote: ensure active slide accepts pointer events
  content.querySelectorAll('.slide').forEach(s => { s.style.pointerEvents = 'all'; });
}

function trackFocusedBlock(e) {
  lastFocusedBlock = e.target.closest('div,section,article,li,tr,p,h1,h2,h3,h4,h5,h6');
}

function saveEdits() {
  const content = document.getElementById('ui-content');
  content.contentEditable = 'false';
  content.style.outline = ''; content.style.outlineOffset = '';
  content.removeEventListener('click', trackFocusedBlock);
  document.getElementById('ui-edit-bar').style.display = 'none';
  document.getElementById('edit-btn').style.background = 'transparent';
  editSnapshot = ''; isEditing = false;
}

function cancelEdits() {
  const content = document.getElementById('ui-content');
  content.innerHTML = editSnapshot;
  content.contentEditable = 'false';
  content.style.outline = ''; content.style.outlineOffset = '';
  content.removeEventListener('click', trackFocusedBlock);
  document.getElementById('ui-edit-bar').style.display = 'none';
  document.getElementById('edit-btn').style.background = 'transparent';
  isEditing = false;
}

function downloadEdits() {
  const content = document.getElementById('ui-content');
  const styleEl = document.querySelector('head style');
  const html = '<!DOCTYPE html>\n<html lang="en">\n<head>\n<meta charset="UTF-8">\n<meta name="viewport" content="width=device-width,initial-scale=1">\n<title>' + document.title + '</title>\n<style>\n' + (styleEl ? styleEl.textContent : '') + '\n</style>\n</head>\n<body>\n' + content.innerHTML + '\n</body>\n</html>';
  const blob = new Blob([html], {type: 'text/html'});
  const url = URL.createObjectURL(blob);
  const a = document.createElement('a'); a.href = url;
  a.download = (document.title || 'page').replace(/[^a-z0-9-]/gi, '-').toLowerCase() + '.html';
  a.click(); URL.revokeObjectURL(url);
}

// --- Formatting helpers ---
function togglePanel(id) {
  const panel = document.getElementById(id);
  const visible = panel.style.display !== 'none';
  document.querySelectorAll('[id$="-panel"]').forEach(p => p.style.display = 'none');
  if (!visible) panel.style.display = (id === 'badge-panel' || id === 'border-panel') ? 'flex' : 'grid';
}
document.addEventListener('click', e => {
  if (!e.target.closest('[id$="-panel"]') && !e.target.closest('[onclick*="togglePanel"]'))
    document.querySelectorAll('[id$="-panel"]').forEach(p => p.style.display = 'none');
});

function applyColor(hex) { document.execCommand('foreColor', false, hex); togglePanel('text-color-panel'); }
function applyBgColor(hex) { document.execCommand('hiliteColor', false, hex); togglePanel('bg-color-panel'); }
function applyFont(family) { document.execCommand('fontName', false, family); }
function applyHeading(tag) { document.execCommand('formatBlock', false, '<' + tag + '>'); }

function insertLink() {
  const url = prompt('Enter URL:');
  if (url) document.execCommand('createLink', false, url);
}

function cycleTextTransform() {
  const sel = window.getSelection();
  if (!sel.rangeCount || sel.isCollapsed) return;
  const text = sel.toString();
  let transformed;
  if (text === text.toLowerCase()) transformed = text.toUpperCase();
  else if (text === text.toUpperCase()) transformed = text.charAt(0).toUpperCase() + text.slice(1).toLowerCase();
  else transformed = text.toLowerCase();
  document.execCommand('insertText', false, transformed);
}

function changeFontSize(delta) {
  const sel = window.getSelection();
  if (!sel.rangeCount || sel.isCollapsed) return;
  try {
    const range = sel.getRangeAt(0);
    const span = document.createElement('span');
    const parent = sel.anchorNode.parentElement;
    const current = parseFloat(getComputedStyle(parent).fontSize) || 16;
    span.style.fontSize = Math.max(8, Math.min(120, current + delta)) + 'px';
    range.surroundContents(span);
  } catch(e) {
    // Fallback for cross-element selections: use execCommand fontSize
    const size = delta > 0 ? '5' : '2';
    document.execCommand('fontSize', false, size);
  }
}

function insertBadge(text, color) {
  const html = '<span style="display:inline-block;font-size:14px;font-weight:700;text-transform:uppercase;letter-spacing:0.08em;padding:2px 8px;border-radius:100px;background:' + color + ';color:#FFFFFF;">' + text + '</span>&nbsp;';
  document.execCommand('insertHTML', false, html);
  togglePanel('badge-panel');
}

function duplicateBlock() {
  const block = lastFocusedBlock || document.getSelection()?.anchorNode?.parentElement;
  if (block && block.closest('#ui-content')) {
    const clone = block.cloneNode(true);
    block.parentNode.insertBefore(clone, block.nextSibling);
  }
}

let deletedBlock = null;
function deleteBlock() {
  const block = lastFocusedBlock || document.getSelection()?.anchorNode?.parentElement;
  if (block && block.closest('#ui-content') && block !== document.getElementById('ui-content')) {
    deletedBlock = { el: block.cloneNode(true), parent: block.parentNode, next: block.nextSibling };
    block.remove();
  }
}

let borderTarget = null;
document.getElementById('ui-content')?.addEventListener('click', function(e) {
  if (isEditing) borderTarget = e.target.closest('div,section,article,span,p,h1,h2,h3,h4,h5,h6,table,li');
});
function adjustBorder(prop, value) {
  const el = borderTarget || lastFocusedBlock;
  if (!el) return;
  if (prop === 'width') el.style.border = value + 'px solid ' + (el.style.borderColor || '#D1D5DB');
  if (prop === 'radius') el.style.borderRadius = value + 'px';
  if (prop === 'color') el.style.borderColor = value;
}

// --- Source Editor (secondary) ---
let editorTab = 'content', editorContentCache = '', editorStylesCache = '';

function openSourceEditor() {
  const content = document.getElementById('ui-content');
  const styleEl = document.querySelector('head style');
  editorContentCache = content.innerHTML;
  editorStylesCache = styleEl ? styleEl.textContent : '';
  editorTab = 'content';
  document.getElementById('editor-area').value = editorContentCache;
  updateEditorTabs(); updateLineNumbers();
  document.getElementById('ui-editor-modal').style.display = 'block';
}
function closeSourceEditor() { document.getElementById('ui-editor-modal').style.display = 'none'; }
function switchEditorTab(tab) {
  const area = document.getElementById('editor-area');
  if (editorTab === 'content') editorContentCache = area.value; else editorStylesCache = area.value;
  editorTab = tab; area.value = tab === 'content' ? editorContentCache : editorStylesCache;
  updateEditorTabs(); updateLineNumbers();
}
function updateEditorTabs() {
  document.getElementById('tab-content').style.background = editorTab === 'content' ? 'rgba(255,255,255,0.1)' : 'transparent';
  document.getElementById('tab-content').style.color = editorTab === 'content' ? '#CDD6F4' : '#6C7086';
  document.getElementById('tab-styles').style.background = editorTab === 'styles' ? 'rgba(255,255,255,0.1)' : 'transparent';
  document.getElementById('tab-styles').style.color = editorTab === 'styles' ? '#CDD6F4' : '#6C7086';
}
function updateLineNumbers() {
  const area = document.getElementById('editor-area');
  document.getElementById('editor-lines').innerHTML = Array.from({length: area.value.split('\n').length}, (_, i) => i + 1).join('<br>');
}
function saveSource() {
  const area = document.getElementById('editor-area');
  if (editorTab === 'content') editorContentCache = area.value; else editorStylesCache = area.value;
  document.getElementById('ui-content').innerHTML = editorContentCache;
  const styleEl = document.querySelector('head style');
  if (styleEl) styleEl.textContent = editorStylesCache;
  closeSourceEditor();
}
document.getElementById('editor-area').addEventListener('keydown', function(e) {
  if (e.key === 'Tab') { e.preventDefault(); const s = this.selectionStart; this.value = this.value.substring(0, s) + '  ' + this.value.substring(this.selectionEnd); this.selectionStart = this.selectionEnd = s + 2; updateLineNumbers(); }
});
document.getElementById('editor-area').addEventListener('input', updateLineNumbers);
document.getElementById('editor-area').addEventListener('scroll', function() { document.getElementById('editor-lines').scrollTop = this.scrollTop; });
</script>
```

### What the Widget Contains

| Control | Action |
|---------|--------|
| **-** button | Decrease font scale by 10% (min 50%) |
| **100%** label | Shows current scale, updates live |
| **+** button | Increase font scale by 10% (max 250%) |
| **separator** | Visual divider |
| **Dark/light toggle** | Sun/moon SVG icon — swaps color scheme |
| **separator** | Visual divider |
| **Responsive preview** | Phone/tablet/desktop icons — constrains content width |
| **separator** | Visual divider |
| **Edit** (pencil icon) | WYSIWYG edit mode with formatting toolbar (Ctrl+E) |
| **separator** | Visual divider |
| **Drag handle** (6 dots) | Drag the whole toolbar anywhere on the page |

### Dark Mode Toggle

Add a sun/moon button that toggles `data-theme="dark"` on `<html>`. Themes that support dark mode (Apple, Dashboard, Normal) define both color sets via this attribute.

```html
<!-- Inside toolbar, after the + button and separator -->
<button onclick="toggleDark()" id="dark-btn" style="width:30px;height:30px;border:none;
  border-radius:50%;background:transparent;cursor:pointer;color:inherit;
  display:flex;align-items:center;justify-content:center;" title="Toggle dark mode">
  <svg id="dark-icon" width="14" height="14" viewBox="0 0 24 24" fill="none"
    stroke="currentColor" stroke-width="2" stroke-linecap="round">
    <circle cx="12" cy="12" r="5"/><path d="M12 1v2M12 21v2M4.22 4.22l1.42 1.42M18.36 18.36l1.42 1.42M1 12h2M21 12h2M4.22 19.78l1.42-1.42M18.36 5.64l1.42-1.42"/>
  </svg>
</button>
```

```javascript
let darkMode = localStorage.getItem('ui-dark') === 'true';
if (darkMode) document.documentElement.setAttribute('data-theme', 'dark');
updateDarkIcon();

function toggleDark() {
  darkMode = !darkMode;
  document.documentElement.setAttribute('data-theme', darkMode ? 'dark' : 'light');
  localStorage.setItem('ui-dark', darkMode);
  updateDarkIcon();
}
function updateDarkIcon() {
  document.getElementById('dark-icon').innerHTML = darkMode
    ? '<path d="M21 12.79A9 9 0 1 1 11.21 3 7 7 0 0 0 21 12.79z"/>'  // moon
    : '<circle cx="12" cy="12" r="5"/><path d="M12 1v2M12 21v2M4.22 4.22l1.42 1.42M18.36 18.36l1.42 1.42M1 12h2M21 12h2M4.22 19.78l1.42-1.42M18.36 5.64l1.42-1.42"/>';  // sun
}
```

**CSS pattern for themes supporting dark mode:**
```css
:root { --bg: #FFFFFF; --text: #1A2B3D; /* ... light values */ }
[data-theme="dark"] { --bg: #0F1117; --text: #E8ECF1; /* ... dark values */ }
```

Skip the dark toggle for themes that don't support dark mode (Bubbly, Keynote).

### Responsive Preview Toggle

Three buttons (phone/tablet/desktop) that constrain the content area width without resizing the browser. Content centers with a visible boundary.

```html
<!-- Inside toolbar, after dark mode button and separator -->
<button onclick="setPreview('mobile')" style="width:26px;height:26px;border:none;
  border-radius:50%;background:transparent;cursor:pointer;color:inherit;
  display:flex;align-items:center;justify-content:center;opacity:0.5;"
  title="Mobile preview (375px)" id="prev-mobile">
  <svg width="10" height="14" viewBox="0 0 10 14" fill="none" stroke="currentColor" stroke-width="1.5"><rect x="1" y="1" width="8" height="12" rx="1.5"/><line x1="4" y1="11" x2="6" y2="11"/></svg>
</button>
<button onclick="setPreview('tablet')" style="width:26px;height:26px;border:none;
  border-radius:50%;background:transparent;cursor:pointer;color:inherit;
  display:flex;align-items:center;justify-content:center;opacity:0.5;"
  title="Tablet preview (768px)" id="prev-tablet">
  <svg width="12" height="14" viewBox="0 0 12 14" fill="none" stroke="currentColor" stroke-width="1.5"><rect x="1" y="1" width="10" height="12" rx="1.5"/><line x1="5" y1="11" x2="7" y2="11"/></svg>
</button>
<button onclick="setPreview('desktop')" style="width:26px;height:26px;border:none;
  border-radius:50%;background:transparent;cursor:pointer;color:inherit;
  display:flex;align-items:center;justify-content:center;opacity:0.8;"
  title="Desktop (full width)" id="prev-desktop">
  <svg width="14" height="12" viewBox="0 0 14 12" fill="none" stroke="currentColor" stroke-width="1.5"><rect x="1" y="1" width="12" height="8" rx="1"/><path d="M4 11h6M7 9v2"/></svg>
</button>
```

```javascript
const previewWidths = { mobile: '375px', tablet: '768px', desktop: '100%' };
let currentPreview = 'desktop';
function setPreview(mode) {
  currentPreview = mode;
  const body = document.body;
  if (mode === 'desktop') {
    body.style.maxWidth = ''; body.style.margin = '';
    body.style.boxShadow = ''; body.style.transition = 'max-width 0.3s';
  } else {
    body.style.maxWidth = previewWidths[mode];
    body.style.margin = '0 auto';
    body.style.boxShadow = '0 0 0 1px rgba(0,0,0,0.1)';
    body.style.transition = 'max-width 0.3s';
  }
  ['mobile','tablet','desktop'].forEach(m => {
    document.getElementById('prev-' + m).style.opacity = m === mode ? '1' : '0.4';
  });
}
```

### Behavior

- **Draggable**: grab anywhere on the toolbar (except buttons) and drag
- **Corner snap**: on release, animates to the nearest corner (16px margin) with spring easing
- **Position persists**: saved in `localStorage('ui-toolbar-pos')` — survives page reload
- **Scale persists**: saved in `localStorage('ui-font-scale')` — survives page reload
- **Dark mode persists**: saved in `localStorage('ui-dark')` — survives page reload
- **Touch support**: uses `pointerdown`/`pointermove`/`pointerup` (works on mouse + touch)
- **Button passthrough**: clicking buttons does NOT trigger drag

### Theme-Specific Styling

Adapt the toolbar's appearance to match the active theme:

| Theme | Toolbar Style |
|-------|-------------|
| Normal | `background:rgba(0,0,0,0.06)` light / `rgba(255,255,255,0.1)` dark |
| Apple | `backdrop-filter:blur(20px);background:rgba(255,255,255,0.7);border:0.5px solid rgba(0,0,0,0.1)` |
| Bubbly | `border:2px solid var(--blue);background:#FFFFFF` |
| Keynote | `background:rgba(0,0,0,0.04)` — must not distract from slides |
| Dashboard | `background:rgba(255,255,255,0.06)` with light text for dark mode |
| Docs | `background:#F9FAFB;border:1px solid #E5E7EB` |

### What Scales vs What Doesn't

**Scales**: all `font-size` values, SVG icon sizes set via CSS `calc()`

**Doesn't scale**: padding, margin, gap, border-radius, border widths, container widths, the toolbar itself

---

## Print / PDF Stylesheet (Mandatory — All Themes)

Every HTML output MUST include `@media print` rules so it prints cleanly to PDF via Cmd+P.

```css
@media print {
  #ui-toolbar, #ui-editor-modal, #ui-edit-bar, .slide-dots { display: none !important; }
  body { max-width: 100% !important; margin: 0 !important; box-shadow: none !important; }
  * { -webkit-print-color-adjust: exact !important; print-color-adjust: exact !important; }

  /* Keynote: each slide is a page */
  .slide { page-break-after: always; height: auto; min-height: 100vh; overflow: visible; }

  /* Docs / Normal / Bubbly: natural page breaks */
  h2, h3 { page-break-after: avoid; }
  .card, .info-box, .comp-box, table { page-break-inside: avoid; }

  /* Force white background for all themes */
  body, .slide { background: #FFFFFF !important; }

  /* Force dark text */
  *, h1, h2, h3, p, li, td, th { color: #1A2B3D !important; }

  /* Hide interactive elements */
  button, .copy-btn { display: none !important; }
}
```

For **Keynote** slides: each slide becomes one printed page (landscape recommended).
For **Dashboard** dark mode: print forces white bg + dark text so it's readable on paper.

---

## Universal Code Block Copy Button (Mandatory — All Themes)

Every `<pre>` or code block element MUST have a copy-to-clipboard button. Not just Docs mode.

```html
<!-- Wrap every code block like this: -->
<div class="code-wrapper" style="position:relative;">
  <pre class="code-block">...</pre>
  <button class="copy-btn" onclick="copyCode(this)" style="position:absolute;top:8px;right:8px;
    padding:4px 10px;border-radius:6px;font-size:calc(11px * var(--font-scale));font-weight:500;
    background:rgba(0,0,0,0.05);border:1px solid rgba(0,0,0,0.1);color:inherit;
    cursor:pointer;opacity:0;transition:opacity 0.2s;">
    <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor"
      stroke-width="2" stroke-linecap="round" style="vertical-align:-2px;">
      <rect x="9" y="9" width="13" height="13" rx="2"/><path d="M5 15H4a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h9a2 2 0 0 1 2 2v1"/>
    </svg>
    Copy
  </button>
</div>
```

```css
.code-wrapper:hover .copy-btn { opacity: 1; }
```

```javascript
function copyCode(btn) {
  const code = btn.previousElementSibling.textContent;
  navigator.clipboard.writeText(code);
  const orig = btn.innerHTML;
  btn.innerHTML = '<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" style="vertical-align:-2px;"><polyline points="20 6 9 17 4 12"/></svg> Copied';
  setTimeout(() => btn.innerHTML = orig, 2000);
}
```

The copy button appears on hover, shows a checkmark + "Copied" for 2 seconds after click, then resets. Hidden in print.

---

## Browser API Notes

- **Fullscreen API**: always include vendor prefixes — `webkitRequestFullscreen`, `msRequestFullscreen`. Listen to `webkitfullscreenchange` alongside standard event.

---

## Presentation / Slide Deck Rules

- **Backgrounds**: always white/light. Dark themes hurt readability when projected.
- **Font size**: minimum body 32px, headings 58px+, slide titles 79px+.
- **Font weight**: bold and extra-bold for all visible text. Thin weights disappear on projectors.
- **Copy tone**: punchy 4-8 word taglines, not descriptive sentences. Corporate descriptions belong in body text, not hero headlines.

---

## Page & Section Transitions (All Themes Except Docs & Dashboard)

Transitions bring pages to life. Apply them to sections on scroll (Normal, Apple, Bubbly) or between slides (Keynote). **Skip transitions entirely for Docs and Dashboard** — those themes prioritize instant content access.

### Transition Effects Available

| Effect | CSS | Best For |
|--------|-----|----------|
| **fade-up** | `opacity:0; transform:translateY(20px)` → `opacity:1; transform:translateY(0)` | Section reveals on scroll (Normal, Apple) |
| **slide-in** | `transform:translateX(100%)` → `translateX(0)` | Keynote slides, card entrances |
| **zoom** | `transform:scale(0.9); opacity:0` → `scale(1); opacity:1` | Hero sections, feature highlights |
| **spring** | `transform:scale(0.95)` with `cubic-bezier(0.34,1.56,0.64,1)` | Apple theme (matches system springs) |
| **bounce** | `transform:translateY(30px)` with overshoot easing | Bubbly theme cards and badges |
| **blur-in** | `filter:blur(6px); opacity:0` → `blur(0); opacity:1` | Keynote slides, dramatic reveals |

### Per-Theme Defaults

| Theme | Section Reveal | Recommended Effects | Timing |
|-------|---------------|--------------------|---------| 
| **Normal** | Scroll-triggered | fade-up, zoom, slide-in | 0.5s, stagger 0.1s per element |
| **Apple** | Scroll-triggered | spring, fade-up | 0.4s with spring ease |
| **Bubbly** | Scroll-triggered | bounce, fade-up | 0.6s with overshoot |
| **Keynote** | Arrow key / click | slide-in, fade, zoom, flip, blur-in, none | 0.4s, user-selectable via T key |
| **Dashboard** | NONE | — | Instant render, no transitions |
| **Docs** | NONE | — | Instant render, no transitions |

### Scroll-Triggered Transitions (Normal, Apple, Bubbly)

Use `IntersectionObserver` to reveal sections as they enter the viewport:

```javascript
const observer = new IntersectionObserver(entries => {
  entries.forEach(e => {
    if (e.isIntersecting) { e.target.classList.add('visible'); observer.unobserve(e.target); }
  });
}, { threshold: 0.15 });
document.querySelectorAll('.animate-on-scroll').forEach(el => observer.observe(el));
```

```css
.animate-on-scroll { opacity: 0; transform: translateY(20px); transition: all 0.5s cubic-bezier(0.25,0.46,0.45,0.94); }
.animate-on-scroll.visible { opacity: 1; transform: translateY(0); }

/* Stagger children */
.animate-on-scroll.visible > *:nth-child(1) { transition-delay: 0s; }
.animate-on-scroll.visible > *:nth-child(2) { transition-delay: 0.1s; }
.animate-on-scroll.visible > *:nth-child(3) { transition-delay: 0.2s; }
.animate-on-scroll.visible > *:nth-child(4) { transition-delay: 0.3s; }
```

### Keynote Slide Transitions (Horizontal Navigation)

Keynote uses **left-to-right** navigation (like PowerPoint). See `themes/keynote.md` for the full 6-transition system with CSS, JS, and the T-key cycle picker.

### Transition Picker in Edit Mode

When the page is in WYSIWYG edit mode, add a transition dropdown to the edit bar for themes that support transitions:

```html
<select onchange="setPageTransition(this.value)" title="Page transition" style="height:28px;border:none;border-radius:6px;background:rgba(0,0,0,0.04);color:#374151;font-size:12px;padding:0 8px;cursor:pointer;outline:none;">
  <option value="fade-up" selected>Fade Up</option>
  <option value="slide-in">Slide In</option>
  <option value="zoom">Zoom</option>
  <option value="spring">Spring</option>
  <option value="bounce">Bounce</option>
  <option value="blur-in">Blur In</option>
  <option value="none">None</option>
</select>
```

```javascript
function setPageTransition(effect) {
  document.querySelectorAll('.animate-on-scroll').forEach(el => {
    el.setAttribute('data-transition', effect);
    el.style.transition = 'all 0.5s ease';
    if (effect === 'none') { el.classList.add('visible'); }
  });
  localStorage.setItem('page-transition', effect);
}
```

---

## Post-Generation Self-Check (Mandatory)

After generating any HTML output, verify these before presenting to the user. Fix any failures silently — don't ask, just fix.

| Check | What to Verify |
|-------|---------------|
| Toolbar present | `#ui-toolbar` exists before `</body>` with font scale + edit button + drag |
| Edit system present | `#ui-edit-bar` (WYSIWYG formatting bar) AND `#ui-editor-modal` (source editor) both exist. If either is missing, the output is BROKEN — fix before presenting |
| Font scaling | Every `font-size` uses `calc(Npx * var(--font-scale))` — grep for raw `font-size:` without `calc()` |
| Print stylesheet | `@media print` block exists hiding toolbar, forcing white bg |
| Code copy buttons | Every `<pre>` or `.code-block` has a `.copy-btn` sibling |
| SVG icons only | No emoji characters used as UI icons (search for common emoji Unicode ranges) |
| Color contrast | Primary text on bg passes 4.5:1 minimum (spot-check top 3 combinations) |
| No broken SVGs | Every `<svg>` has a `viewBox`, no `fill="var(--x)"` (CSS vars don't work in SVG attributes) |
| Self-contained | No external `<img src>`, no CDN links except Google Fonts |
| Dark mode CSS | If theme supports dark mode: `[data-theme="dark"]` rules exist |
| Valid HTML | No unclosed tags, no duplicate IDs |
| Editor present | `#ui-edit-bar` + `#ui-editor-modal` exist, `<main id="ui-content">` wraps body, both hidden in print |

---

## Incremental Edit Rules

When the user requests a change to existing output ("make the header bigger", "change blue to green", "add a section"):

1. **Read the existing file** — never regenerate from scratch
2. **Edit only the affected section** — use the Edit tool to patch specific lines
3. **Preserve everything else** — toolbar, scripts, other sections stay untouched
4. **If the change affects CSS variables** (like a color change), update the `:root` block and all hardcoded instances
5. **If adding a new section**, insert at the logical position — don't append to the bottom
6. **Never say "let me regenerate the whole file"** — always patch

---

## File Naming & Location

| Scenario | Default Path |
|----------|-------------|
| Single page | `./ui-{theme}-{context}.html` (e.g., `ui-keynote-architecture.html`) |
| Multi-page site | `./ui-{context}/index.html` + `./ui-{context}/page-name.html` |
| No context given | `./ui-{theme}-output.html` |

- Ask the user for path only if the default conflicts with existing files
- Always use lowercase, hyphens for spaces, no special characters
- Create in the current working directory unless user specifies otherwise

---

## Keyboard Shortcuts (All Themes)

Include these in every HTML output. Add a small `<script>` block:

```javascript
document.addEventListener('keydown', e => {
  // Ctrl+E or Cmd+E: toggle WYSIWYG edit mode
  if ((e.ctrlKey || e.metaKey) && e.key === 'e') {
    e.preventDefault();
    openEditor();
  }
  // Escape: cancel edits → close source editor → reset preview (priority order)
  if (e.key === 'Escape') {
    if (isEditing) { cancelEdits(); return; }
    const modal = document.getElementById('ui-editor-modal');
    if (modal && modal.style.display !== 'none') { closeSourceEditor(); return; }
    if (typeof setPreview === 'function') setPreview('desktop');
  }
  // Ctrl+0 or Cmd+0: reset font scale to 100%
  if ((e.ctrlKey || e.metaKey) && e.key === '0') { e.preventDefault(); fs = 1; adjSize(0); }
});
```

**Additional per-theme shortcuts:**

| Theme | Extra Shortcuts |
|-------|----------------|
| Keynote | Arrow keys (slide nav), F (fullscreen), Escape (overview grid) |
| Dashboard | R (refresh/re-render charts if applicable) |
| Docs | / (focus search bar), T (toggle sidebar) |

---

## Form Patterns (All Themes)

When the output includes forms, use these patterns styled to the active theme.

### Form Components

| Component | Structure |
|-----------|-----------|
| **Text input** | Label above, input with border, placeholder text, optional helper text below, error state with red border + message |
| **Password** | Same as text + eye toggle SVG icon for show/hide |
| **Select/Dropdown** | Custom styled `<select>` or div-based dropdown matching theme radius/colors |
| **Checkbox/Radio** | Custom SVG-based (hide native, overlay styled element), animated check |
| **Submit button** | Primary accent color, full-width on mobile, loading spinner state |
| **Form group** | Vertical stack with consistent gap (12-16px), label + input + error as a unit |

### Validation States

```css
.input-error { border-color: var(--red, #FF3B30); }
.input-error + .error-msg { color: var(--red, #FF3B30); font-size: calc(13px * var(--font-scale)); margin-top: 4px; }
.input-success { border-color: var(--green, #34C759); }
.input-loading { opacity: 0.6; pointer-events: none; }
```

### Common Form Layouts

- **Login**: email + password + submit + "forgot password" link
- **Signup**: name + email + password + confirm + terms checkbox + submit
- **Contact**: name + email + subject dropdown + message textarea + submit
- **Search with filters**: search input + filter chips/dropdowns + results area

---

## State Patterns (All Themes)

Every output should handle these states when applicable. Style them to match the active theme.

### Loading Skeleton

```css
.skeleton { background: linear-gradient(90deg, var(--skeleton-base, #E5E7EB) 25%, var(--skeleton-shine, #F3F4F6) 50%, var(--skeleton-base, #E5E7EB) 75%);
  background-size: 200% 100%; animation: shimmer 1.5s infinite; border-radius: 6px; }
@keyframes shimmer { 0% { background-position: 200% 0; } 100% { background-position: -200% 0; } }
```

Skeleton shapes: rectangle for text lines, circle for avatars, rounded rect for cards/images.

### Empty State

When there's no data to display:
- Centered container, max-width 400px
- Contextual SVG illustration (40-60% opacity, 120-160px)
- Heading: "No items yet" / "Nothing here" (16-18px, bold)
- Subtext: brief explanation (14px, secondary color)
- Optional CTA button below

### Error Pages

- **404**: large "404" number (bold, accent color at 15% opacity as bg), "Page not found" heading, "Go back" link
- **500**: similar layout, "Something went wrong" heading, "Try again" button
- **Offline**: cloud-with-X SVG illustration, "You're offline" heading

---

## Multi-Page Site Structure

When generating a site with multiple pages:

### Shared Elements

1. **Header/Nav bar**: consistent across all pages, includes site title + nav links + theme-appropriate styling
2. **Footer**: consistent, includes copyright/links
3. **Shared CSS**: extract into a `<style>` block at top of each page (or inline — must stay self-contained)

### Page Template

```html
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width,initial-scale=1">
  <title>{Page Title} — {Site Name}</title>
  <style>/* Shared styles + page-specific styles */</style>
</head>
<body>
  <main id="ui-content">
    <header><!-- Shared nav, active state on current page --></header>
    <main><!-- Page content --></main>
    <footer><!-- Shared footer --></footer>
  </main>
  <!-- Edit bar + Source editor + Floating toolbar + Scripts -->
  <!-- Shared scripts -->
</body>
</html>
```

### Navigation

- Active page highlighted in nav (bold + accent underline or bg)
- Breadcrumbs on nested pages
- Previous/Next links at bottom of content pages (like Docs theme)

### File Structure

```
ui-{context}/
  index.html          (home/landing)
  about.html           (or whatever pages are needed)
  contact.html
```

Each file is fully self-contained (inline styles + scripts). No shared external CSS/JS files — keeps the "open in browser" experience simple.

---

## Chart SVG Templates (Dashboard + Keynote)

Reusable inline SVG chart patterns. All use hardcoded hex colors (never CSS variables in SVG attributes).

### Bar Chart

```html
<svg viewBox="0 0 300 150" width="100%" style="max-height:200px;">
  <!-- Y-axis labels -->
  <text x="25" y="20" font-size="10" fill="#6B7B8D" text-anchor="end">100</text>
  <text x="25" y="75" font-size="10" fill="#6B7B8D" text-anchor="end">50</text>
  <text x="25" y="130" font-size="10" fill="#6B7B8D" text-anchor="end">0</text>
  <!-- Grid lines -->
  <line x1="30" y1="15" x2="290" y2="15" stroke="#E5E7EB" stroke-width="0.5"/>
  <line x1="30" y1="70" x2="290" y2="70" stroke="#E5E7EB" stroke-width="0.5"/>
  <line x1="30" y1="125" x2="290" y2="125" stroke="#E5E7EB" stroke-width="1"/>
  <!-- Bars -->
  <rect x="45" y="45" width="30" height="80" rx="3" fill="#3B82F6"/>
  <rect x="95" y="25" width="30" height="100" rx="3" fill="#3B82F6"/>
  <rect x="145" y="60" width="30" height="65" rx="3" fill="#3B82F6"/>
  <rect x="195" y="35" width="30" height="90" rx="3" fill="#3B82F6"/>
  <rect x="245" y="70" width="30" height="55" rx="3" fill="#3B82F6"/>
  <!-- X-axis labels -->
  <text x="60" y="142" font-size="10" fill="#6B7B8D" text-anchor="middle">Mon</text>
  <text x="110" y="142" font-size="10" fill="#6B7B8D" text-anchor="middle">Tue</text>
  <text x="160" y="142" font-size="10" fill="#6B7B8D" text-anchor="middle">Wed</text>
  <text x="210" y="142" font-size="10" fill="#6B7B8D" text-anchor="middle">Thu</text>
  <text x="260" y="142" font-size="10" fill="#6B7B8D" text-anchor="middle">Fri</text>
</svg>
```

### Line Chart

```html
<svg viewBox="0 0 300 150" width="100%" style="max-height:200px;">
  <defs>
    <linearGradient id="areaFill" x1="0" x2="0" y1="0" y2="1">
      <stop offset="0%" stop-color="#3B82F6" stop-opacity="0.15"/>
      <stop offset="100%" stop-color="#3B82F6" stop-opacity="0"/>
    </linearGradient>
  </defs>
  <line x1="30" y1="125" x2="290" y2="125" stroke="#E5E7EB" stroke-width="1"/>
  <!-- Area fill -->
  <polygon points="30,80 80,60 130,90 180,40 230,55 280,30 280,125 30,125" fill="url(#areaFill)"/>
  <!-- Line -->
  <polyline points="30,80 80,60 130,90 180,40 230,55 280,30" fill="none" stroke="#3B82F6" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"/>
  <!-- Data points -->
  <circle cx="30" cy="80" r="3.5" fill="#FFF" stroke="#3B82F6" stroke-width="2"/>
  <circle cx="80" cy="60" r="3.5" fill="#FFF" stroke="#3B82F6" stroke-width="2"/>
  <circle cx="130" cy="90" r="3.5" fill="#FFF" stroke="#3B82F6" stroke-width="2"/>
  <circle cx="180" cy="40" r="3.5" fill="#FFF" stroke="#3B82F6" stroke-width="2"/>
  <circle cx="230" cy="55" r="3.5" fill="#FFF" stroke="#3B82F6" stroke-width="2"/>
  <circle cx="280" cy="30" r="3.5" fill="#FFF" stroke="#3B82F6" stroke-width="2"/>
</svg>
```

### Pie / Donut Chart

```html
<svg viewBox="0 0 120 120" width="120" height="120">
  <!-- Background ring -->
  <circle cx="60" cy="60" r="50" fill="none" stroke="#E5E7EB" stroke-width="14"/>
  <!-- Segments (use stroke-dasharray = segment_length total_circumference) -->
  <circle cx="60" cy="60" r="50" fill="none" stroke="#3B82F6" stroke-width="14"
    stroke-dasharray="157 314" stroke-dashoffset="0" transform="rotate(-90 60 60)"/>
  <circle cx="60" cy="60" r="50" fill="none" stroke="#10B981" stroke-width="14"
    stroke-dasharray="94 314" stroke-dashoffset="-157" transform="rotate(-90 60 60)"/>
  <circle cx="60" cy="60" r="50" fill="none" stroke="#F59E0B" stroke-width="14"
    stroke-dasharray="63 314" stroke-dashoffset="-251" transform="rotate(-90 60 60)"/>
  <!-- Center label -->
  <text x="60" y="56" text-anchor="middle" font-size="20" font-weight="700" fill="#1A2B3D">3</text>
  <text x="60" y="72" text-anchor="middle" font-size="10" fill="#6B7B8D">items</text>
</svg>
```

Adapt colors per theme. For Dashboard dark mode, swap grid/label colors to dark palette equivalents.
