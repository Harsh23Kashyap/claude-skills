# Documentation Mode — Technical Docs Design System

This theme produces clean, structured technical documentation. API references, guides, tutorials, wikis. Optimized for reading comprehension, code scanning, and deep navigation. Inspired by Stripe and MDN docs.

---

## Core Principles

- **Readability above all.** Long-form text must be comfortable to read for 30+ minutes. Line length, spacing, and font size are non-negotiable.
- **Navigation is architecture.** The sidebar TOC IS the documentation. It must be visible, scannable, and show the reader where they are at all times.
- **Code is a first-class citizen.** Code blocks get more visual weight than body text. They're the reason the reader is here.
- **Progressive disclosure.** Show the essential path first. Details, edge cases, and advanced usage live in expandable sections or separate pages.

---

## Typography

**Body text:**
```css
font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, sans-serif;
```

**Code:**
```css
font-family: 'JetBrains Mono', 'Fira Code', 'SF Mono', SFMono-Regular, monospace;
```

Import JetBrains Mono (400, 500, 700) from Google Fonts.

### Type Scale

| Element | Size | Weight | Line Height | Max Width |
|---------|------|--------|-------------|-----------|
| Page title (h1) | 58px | 700 | 1.25 | — |
| Section header (h2) | 43px | 700 | 1.3 | — |
| Subsection (h3) | 36px | 600 | 1.35 | — |
| Sub-subsection (h4) | 29px | 600 | 1.4 | — |
| Body text | 29px | 400 | 1.7 | 720px |
| Inline code | 25px | 500 | inherit | — |
| Code block | 25px | 400 | 1.6 | — |
| Table text | 25px | 400 | 1.5 | — |
| Sidebar link | 25px | 400 | 1.4 | — |
| Breadcrumb | 23px | 400 | 1.4 | — |
| Caption/footnote | 23px | 400 | 1.5 | — |

**Line length:** Body text MUST NOT exceed `720px` (approximately 80 characters). This is the single most important readability rule.

**Heading anchors:** Every h2 and h3 gets a `#` anchor link on hover (positioned left of the heading, secondary text color).

---

## Color System

### Light Mode (Default)

| Role | Hex |
|------|-----|
| Background (page) | `#FFFFFF` |
| Background (sidebar) | `#F9FAFB` |
| Background (code block) | `#F6F8FA` |
| Background (inline code) | `#F0F2F5` |
| Background (callout) | varies by type |
| Border | `#E5E7EB` |
| Border (code block) | `#E2E5EB` |
| Text (primary) | `#1F2937` |
| Text (secondary) | `#6B7280` |
| Text (tertiary) | `#9CA3AF` |
| Link | `#2563EB` |
| Link (hover) | `#1D4ED8` |
| Link (visited) | `#7C3AED` |

### Accent Colors

| Type | Background | Border | Icon/Text |
|------|-----------|--------|-----------|
| Info | `#EFF6FF` | `#BFDBFE` | `#2563EB` |
| Success | `#F0FDF4` | `#BBF7D0` | `#16A34A` |
| Warning | `#FFFBEB` | `#FDE68A` | `#D97706` |
| Danger | `#FEF2F2` | `#FECACA` | `#DC2626` |
| Tip | `#F5F3FF` | `#DDD6FE` | `#7C3AED` |

### Syntax Highlighting

```css
.token-keyword { color: #D73A49; }    /* red — if, else, return, import */
.token-string { color: #032F62; }     /* deep blue — "strings" */
.token-function { color: #6F42C1; }   /* purple — functionName() */
.token-comment { color: #6A737D; }    /* gray — // comments */
.token-number { color: #005CC5; }     /* blue — 42, 3.14 */
.token-operator { color: #D73A49; }   /* red — =, +, => */
.token-class { color: #22863A; }      /* green — ClassName */
.token-property { color: #005CC5; }   /* blue — .property */
```

---

## Layout

### Three-Column Structure

```
┌──────────────────────────────────────────────────────┐
│  Header (breadcrumb + search + nav)                   │
├──────────┬────────────────────────┬──────────────────┤
│ Sidebar  │   Content              │ On-this-page     │
│ TOC      │   (720px max)          │ (right rail)     │
│ 260px    │                        │ 200px            │
│          │                        │                  │
└──────────┴────────────────────────┴──────────────────┘
```

