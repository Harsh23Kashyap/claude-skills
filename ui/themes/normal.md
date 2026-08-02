# Normal Mode — Creative Design System

The default mode. Every design is bold, distinctive, and unrepeatable. No two outputs should look alike. You are not building templates — you are designing one-of-a-kind interfaces.

---

## Design Philosophy

- **Intentionality over intensity.** Refined minimalism and bold maximalism both work. The key is committing fully to a direction and executing it with precision.
- **Context-driven.** The aesthetic must grow from the project's purpose, audience, and tone — never from a default palette or template.
- **Unrepeatable.** Vary between light/dark, serif/sans, dense/sparse, warm/cool, geometric/organic across generations. If you catch yourself reaching for the same font or color twice, stop and pick something new.

---

## Typography

Choose fonts that have character. Pair a distinctive display font with a refined body font.

### Font Pairing Strategy

| Display (Headings) | Body (Text) | Mood |
|---------------------|-------------|------|
| Playfair Display | Source Sans 3 | Editorial, literary |
| Archivo Black | DM Sans | Industrial, confident |
| Syne | Outfit | Futuristic, geometric |
| Fraunces | Libre Franklin | Organic, humanist |
| Instrument Serif | Instrument Sans | Modern editorial |
| Climate Crisis | Work Sans | Activist, urgent |
| Bricolage Grotesque | Noto Sans | Quirky, approachable |
| Cormorant Garamond | Fira Sans | Luxury, refined |
| Unbounded | Lexend | Playful, tech |
| Space Mono | Manrope | Monospaced brutalist |

**Rules:**
- Contrast display and body fonts (serif + sans, geometric + humanist, heavy + light)
- Never pair two fonts from the same family unless intentionally monolithic
- Load from Google Fonts with `display=swap` for performance
- Set `letter-spacing: -0.02em` to `-0.04em` on large headings (58px+)
- Set `line-height: 1.2` for headings, `1.6-1.7` for body text
- Use `font-feature-settings` to enable stylistic alternates when available

### Banned Fonts

Never use: Inter, Roboto, Arial, Helvetica, system-ui (as visible font), Open Sans, Lato, Montserrat, Poppins, Raleway, Nunito Sans. These are over-saturated and signal zero design thought.

---

## Color & Theme

### Palette Construction

1. **Pick a dominant hue.** This is 60-70% of the visual weight.
2. **Pick a sharp accent.** Complementary or split-complementary to the dominant. This is 10-15% — buttons, links, highlights.
3. **Fill neutrals.** Warm grays if the palette is warm, cool grays if cool. Never pure `#000` or `#FFF` — tint your blacks and whites toward the dominant hue.
4. **Add one surprise color.** A single unexpected hue used sparingly (badges, hover states, decorative elements). This is what makes the palette memorable.

### Temperature Rules

| Project Tone | Temperature | Example Palette |
|-------------|-------------|-----------------|
| Corporate, trust | Cool | Slate blue, steel, ice white |
| Creative, warm | Warm | Terracotta, amber, cream |
| Tech, futuristic | Neutral-cool | Charcoal, electric cyan, silver |
| Organic, natural | Warm-neutral | Sage, sandstone, forest |
| Luxury, premium | Warm-dark | Burgundy, gold, off-black |
| Playful, youth | Mixed | Coral, lavender, mint, butter |

### Contrast Requirements

- Body text on background: minimum 4.5:1 (WCAG AA)
- Large text (32px+) on background: minimum 3:1
- Interactive elements: minimum 3:1 against adjacent colors
- Use CSS variables for all colors — enable theme switching

### Banned Palettes

