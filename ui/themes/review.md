# Review Mode — Professional Work Review / Performance Review

This theme produces a clean, table-based HTML document for performance reviews, work summaries, and any professional document with structured tabular data going to a manager or team.

---

## Core Principles

- **Professional, not corporate** — white background, clean SF Pro typography, no gimmicks
- **Print-first** — every design decision must work in PDF export (A4 Landscape, 10mm margins)
- **Table-dominant** — content lives in resizable tables, not cards or grids
- **Manager-readable** — dense but scannable; bold key numbers, underline key outcomes

---

## Fixed Output Structure

Every `/ui --review` output has exactly **three sections** separated by `<hr>` dividers:

1. **Header** — name, eyebrow label, gradient accent bar (blue→green→purple)
2. **Section 1: Accomplishments** — main project/work table
3. **Section 2: Operational Excellence** *(optional — include if user has AI tools / skills to show)*
4. **Section 3: Skills Learned** — skills table

If the user only asks for one table (e.g., just accomplishments), generate only that section.

---

## Header

```html
<div class="rpt-header">
  <div class="eyebrow">Self Performance Review · Annual</div>
  <h1>{{ Name }}</h1>
</div>
```

**CSS:**
```css
.rpt-header {
  background:#FFFFFF; border:1px solid #E5E7EB; border-radius:16px;
  padding:24px 32px 22px; margin-bottom:18px;
  position:relative; overflow:hidden;
  box-shadow:0 1px 1px rgba(16,24,40,.03),0 10px 28px -12px rgba(16,24,40,.10);
}
.rpt-header::after {
  content:""; position:absolute; bottom:0; left:0; right:0; height:3px;
  background:linear-gradient(90deg,#007AFF,#34C759 50%,#AF52DE);
}
.eyebrow { font-size:calc(10px * var(--font-scale)); font-weight:700; letter-spacing:.16em; text-transform:uppercase; color:#007AFF; margin-bottom:6px; }
h1 { font-size:calc(26px * var(--font-scale)); font-weight:800; letter-spacing:-.02em; color:#1A2B3D; }
```

No stat bar. No KPI cards. The header is minimal — name + eyebrow only.

---

## Section Titles

```css
.section-title {
  font-size:calc(18px * var(--font-scale));
  font-weight:900;
  letter-spacing:.04em;
  text-transform:uppercase;
  color:#1A2B3D;
  margin-bottom:14px;
  padding-bottom:10px;
  border-bottom:3px solid #007AFF;
}
```

Big, bold, dark. Not small uppercase labels.

---

## Table System

### Base Table CSS

```css
.tbl {
  width:100%; border-collapse:collapse; background:#FFFFFF;
  border:1px solid #E5E7EB; border-radius:14px; overflow:hidden;
  box-shadow:0 1px 1px rgba(16,24,40,.03),0 8px 22px -10px rgba(16,24,40,.10);
}
.tbl th {
  font-size:calc(9px * var(--font-scale)); font-weight:800; text-transform:uppercase;
  letter-spacing:.08em; color:#5B6878; padding:10px 12px; background:#F6F8FB;
  border-bottom:2px solid #E5E7EB; text-align:left; white-space:nowrap;
  position:relative; user-select:none;
}
.tbl td {
  padding:11px 12px; vertical-align:top;
  font-size:calc(12px * var(--font-scale)); color:#374151;
  border-bottom:1px solid #F0F2F5; line-height:1.5;
}
.tbl tr:last-child td { border-bottom:none; }
.tbl tbody tr { transition:background .12s ease; }
.tbl tbody tr:hover td { background:#EFF6FF !important; }
.tbl tbody tr:nth-child(even) td { background:#F3F6FA; }
```

### Resizable Column Handles

Every `<th>` must have a resize handle:
```html
<th style="width:45px;">Deliverable<span class="rh" data-col="0"></span></th>
```

```css
.tbl th .rh {
  position:absolute; right:0; top:0; bottom:0; width:5px;
  cursor:col-resize; background:transparent;
}
.tbl th .rh:hover { background:rgba(0,122,255,.25); border-radius:2px; }
```

Include this JS (in addition to standard toolbar script):
```javascript
document.querySelectorAll('.tbl').forEach(function(tbl) {
  tbl.querySelectorAll('.rh').forEach(function(rh) {
    var th = rh.parentElement, startX, startW;
    rh.addEventListener('mousedown', function(e) {
      e.preventDefault(); startX = e.clientX; startW = th.offsetWidth;
      document.addEventListener('mousemove', onMove);
      document.addEventListener('mouseup', onUp);
    });
    function onMove(e) { th.style.width = Math.max(60, startW + e.clientX - startX) + 'px'; }
    function onUp() { document.removeEventListener('mousemove', onMove); document.removeEventListener('mouseup', onUp); }
  });
});
```

---

## Accomplishments Table

**Columns:** Deliverable | Contributions | Approach & Skills | Outcomes, Impact & Innovation

