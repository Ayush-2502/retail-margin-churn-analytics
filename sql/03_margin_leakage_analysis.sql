-- ============================================================================
-- 03_margin_leakage_analysis.sql
-- Discount Elasticity, Loss-Making Sub-Categories & Profit Leakage Diagnostics
-- ============================================================================

-- Q5: Profitability Collapse by Discount Band
SELECT
    discount_band,
    COUNT(row_id) AS line_items,
    ROUND(COUNT(row_id) * 100.0 / SUM(COUNT(row_id)) OVER (), 2) AS share_of_items_pct,
    ROUND(SUM(sales), 2) AS revenue,
    ROUND(SUM(profit), 2) AS total_profit,
    ROUND(SUM(profit) * 100.0 / SUM(sales), 2) AS margin_pct,
    SUM(is_loss_item) AS loss_items,
    ROUND(SUM(is_loss_item) * 100.0 / COUNT(row_id), 2) AS loss_rate_pct,
    ROUND(SUM(CASE WHEN profit < 0 THEN profit ELSE 0 END), 2) AS gross_negative_profit
FROM vw_order_enriched
GROUP BY discount_band
ORDER BY
    CASE discount_band
        WHEN '0% (Full Price)'      THEN 1
        WHEN '1%-20% (Low)'         THEN 2
        WHEN '21%-40% (Moderate)'   THEN 3
        ELSE 4
    END;

-- Q6: Category & Sub-Category Margin Ranking (Identify Profit Leaders vs. Margin Drains)
WITH subcat_stats AS (
    SELECT
        category,
        sub_category,
        COUNT(DISTINCT order_id) AS orders,
        SUM(quantity) AS units_sold,
        ROUND(SUM(sales), 2) AS revenue,
        ROUND(SUM(profit), 2) AS net_profit,
        ROUND(SUM(profit) * 100.0 / SUM(sales), 2) AS margin_pct,
        ROUND(AVG(discount) * 100.0, 2) AS avg_discount_pct,
        SUM(is_loss_item) AS loss_items,
        ROUND(SUM(CASE WHEN profit < 0 THEN ABS(profit) ELSE 0 END), 2) AS total_loss_leakage
    FROM vw_order_enriched
    GROUP BY category, sub_category
)
SELECT
    category,
    sub_category,
    orders,
    units_sold,
    revenue,
    net_profit,
    margin_pct,
    avg_discount_pct,
    loss_items,
    total_loss_leakage,
    RANK() OVER (ORDER BY net_profit DESC) AS profitability_rank
FROM subcat_stats
ORDER BY net_profit ASC;

-- Q7: Top 10 States by Loss Leakage (Where High Discounting Destroys Margin)
SELECT
    region,
    state,
    COUNT(row_id) AS line_items,
    ROUND(AVG(discount) * 100.0, 2) AS avg_discount_pct,
    ROUND(SUM(sales), 2) AS revenue,
    ROUND(SUM(profit), 2) AS net_profit,
    ROUND(SUM(profit) * 100.0 / SUM(sales), 2) AS margin_pct,
    SUM(is_loss_item) AS loss_items
FROM vw_order_enriched
GROUP BY region, state
ORDER BY net_profit ASC
LIMIT 10;

-- Q8: High-Revenue Loss-Making Products (Top 10 Margin Traps)
SELECT
    product_id,
    product_name,
    category,
    sub_category,
    COUNT(row_id) AS times_ordered,
    ROUND(AVG(discount) * 100.0, 2) AS avg_discount_pct,
    ROUND(SUM(sales), 2) AS total_sales,
    ROUND(SUM(profit), 2) AS total_profit
FROM vw_order_enriched
GROUP BY product_id, product_name, category, sub_category
HAVING SUM(profit) < 0
ORDER BY total_profit ASC
LIMIT 10;