```css
.docs-layout {
  display: grid;
  grid-template-columns: 260px minmax(0, 1fr) 200px;
  max-width: 1400px;
  margin: 0 auto;
}
.docs-content {
  max-width: 720px;
  padding: 40px;
}
```

### Sidebar TOC (Left)

```css
.sidebar {
  position: sticky;
  top: 64px;
  height: calc(100vh - 64px);
  overflow-y: auto;
  padding: 24px 0;
  border-right: 1px solid #E5E7EB;
}
.sidebar-section-title {
  font-size: 22px;
  font-weight: 700;
  text-transform: uppercase;
  letter-spacing: 0.06em;
  color: #6B7280;
  padding: 8px 24px;
  margin-top: 16px;
}
.sidebar-link {
  display: block;
  padding: 6px 24px;
  font-size: 25px;
  color: #6B7280;
  text-decoration: none;
  border-left: 2px solid transparent;
}
.sidebar-link:hover { color: #1F2937; }
.sidebar-link.active {
  color: #2563EB;
  border-left-color: #2563EB;
  font-weight: 500;
  background: rgba(37,99,235,0.04);
}
.sidebar-link.nested { padding-left: 40px; font-size: 23px; }
```

### On-This-Page (Right Rail)

Sticky mini-TOC showing h2/h3 headers of the current page:
```css
.right-rail {
  position: sticky;
  top: 80px;
  padding: 0 20px;
  font-size: 23px;
}
.right-rail-title {
  font-size: 20px;
  font-weight: 700;
  text-transform: uppercase;
  letter-spacing: 0.08em;
  color: #9CA3AF;
  margin-bottom: 12px;
}
.right-rail-link {
  display: block;
  padding: 4px 0;
  color: #6B7280;
  text-decoration: none;
  border-left: 2px solid #E5E7EB;
  padding-left: 12px;
}
.right-rail-link.active {
  color: #2563EB;
  border-left-color: #2563EB;
}
```

Highlight the current section based on scroll position (IntersectionObserver).

---

## Components

### Code Block

```css
.code-block {
  background: #F6F8FA;
  border: 1px solid #E2E5EB;
  border-radius: 8px;
  padding: 16px 20px;
  overflow-x: auto;
  font-family: 'JetBrains Mono', monospace;
  font-size: 25px;
  line-height: 1.6;
  color: #1F2937;
  position: relative;
}
```

**Language label**: top-left inside block, 20px, secondary color, uppercase.
**Copy button**: top-right, pill shape, appears on hover:
```css
.copy-btn {
  position: absolute;
  top: 8px;
  right: 8px;
  padding: 4px 10px;
  border-radius: 6px;
  font-size: 20px;
  font-weight: 500;
  background: #FFFFFF;
  border: 1px solid #E5E7EB;
  color: #6B7280;
  cursor: pointer;
  opacity: 0;
  transition: opacity 0.2s;
}
.code-block:hover .copy-btn { opacity: 1; }
```

**Line numbers** (optional): left gutter, 22px, tertiary color, right-aligned in a 40px column.

### Inline Code

```css
code {
  font-family: 'JetBrains Mono', monospace;
  font-size: 25px;
  font-weight: 500;
  background: #F0F2F5;
  padding: 2px 6px;
  border-radius: 4px;
  color: #1F2937;
}
```

### Callout / Admonition

```css
.callout {
  border-radius: 8px;
  padding: 16px 20px;
  margin: 24px 0;
  display: flex;
  gap: 12px;
  font-size: 25px;
  line-height: 1.6;
}
.callout-icon {
  width: 20px;
  height: 20px;
  flex-shrink: 0;
  margin-top: 2px;
}
```

Types: info (blue), success (green), warning (amber), danger (red), tip (purple). Background and border colors from the accent table above.

### Tabbed Content

```css
.tabs {
  border-bottom: 1px solid #E5E7EB;
  display: flex;
  gap: 0;
  margin-bottom: 24px;
}
.tab {
  padding: 10px 16px;
  font-size: 25px;
  font-weight: 500;
  color: #6B7280;
  border-bottom: 2px solid transparent;
  cursor: pointer;
}
.tab.active {
  color: #2563EB;
  border-bottom-color: #2563EB;
}
```

