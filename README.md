# Retail Margin Leakage, Discount Elasticity & Customer Retention Analytics

An end-to-end **Business Analytics & SQL Intelligence** project analyzing **9,994 retail order line items** (**5,009 orders**, **793 customers**, **2014–2017**) to diagnose **where heavy discounting destroys operating margin**, identify **high-value at-risk customers**, and translate SQL findings into **Power BI DAX**, **Figma wireframe specifications**, and an **interactive executive dashboard**.

> **Built by:** Ayush Bapusaheb Jawale — B.Tech AI & Data Science (DSY), Sanjivani University  
> **Live Interactive Dashboard:** https://ayush-2502.github.io/retail-margin-churn-analytics/dashboard/  
> **Core Toolkit:** SQL (SQLite Star Schema, CTEs, Window Functions) • Python (Pandas, NumPy, Matplotlib, Seaborn) • Power BI (DAX Model Spec) • Figma (UI/UX Wireframe Tokens)

---

## 1. Business Problem
Between **2014 and 2017**, the business grew annual revenue by **51.4%** (from **$484.2K** to **$733.2K**), generating **$2,297,200.86** in total sales and **$286,397.02** in net profit (**12.47% margin**). However, **1,871 line items (18.72%)** lost money—leaking **$156,131.28** in gross negative profit.

This analysis answers four executive questions:
1. **At what discount threshold does revenue growth turn profit-negative?**
2. **Which product sub-categories and states drive the majority of margin leakage?**
3. **How strongly does customer retention concentrate revenue and profit across RFM tiers?**
4. **What concrete pricing guardrails and win-back actions recover margin immediately?**

---

## 2. Key Quantified Findings (SQL-Verified)

### A. Discounts Above 20% Trigger Severe Margin Collapse
| Discount Band | Line Items | Share of Items | Revenue | Net Profit | Margin % | Loss-Making Items | Loss Rate % |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **0% (Full Price)** | 4,798 | 48.01% | $1,087,908.47 | **+$320,987.60** | **+29.51%** | 0 | **0.00%** |
| **1%–20% (Low)** | 3,803 | 38.05% | $846,522.24 | **+$100,785.47** | **+11.91%** | 523 | 13.75% |
| **21%–40% (Moderate)** | 460 | 4.60% | $234,137.90 | **-$35,817.47** | **-15.30%** | 415 | **90.22%** |
| **>40% (Heavy)** | 933 | 9.34% | $128,632.25 | **-$99,558.59** | **-77.40%** | 933 | **100.00%** |

- **100% of all 933 orders discounted above 40%** were unprofitable, destroying **$99,558.59** on just $128.6K of sales.
- **90.22% of 21%–40% discounted items** lost money (**-$35,817.47** net profit).
- Combined, discounts above 20% (**13.94% of item volume**) erased **$135,376.06** in net profit.

### B. Product Sub-Category & State Margin Drains
- **Net Negative Sub-Categories:**
  - **Tables:** **-$17,725.48** net profit (`-8.56%` margin, `26.13%` avg discount, `203` loss items leaking **$32,412.15**).
  - **Bookcases:** **-$3,472.56** net profit (`-3.02%` margin, `21.11%` avg discount).
  - **Supplies:** **-$1,189.10** net profit (`-2.55%` margin).
- **Hidden Margin Traps (Profitable Overall, Heavy Internal Leakage):**
  - **Binders** netted **+$30,221.76** overall, yet suffered **613 loss-making items** leaking **$38,510.50** at a `37.23%` average discount.
  - **Machines** netted only **+$3,384.76** on `$189,238.63` revenue because **$30,118.67** leaked across 44 discounted loss orders (e.g., *Cubify CubeX 3D Printer Double Head Print* averaged `53.33%` discount and lost **-$8,879.97**).
- **Top Loss-Generating States:** **Texas** (`-$25,729.36` net, `37.02%` avg discount), **Ohio** (`-$16,971.38`, `32.49%` avg discount), **Pennsylvania** (`-$15,559.96`, `32.86%`), and **Illinois** (`-$12,607.89`, `39.00%`).