- Purple-to-blue gradient on white (the #1 AI tell)
- Startup teal + coral
- Any gradient that uses more than 3 stops decoratively
- Monochrome gray with a single blue accent (default Bootstrap energy)

---

## Motion & Animation

### Decision Tree

| Context | Approach |
|---------|----------|
| Static HTML, no framework | CSS `@keyframes` + `animation-delay` for stagger |
| React with Motion installed | `motion.div` with `variants` for orchestrated reveals |
| Scroll-triggered content | `IntersectionObserver` + CSS class toggle |
| Micro-interactions (hover, click) | CSS `transition` on `:hover`/`:active` — no JS |
| Complex sequence (page load) | CSS `animation` with staggered `animation-delay` per child |

### Stagger Timing Table

| Elements | Delay between each | Total duration |
|----------|-------------------|----------------|
| 3-5 items | 80-100ms | ~0.5s |
| 6-10 items | 50-70ms | ~0.6s |
| 10-20 items | 30-50ms | ~0.8s |
| 20+ items | 20-30ms | Cap at 1s total |

### Scroll Reveal Pattern (CSS + JS)

```css
.reveal {
  opacity: 0;
  transform: translateY(24px);
  transition: opacity 0.6s cubic-bezier(0.16, 1, 0.3, 1),
              transform 0.6s cubic-bezier(0.16, 1, 0.3, 1);
}
.reveal.visible {
  opacity: 1;
  transform: translateY(0);
}
```

```javascript
const observer = new IntersectionObserver((entries) => {
  entries.forEach(e => { if (e.isIntersecting) e.target.classList.add('visible'); });
}, { threshold: 0.15 });
document.querySelectorAll('.reveal').forEach(el => observer.observe(el));
```

### High-Impact Moments

Focus animation budget on these (one well-orchestrated moment > many scattered ones):
1. **Page load** — staggered hero elements (title, subtitle, CTA, illustration)
2. **Scroll into view** — sections that materialize as you reach them
3. **Hover states** — color shifts, scale bumps, shadow lifts that surprise
4. **State transitions** — content appearing/disappearing with physics-based easing

### Reduced Motion

Always provide `prefers-reduced-motion` fallback:
```css
@media (prefers-reduced-motion: reduce) {
  *, *::before, *::after {
    animation-duration: 0.01ms !important;
    transition-duration: 0.01ms !important;
    scroll-behavior: auto !important;
  }
}
```

---

## Spatial Composition

Reject the default centered-column-with-cards layout. Use at least one of these techniques per design:

| Technique | How | When |
|-----------|-----|------|
| **Asymmetric split** | 60/40 or 70/30 column ratio instead of 50/50 | Hero sections, feature highlights |
| **Overlap** | Negative margins or absolute positioning to overlap elements | Image + text combos, layered cards |
| **Diagonal flow** | `clip-path: polygon()` or rotated containers | Section transitions, dynamic energy |
| **Grid-breaking** | One element that spans or escapes the grid | Call-to-action, featured item, pull quotes |
| **Generous negative space** | 80px+ padding, sparse layouts | Luxury, editorial, minimal designs |
| **Controlled density** | Tight spacing, small text, many elements | Dashboards, data-heavy, brutalist |
| **Z-layering** | Stacked elements with different z-index + subtle parallax | Depth, atmosphere, immersion |

---

## Backgrounds & Texture

Don't default to solid colors. Build atmosphere:

### Noise/Grain Overlay

```css
.grain::after {
  content: '';
  position: fixed;
  inset: 0;
  opacity: 0.03;
  background-image: url("data:image/svg+xml,%3Csvg viewBox='0 0 256 256' xmlns='http://www.w3.org/2000/svg'%3E%3Cfilter id='n'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='0.9' numOctaves='4' stitchTiles='stitch'/%3E%3C/filter%3E%3Crect width='100%25' height='100%25' filter='url(%23n)'/%3E%3C/svg%3E");
  pointer-events: none;
  z-index: 9999;
}
```

### Gradient Mesh (Multi-Point)

```css
background:
  radial-gradient(ellipse at 20% 50%, rgba(120, 80, 200, 0.15) 0%, transparent 50%),
  radial-gradient(ellipse at 80% 20%, rgba(255, 100, 50, 0.12) 0%, transparent 50%),
  radial-gradient(ellipse at 50% 80%, rgba(0, 180, 180, 0.10) 0%, transparent 50%),
  #0a0a0a;
```

### Other Techniques

- **Subtle repeating pattern**: CSS `background-image` with tiny SVG (`background-size: 20px 20px`)
- **Radial spotlight**: `radial-gradient(circle at 50% 0%, rgba(accent, 0.08), transparent 60%)`
- **Border glow**: `box-shadow: 0 0 80px rgba(accent, 0.15)` on key containers
- **Frosted panels**: `backdrop-filter: blur(12px)` on elevated surfaces (with solid fallback)

---

## AI Slop Checklist

### Visual Patterns to Avoid

- Purple-to-blue gradients (the single most cited AI tell)
- Bento grid layouts with rounded corners on everything
- Hero sections with gradient text saying "Transform your X" or "Simple, transparent pricing"
- Cards with a thick colored border on just one side
- Excessive whitespace paired with emojis used as icons
- Generic glassmorphism / frosted-glass cards with no design rationale
- Identical card components repeated with only text changes
- Stock-illustration style SVGs with the same bland aesthetic

### Copy Patterns to Avoid

- Overuse of em dashes
- Phrases: "delve into", "it's worth noting", "seamlessly", "robust", "cutting-edge", "leveraging"
- Hyperbolic hero headlines ("Revolutionize", "Supercharge", "Unlock the power of")
- Perfectly polished marketing copy with zero personality or specificity

### Code Patterns to Avoid

- Every section wrapped in identical card components
- Cookie-cutter responsive breakpoints with no layout variation
- `display: flex; justify-content: center; align-items: center` on everything
- Using the same border-radius value site-wide with no hierarchy

---

## Implementation Complexity

Match code complexity to aesthetic ambition:

| Vision | Code Style |
|--------|-----------|
| Maximalist, dense, animated | Elaborate: many keyframes, layered pseudo-elements, complex grid, JS interactions |
| Minimalist, refined, editorial | Restrained: precise spacing, subtle transitions, careful typography, few but perfect animations |
| Brutalist, raw, punk | Intentionally rough: system fonts at extreme sizes, harsh colors, broken grids, no smoothing |
| Retro, vintage | Period-accurate: specific era palettes, textures, nostalgic UI patterns |

Elegance = executing the vision well, regardless of complexity level.

---

## Component Patterns

Use these as building blocks. Style each to match the aesthetic direction — none should look the same across projects.

### Layout Patterns

| Pattern | Structure | Usage |
|---------|-----------|-------|
| **Hero Section** | Full-width, big heading (2-4 words), subtitle at lower opacity, optional bg gradient/image | Landing pages, section openers |
| **Split Layout** | `grid: 1fr 1fr` — text one side, visual the other | Feature highlights, about sections |
| **Zig-Zag** | Alternating left-right rows down the page | Multi-feature explanations |
| **Three-Column Grid** | `grid: repeat(3, 1fr)` equal columns | Feature sets, comparisons |
| **Full-Bleed + Overlay** | Background image spanning full width, text on gradient overlay | Impact statements, case studies |
| **Section Divider** | Single bold word/phrase, generous whitespace | Breaking content into chapters |

### Content Components

| Pattern | Structure | Usage |
|---------|-----------|-------|
| **Feature Card** | Icon + title + short description, with shadow and padding | Replacing bullet points |
| **Pricing Card** | 2-3 cards side by side, one highlighted with accent border | Tier comparisons |
| **Profile Card** | Avatar + name + role + optional social links | Team pages |
| **Quote Block** | Large italic text, 4px left-border accent, attribution below | Testimonials, key insights |
| **Callout Box** | Colored background + icon + text (info/warning/success/error) | Drawing attention to key info |
| **Big Number** | Huge monospace number (48-64px) + context label below | Metric highlights, stats |

### Flow & Process

| Pattern | Structure | Usage |
|---------|-----------|-------|
| **Timeline** | Vertical line with markers + content cards at each point | Roadmaps, history |
| **Step-by-Step** | Numbered circles connected by lines, cards below | Processes, how-it-works |
| **Funnel** | Progressively narrower blocks stacked vertically | Conversion flows |
| **Layered Stack** | Horizontal bars stacked (like tech layers) | Architecture overview |
| **Before/After** | Side-by-side contrasting boxes (red vs green tint) | Demonstrating improvement |

### Narrative

| Pattern | Structure | Usage |
|---------|-----------|-------|
| **Problem Statement** | Large text on warm/red tint background | Setting up the challenge |
| **Solution** | Mirrors problem slide with cool/green tint | Answering the challenge |
| **Icon + Label Grid** | 4-8 icons in grid with short captions | Capability or feature overviews |

**Rule:** Every component above should be styled uniquely per project. The layout is reusable — the visual treatment is not.

---

## Icon Style

All icons are custom inline SVGs — never emoji. Match the project's aesthetic:

| Aesthetic | Icon Style |
|-----------|-----------|
| Editorial / serif | Thin strokes (1.5px), elegant curves, minimal detail |
| Industrial / geometric | Bold strokes (2.5px), sharp corners, angular shapes |
| Organic / humanist | Rounded caps, flowing paths, irregular forms |
| Brutalist / raw | Extra-heavy strokes (3px+), stark geometry, no curves |
| Luxury / refined | Hairline strokes (1px), clean geometry, generous negative space |

**Card header icons**: 44px container with rounded corners matching the card radius. Background color from the project palette. White SVG icon inside (2-3 paths max).

**Feature list bullets**: Replace default `<li>` markers with 22px SVG icons (checkmarks, arrows, or contextual symbols). Align with `display: flex; align-items: baseline; gap: 12px`.