Use for: language toggles (Python / JavaScript / Go), platform toggles (macOS / Linux / Windows), version toggles.

### Search Bar

```css
.search {
  width: 100%;
  max-width: 400px;
  padding: 8px 16px 8px 36px;
  font-size: 25px;
  border: 1px solid #E5E7EB;
  border-radius: 8px;
  background: #FFFFFF;
  color: #1F2937;
}
```

Magnifying glass icon (16px SVG) positioned absolute-left inside the input. Keyboard shortcut hint (`/` or `Cmd+K`) positioned absolute-right, 12px, tertiary color, badge style.

### Breadcrumb

```css
.breadcrumb {
  font-size: 23px;
  color: #6B7280;
  margin-bottom: 16px;
}
.breadcrumb a { color: #6B7280; text-decoration: none; }
.breadcrumb a:hover { color: #2563EB; }
.breadcrumb .separator { margin: 0 8px; color: #D1D5DB; }
```

### Tables

```css
.docs-table {
  width: 100%;
  border-collapse: collapse;
  font-size: 25px;
  margin: 24px 0;
}
.docs-table th {
  text-align: left;
  padding: 10px 16px;
  font-weight: 600;
  color: #1F2937;
  border-bottom: 2px solid #E5E7EB;
  background: #F9FAFB;
}
.docs-table td {
  padding: 10px 16px;
  border-bottom: 1px solid #F3F4F6;
  color: #374151;
  vertical-align: top;
}
.docs-table code {
  font-size: 23px;
}
```

### Header Bar

```css
.docs-header {
  height: 64px;
  background: #FFFFFF;
  border-bottom: 1px solid #E5E7EB;
  display: flex;
  align-items: center;
  padding: 0 24px;
  position: sticky;
  top: 0;
  z-index: 100;
}
```

Contains: logo (left), navigation links (center), search bar (right), GitHub link / version selector (far right).

### Version Selector

Dropdown in the header:
```css
.version-select {
  font-size: 23px;
  font-weight: 500;
  padding: 4px 10px;
  border: 1px solid #E5E7EB;
  border-radius: 6px;
  background: #F9FAFB;
  color: #374151;
}
```

### Previous / Next Navigation

Bottom of each page:
```css
.page-nav {
  display: flex;
  justify-content: space-between;
  margin-top: 64px;
  padding-top: 24px;
  border-top: 1px solid #E5E7EB;
}
.page-nav-link {
  padding: 16px 20px;
  border: 1px solid #E5E7EB;
  border-radius: 8px;
  text-decoration: none;
  max-width: 45%;
}
.page-nav-link:hover { border-color: #2563EB; }
.page-nav-label { font-size: 22px; color: #6B7280; }
.page-nav-title { font-size: 29px; font-weight: 600; color: #1F2937; }
```

---

## Additional Documentation Patterns

### Step-by-Step Guide

Numbered steps for tutorials and how-to pages:
```css
.step { display: flex; gap: 16px; margin: 24px 0; }
.step-number { width: 28px; height: 28px; border-radius: 50%; background: #2563EB; color: #FFF;
  font-size: 25px; font-weight: 700; display: flex; align-items: center; justify-content: center; flex-shrink: 0; }
.step-content { flex: 1; }
.step-title { font-size: 29px; font-weight: 600; margin-bottom: 8px; }
```

### API Request/Response Block

Side-by-side or stacked request + response with method badge:
```css
.api-method { display: inline-block; font-size: 22px; font-weight: 700; padding: 2px 8px;
  border-radius: 4px; text-transform: uppercase; margin-right: 8px; }
.api-method.get { background: #DBEAFE; color: #2563EB; }
.api-method.post { background: #D1FAE5; color: #16A34A; }
.api-method.put { background: #FEF3C7; color: #D97706; }
.api-method.delete { background: #FEE2E2; color: #DC2626; }
.api-endpoint { font-family: 'JetBrains Mono', monospace; font-size: 25px; }
```

### Before / After Comparison

For migration guides, version changes, or API evolution:
```css
.diff-pair { display: grid; grid-template-columns: 1fr 1fr; gap: 16px; margin: 24px 0; }
.diff-before { border-left: 3px solid #DC2626; padding-left: 16px; }
.diff-after { border-left: 3px solid #16A34A; padding-left: 16px; }
.diff-label { font-size: 22px; font-weight: 700; text-transform: uppercase; margin-bottom: 8px; }
.diff-label.before { color: #DC2626; }
.diff-label.after { color: #16A34A; }
```