### C. Customer Retention & RFM Value Concentration
- **High Repeat Dependency:** **75.41%** of customers (**598 of 793**) placed 5+ orders and generated **87.87% of total revenue** (**$2,018,472.62**) and **90.86% of total profit** (**$260,214.44**).
- **141 `At-Risk High-Value` Customers (`17.78%` of base):** Average **7.55 orders** and **225.3 days** since last purchase, representing **$528,355.95 (23.00%)** in historical revenue and **$90,885.07** in profit—the single largest win-back opportunity.

---

## 3. Executive Visual Diagnostics

### Revenue Growth vs. Margin Stability
![Annual Revenue Growth vs. Profit Margin Stability](reports/figures/01_yoy_revenue_and_margin_trend.png)

### Discount Elasticity & Margin Leakage
![Discount Band Margin Leakage](reports/figures/02_discount_band_margin_leakage.png)

### Sub-Category Profit Leaders vs. Margin Drains
![Sub-Category Profit Drivers](reports/figures/03_subcategory_profit_drivers.png)

### Cohort Retention & RFM Customer Concentration
![Cohort Retention and RFM](reports/figures/04_cohort_retention_and_rfm.png)

---

## 4. Actionable Business Recommendations
1. **Enforce a Hard 20% Standard Discount Cap (Manager Approval Required Above 20%):** Eliminating or repricing the `>20%` discount tiers directly addresses **$135.4K** in net losses across `1,393` line items, starting with **Texas** and **Illinois** (`Central` region) and **Ohio/Pennsylvania** (`East`).
2. **Restructure Furniture (`Tables` & `Bookcases`) & `Machines` Pricing:** Bundle high-ticket printers (`Machines`) with maintenance contracts rather than 40%–53% upfront markdowns, and audit freight/minimum order thresholds on `Tables`.
3. **Launch Targeted Win-Back Campaign for 141 `At-Risk High-Value` Customers:** Prioritize personalized outreach (modest `10%–15%` loyalty incentives rather than blanket `>30%` promos) to re-engage customers averaging `7.55` historical orders and **$90.9K** in profit contribution.

---

## 5. Architecture & Repository Structure

```text
retail-margin-churn-analytics/
├── data/
│   ├── raw/superstore.csv                  # 9,994 retail order items (2014–2017)
│   └── processed/                          # Power BI star-schema CSVs & verified SQL CSV outputs
├── sql/
│   ├── 01_schema_and_views.sql             # Normalized star schema (dim_customers, dim_products, fact_order_items)
│   ├── 02_executive_kpis.sql               # Headline KPIs, YoY LAG(), regional/segment rank, ship turnaround
│   ├── 03_margin_leakage_analysis.sql      # Discount band elasticity, sub-category/state/SKU loss drains
│   └── 04_cohort_retention_rfm.sql         # Acquisition cohort retention, repeat buckets, NTILE RFM segmentation
├── src/
│   └── run_pipeline.py                     # End-to-end ETL -> SQLite -> SQL validation -> figures -> dashboard JSON
├── reports/figures/                        # High-resolution 300 DPI executive charts
├── dashboard/
│   └── index.html                          # Offline interactive HTML executive dashboard (Figma-aligned tokens)
├── powerbi/
│   └── powerbi_dax_and_setup.md            # Star schema relationships & 14 DAX measures for Power BI Desktop
└── design/
    └── figma_wireframe_spec.md             # 12-column Figma layout grid, color tokens & UX decisions
```

---

## 6. How to Run Locally

```bash
pip install -r requirements.txt
python src/run_pipeline.py
```

- Opens `dashboard/index.html` directly in any browser for interactive filtering by **Year**, **Region**, and **Customer Segment**.
- Import `data/processed/*.csv` into **Power BI Desktop** using the relationship model and DAX measures in [powerbi/powerbi_dax_and_setup.md](powerbi/powerbi_dax_and_setup.md).

---

## 7. Data Quality Notes
- **Source:** Public Sample Superstore retail transaction dataset (`9,994` line items, `0` null values, `2014-01-03` to `2017-12-30`).
- **Master Data Hygiene:** During star-schema normalization, `32` `product_id` keys appeared with minor name variants in the raw file and `8` `(order_id, product_id)` combinations appeared across split line items; `dim_products` preserves unique `product_id` keys (`1,862` products) while `fact_order_items` retains `row_id` (`1..9,994`) as the grain so revenue and profit totals reconcile exactly (`$2,297,200.86` sales, `$286,397.02` profit).
