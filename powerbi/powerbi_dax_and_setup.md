# Power BI Data Model & DAX Measures Guide

Use the cleaned star-schema tables exported into `data/processed/` to build the `.pbix` report directly in **Power BI Desktop**, matching the layout in `design/figma_wireframe_spec.md`.

---

## 1. Star Schema Setup (Model View)

Import these three CSVs from `data/processed/`:
- **`fact_order_items`** *(Fact table — 9,994 line items)*
- **`dim_customers`** *(Customer dimension — 793 unique customers)*
- **`dim_products`** *(Product dimension — 1,862 unique products)*

Create a dedicated **Date Table** in Power BI (Modeling → New Table):
```dax
Dim_Date =
ADDCOLUMNS (
    CALENDAR ( DATE ( 2014, 1, 1 ), DATE ( 2017, 12, 31 ) ),
    "Year", YEAR ( [Date] ),
    "Quarter", "Q" & FORMAT ( [Date], "Q" ),
    "YearQuarter", FORMAT ( [Date], "YYYY" ) & "-Q" & FORMAT ( [Date], "Q" ),
    "MonthNo", MONTH ( [Date] ),
    "MonthName", FORMAT ( [Date], "MMM" ),
    "YearMonth", FORMAT ( [Date], "YYYY-MM" )
)
```

### Relationships (All `1 : *`, Single Filter Direction)
- `dim_customers[customer_id]` → `fact_order_items[customer_id]`
- `dim_products[product_id]` → `fact_order_items[product_id]`
- `Dim_Date[Date]` → `fact_order_items[order_date]`

---

## 2. Core DAX Measures (`_Measures` Table)

```dax
Total Revenue = SUM ( fact_order_items[sales] )

Total Profit = SUM ( fact_order_items[profit] )

Profit Margin % =
DIVIDE ( [Total Profit], [Total Revenue], 0 )

Total Orders = DISTINCTCOUNT ( fact_order_items[order_id] )

Active Customers = DISTINCTCOUNT ( fact_order_items[customer_id] )

Average Order Value (AOV) =
DIVIDE ( [Total Revenue], [Total Orders], 0 )

Average Discount % = AVERAGE ( fact_order_items[discount] )

Loss-Making Items =
CALCULATE (
    COUNTROWS ( fact_order_items ),
    fact_order_items[profit] < 0
)

Loss Item Rate % =
DIVIDE ( [Loss-Making Items], COUNTROWS ( fact_order_items ), 0 )

Gross Margin Leakage ($) =
ABS (
    CALCULATE (
        SUM ( fact_order_items[profit] ),
        fact_order_items[profit] < 0
    )
)

Profit at Full Price (0% Disc) =
CALCULATE (
    [Total Profit],
    fact_order_items[discount] = 0
)

YoY Revenue Growth % =
VAR PrevYearRev =
    CALCULATE ( [Total Revenue], SAMEPERIODLASTYEAR ( Dim_Date[Date] ) )
RETURN
DIVIDE ( [Total Revenue] - PrevYearRev, PrevYearRev, BLANK () )

YoY Profit Growth % =
VAR PrevYearProfit =
    CALCULATE ( [Total Profit], SAMEPERIODLASTYEAR ( Dim_Date[Date] ) )
RETURN
DIVIDE ( [Total Profit] - PrevYearProfit, PrevYearProfit, BLANK () )

Repeat Customer Rate % =
VAR CustomerOrders =
    SUMMARIZE (
        dim_customers,
        dim_customers[customer_id],
        "OrderCnt", DISTINCTCOUNT ( fact_order_items[order_id] )
    )
VAR RepeatCusts =
    COUNTROWS ( FILTER ( CustomerOrders, [OrderCnt] >= 2 ) )
RETURN
DIVIDE ( RepeatCusts, [Active Customers], 0 )
```

---

## 3. Recommended Report Pages

1. **Page 1 — Executive Overview:**
   - Top Cards: `Total Revenue`, `Total Profit`, `Profit Margin %`, `Gross Margin Leakage ($)`, `Loss Item Rate %`
   - Line & Clustered Column Chart: `Dim_Date[Year]` vs. `[Total Revenue]` & `[Profit Margin %]`
   - Matrix / Bar Chart: `fact_order_items[region]` & `dim_customers[segment]` profitability
   - Slicers: `Dim_Date[Year]`, `fact_order_items[region]`, `dim_customers[segment]`

2. **Page 2 — Discount & Margin Leakage Diagnostic:**
   - Clustered Bar: `fact_order_items[discount_band]` vs. `[Total Profit]` & `[Loss Item Rate %]`
   - Diverging Bar: `dim_products[sub_category]` sorted ascending by `[Total Profit]` (conditional formatting: `< 0` in `#DC2626`)
   - Top-N Table: Top 10 loss-making SKUs with `[Total Revenue]`, `[Total Profit]`, and `[Average Discount %]`

3. **Page 3 — Retention & Customer Value:**
   - KPI Cards: `Active Customers`, `Repeat Customer Rate %`, `Average Order Value (AOV)`
   - Customer Lifetime Scatter / Matrix built from `sql_outputs/q11_rfm_customer_segmentation*.csv`
