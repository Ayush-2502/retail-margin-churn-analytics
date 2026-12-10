-- ============================================================================
-- 02_executive_kpis.sql
-- Executive Revenue, Profit Margin & YoY Growth Queries
-- ============================================================================

-- Q1: Headline Business KPIs (Orders, Customers, Revenue, Profit, Margin, Loss Rate)
SELECT
    COUNT(DISTINCT order_id) AS total_orders,
    COUNT(DISTINCT customer_id) AS active_customers,
    COUNT(row_id) AS total_line_items,
    SUM(quantity) AS total_units_sold,
    ROUND(SUM(sales), 2) AS total_revenue,
    ROUND(SUM(profit), 2) AS total_profit,
    ROUND(SUM(profit) * 100.0 / SUM(sales), 2) AS overall_margin_pct,
    ROUND(SUM(sales) / COUNT(DISTINCT order_id), 2) AS avg_order_value,
    SUM(is_loss_item) AS loss_making_items,
    ROUND(SUM(is_loss_item) * 100.0 / COUNT(row_id), 2) AS loss_item_rate_pct
FROM vw_order_enriched;

-- Q2: Year-over-Year Revenue & Profit Growth using LAG() Window Function
WITH yearly_metrics AS (
    SELECT
        order_year,
        COUNT(DISTINCT order_id) AS orders,
        COUNT(DISTINCT customer_id) AS active_customers,
        ROUND(SUM(sales), 2) AS revenue,
        ROUND(SUM(profit), 2) AS profit,
        ROUND(SUM(profit) * 100.0 / SUM(sales), 2) AS margin_pct
    FROM vw_order_enriched
    GROUP BY order_year
)
SELECT
    order_year,
    orders,
    active_customers,
    revenue,
    LAG(revenue) OVER (ORDER BY order_year) AS prev_year_revenue,
    ROUND((revenue - LAG(revenue) OVER (ORDER BY order_year)) * 100.0 /
          NULLIF(LAG(revenue) OVER (ORDER BY order_year), 0), 2) AS yoy_revenue_growth_pct,
    profit,
    ROUND((profit - LAG(profit) OVER (ORDER BY order_year)) * 100.0 /
          NULLIF(LAG(profit) OVER (ORDER BY order_year), 0), 2) AS yoy_profit_growth_pct,
    margin_pct
FROM yearly_metrics
ORDER BY order_year;

-- Q3: Regional & Segment Revenue, Margin & Share of Total Profit
WITH region_segment AS (
    SELECT
        region,
        segment,
        COUNT(DISTINCT order_id) AS orders,
        ROUND(SUM(sales), 2) AS revenue,
        ROUND(SUM(profit), 2) AS profit,
        ROUND(SUM(profit) * 100.0 / SUM(sales), 2) AS margin_pct,
        ROUND(AVG(discount) * 100.0, 2) AS avg_discount_pct
    FROM vw_order_enriched
    GROUP BY region, segment
)
SELECT
    region,
    segment,
    orders,
    revenue,
    profit,
    margin_pct,
    avg_discount_pct,
    ROUND(profit * 100.0 / SUM(profit) OVER (), 2) AS share_of_total_profit_pct,
    RANK() OVER (ORDER BY profit DESC) AS profit_rank
FROM region_segment
ORDER BY profit DESC;

-- Q4: Ship Mode Turnaround & Fulfillment Speed
SELECT
    ship_mode,
    COUNT(DISTINCT order_id) AS orders,
    ROUND(AVG(shipping_days), 2) AS avg_ship_days,
    MIN(shipping_days) AS min_ship_days,
    MAX(shipping_days) AS max_ship_days,
    ROUND(SUM(sales), 2) AS revenue,
    ROUND(SUM(profit) * 100.0 / SUM(sales), 2) AS margin_pct
FROM vw_order_enriched
GROUP BY ship_mode
ORDER BY avg_ship_days ASC;