### Parameter Table

For API reference pages — structured parameter docs:
```css
.param-table td:first-child { font-family: 'JetBrains Mono', monospace; font-weight: 500; font-size: 24px; }
.param-required { font-size: 18px; font-weight: 700; text-transform: uppercase; color: #DC2626;
  background: #FEE2E2; padding: 1px 6px; border-radius: 3px; margin-left: 6px; }
.param-optional { font-size: 18px; font-weight: 700; text-transform: uppercase; color: #6B7280;
  background: #F3F4F6; padding: 1px 6px; border-radius: 3px; margin-left: 6px; }
.param-type { font-size: 22px; color: #7C3AED; font-family: 'JetBrains Mono', monospace; }
```

---

## Spacing Rules

| Between | Gap |
|---------|-----|
| h2 and previous content | `48px` |
| h3 and previous content | `32px` |
| Paragraphs | `16px` |
| Code block and text | `24px` |
| List items | `8px` |
| Callout and text | `24px` |
| Table and text | `24px` |

---

## Animation

Nearly none — docs should feel instant and stable:

- **Smooth scroll** to anchor links (`scroll-behavior: smooth`)
- **Sidebar active state** transitions (0.15s color change)
- **Copy button** confirmation: text changes to "Copied!" for 2 seconds, then resets
- **Search modal**: fade in (0.15s) if using a modal search (Cmd+K style)
- **No page transitions, no scroll reveal, no hover animations on content**

---

## Responsive

| Breakpoint | Layout |
|-----------|--------|
| > 1280px | Full 3-column (sidebar + content + right rail) |
| 1024-1280px | 2-column (sidebar + content, no right rail) |
| 768-1024px | Sidebar becomes hamburger drawer, content full-width |
| < 768px | Single column, hamburger sidebar, code blocks scroll horizontally |

On mobile, the search bar moves into the hamburger menu or becomes a floating button.

---

---

## Icon Style

All icons are custom inline SVGs — never emoji. Documentation icons are minimal and functional.

- **Stroke weight**: 1.5-2px (light, readable, doesn't compete with text)
- **Line caps**: `round`
- **Color**: `currentColor` inheriting from text color (works across light/dark)
- **Fill**: outlined style only — consistent with the clean, text-first aesthetic

**Sidebar nav icons**: none by default. Section labels use text hierarchy, not icons.

**Callout/admonition icons**: 22px, match the callout type. Generate contextual SVGs:
- Info: circle with lowercase `i` inside
- Success: circle with checkmark
- Warning: triangle with `!`
- Danger: circle with X
- Tip: lightbulb outline

```css
.callout-icon { width: 22px; height: 22px; flex-shrink: 0; margin-top: 2px; }
.callout.info .callout-icon svg { stroke: #2563EB; }
.callout.warning .callout-icon svg { stroke: #D97706; }
.callout.danger .callout-icon svg { stroke: #DC2626; }
.callout.tip .callout-icon svg { stroke: #7C3AED; }
```

**API method badges**: no icons — the colored text badge (GET/POST/PUT/DELETE) is sufficient.

**Code block copy button**: 16px clipboard SVG icon, changes to checkmark SVG on click for 2s.

**Breadcrumb separator**: 12px chevron-right SVG (not `/` or `>` text characters).

**Search bar icon**: 18px magnifying glass SVG, `#9CA3AF`, positioned absolute-left inside the input.

**Prev/Next navigation arrows**: 18px chevron-left / chevron-right SVGs beside the link labels.

---


## Anti-Patterns

- Body text wider than 2333px (unreadable)
- Code blocks without syntax highlighting (useless)
- Missing copy button on code blocks (frustrating)
- Sidebar without active state highlighting (reader gets lost)
- Decorative illustrations, hero sections, or marketing copy
- Custom fonts for body text (system fonts are fastest and most readable for longform)
- Dark mode as default for docs (light mode is standard; add dark as option only)
- Tabs used for unrelated content (tabs = same content, different format/language)
- Centered body text (always left-align)
- Missing breadcrumbs (reader needs to know where they are)
- Code blocks with non-monospace fonts
- Headings without anchor links (can't share deep links)