```html
<table class="tbl">
  <thead>
    <tr>
      <th style="width:45px;">Deliverable<span class="rh" data-col="0"></span></th>
      <th style="width:38%;">Contributions<span class="rh" data-col="1"></span></th>
      <th style="width:21%;">Approach &amp; Skills<span class="rh" data-col="2"></span></th>
      <th style="width:26%;">Outcomes, Impact &amp; Innovation<span class="rh" data-col="3"></span></th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td>
        <div class="proj-name">Project Name</div>
        <span class="pb pb-h2">Jul–Sep 2025</span>
      </td>
      <td><ul class="b"><li>...</li></ul></td>
      <td><ul class="b"><li>...</li></ul></td>
      <td><ul class="b"><li>...</li></ul></td>
    </tr>
  </tbody>
</table>
```

### Period Badges

```css
.pb { display:inline-block; font-size:calc(10px * var(--font-scale)); font-weight:600; padding:2px 8px; border-radius:6px; white-space:nowrap; margin-top:4px; }
.pb-h2 { background:#EBF5FF; color:#005CC5; }   /* H2 (Jul–Dec) — blue */
.pb-h1 { background:#EDFCF2; color:#1A7F47; }   /* H1 (Jan–Jun) — green */
.pb-now { background:#F3EEFF; color:#6B21A8; }  /* Present / Year-round — purple */
```

### Project name

```css
.proj-name { font-size:calc(11px * var(--font-scale)); font-weight:800; color:#1A2B3D; line-height:1.25; }
```

### Key metric underline

Use `.ku` for the most important numbers/outcomes (max 3-4 per table):

```css
.ku {
  text-decoration:underline;
  text-decoration-color:#007AFF;
  text-decoration-thickness:1.5px;
  text-underline-offset:2px;
  font-weight:700; color:#1A2B3D;
}
```

### Bullet lists

```css
ul.b { list-style:none; display:flex; flex-direction:column; gap:5px; }
ul.b li { padding-left:14px; position:relative; }
ul.b li::before { content:""; position:absolute; left:2px; top:7px; width:5px; height:5px; border-radius:50%; background:#007AFF; }
ul.b li b { color:#1A2B3D; font-weight:700; }
```

---

## Operational Excellence Table (AI Tooling)

**Columns:** Skill / Tool | Purpose | Capabilities | Adoption

```html
<table class="tbl">
  <thead>
    <tr>
      <th style="width:110px;">Skill / Tool<span class="rh" data-col="0"></span></th>
      <th style="width:30%;">Purpose<span class="rh" data-col="1"></span></th>
      <th style="width:28%;">Capabilities<span class="rh" data-col="2"></span></th>
      <th>Adoption<span class="rh" data-col="3"></span></th>
    </tr>
  </thead>
```

Tool names use monospace:
```css
.tool { font-family:'SF Mono',Menlo,monospace; font-size:calc(12px * var(--font-scale)); font-weight:700; color:#007AFF; }
```

---

## Skills Learned Table

**Columns:** Domain | Learning Highlights | Applied In | Development Resources

```css
.crs { font-size:calc(11px * var(--font-scale)); color:#5B6878; padding-left:13px; position:relative; margin-top:3px; }
.crs::before { content:"→"; position:absolute; left:0; color:#007AFF; font-weight:700; font-size:calc(9px * var(--font-scale)); top:1px; }
```

---

## Section Dividers

Between sections:
```html
<hr style="border:none;border-top:2px solid #E5E7EB;margin:0 0 48px 0;">
```

---

## Print CSS (Mandatory)

This is the critical fix for wide tables printing correctly. Never use `break-inside:avoid` on `<td>` alone — it causes column splits.

```css
@media print {
  #ui-toolbar, #ui-edit-bar, #ui-editor-modal { display:none !important; }
  body { background:#FFF !important; }

  /* Convert to block grid — prevents column split across pages */
  .tbl { display:block; border:none; box-shadow:none; }
  .tbl thead {
    display:grid;
    grid-template-columns: 110px 1fr 1fr 1fr;  /* match the tbody grid */
    gap:8px;
    background:#F3F6FA;
    border:1px solid #E5E7EB; border-radius:8px;
    padding:8px 12px; margin-bottom:6px;
  }
  .tbl thead tr { display:contents; }
  .tbl th {
    display:block; font-size:9px; font-weight:800; text-transform:uppercase;
    letter-spacing:.08em; color:#5B6878; padding:0; border:none; background:transparent;
  }
  .tbl tbody { display:block; }
  .tbl tbody tr {
    display:grid;
    grid-template-columns: 110px 1fr 1fr 1fr;  /* match thead */
    gap:8px;
    break-inside:avoid; page-break-inside:avoid;
    border:1px solid #E5E7EB; border-radius:8px;
    padding:10px 12px; margin-bottom:8px; background:#FFF;
  }
  .tbl tbody tr:nth-child(even) { background:#F7F9FC; }
  .tbl td { display:block; border:none; padding:0; font-size:10.5px; }

  .tbl tbody tr:hover td { background:inherit !important; }
  * { -webkit-print-color-adjust:exact !important; print-color-adjust:exact !important; }
}
```

**grid-template-columns must match between thead and tbody tr.** Adjust based on the actual table's column structure.

### Recommended paper size

When the user asks about PDF/print settings:
- **Width:** 297mm, **Height:** 210mm (A4 Landscape)
- **Margins:** 10mm all sides
- **Scale:** Fit to Page

---

## What This Mode Does NOT Do

- No dark mode (light is correct for professional review documents)
- No animations or SVG decorations
- No stat bar / KPI cards unless explicitly requested
- No emoji as icons
- No multi-column masonry layout — single-table-per-section only
