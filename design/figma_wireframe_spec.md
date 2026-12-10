# Figma Executive Dashboard Wireframe & Design System

This specification documents the layout hierarchy, visual tokens, and component grid used to bridge **Figma UI/UX wireframing** with both the **Power BI Executive Report** and the standalone **HTML Executive Dashboard** (`dashboard/index.html`).

---

## 1. Canvas & Grid System
- **Desktop Artboard:** `1440px × 900px` (16:9 widescreen parity with Power BI's `1280×720` canvas).
- **Grid:** 12 columns, `24px` outer padding, `16px` gutter spacing.
- **Reading Flow (Z-Pattern for Executive Stakeholders):**
  1. **Header & Filter Bar** (`Height: 68px`) — Report title, data refresh scope (`2014–2017`), and interactive filter pills (`Year`, `Region`, `Customer Segment`).
  2. **KPI Strip** (`4 Equal Cards × 3 Columns`) — `Total Revenue`, `Net Profit`, `Profit Margin %`, `Loss-Making Items / Margin Leakage`.
  3. **Primary Diagnostic Row** (`6 + 6 Columns`) — *Margin Leakage by Discount Band* (left) + *Sub-Category Profit vs. Loss Ranking* (right).
  4. **Secondary Strategic Row** (`6 + 6 Columns`) — *YoY / Regional Performance Breakdown* (left) + *Cohort Retention & RFM Value Concentration* (right).

---

## 2. Color & Semantic Status Tokens

| Token Name | Hex Code | Usage Rule |
| :--- | :--- | :--- |
| `bg-canvas` | `#F8FAFC` | Dashboard page background |
| `bg-card` | `#FFFFFF` | Card surface with `1px solid #E2E8F0` border & `10px` radius |
| `text-primary` | `#0F172A` | Primary headings & KPI numbers |
| `text-muted` | `#475569` | Axis labels, subtitles, secondary metadata |
| `brand-primary` | `#1E3A8A` | Revenue bars, active slicer pills, positive benchmarks |
| `status-profit` | `#059669` | Profitable margin trends & 0%-discount baselines |
| `status-warning` | `#D97706` | Moderate discount warning band (`21%–40%`) |
| `status-leakage` | `#DC2626` | Negative net profit, heavy discount bands (`>40%`), loss-making sub-categories |

---

## 3. Typography Hierarchy
- **Font Family:** `'Inter', 'Segoe UI', sans-serif` (tabular numerals enabled for KPI alignment: `font-variant-numeric: tabular-nums`).
- **Page Title:** `20px` SemiBold (`#0F172A`)
- **KPI Metric Value:** `26px` Bold (`#0F172A`)
- **Card Title:** `14px` SemiBold (`#0F172A`)
- **Card Insight Subtitle:** `12px` Regular (`#475569`) — *Every visual carries an action-oriented insight caption instead of a passive title.*

---

## 4. UX Decisions Made for Business Stakeholders
- **No decorative gauges or 3D pie charts:** Replaced with horizontal diverging bars and grouped comparisons so stakeholders spot negative margin drains immediately.
- **Consistent semantic red (`#DC2626`):** Reserved strictly for negative profit and heavy-discount leakage so executive attention goes directly to margin recovery levers.
- **Single-click cross-filtering:** Top-bar slicers keep cognitive load low for non-technical managers during live review meetings.
