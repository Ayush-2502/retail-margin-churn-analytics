-- ============================================================================
-- 04_cohort_retention_rfm.sql
-- Customer Cohort Retention, Repeat Purchase & RFM Segmentation
-- ============================================================================

-- Q9: Annual Acquisition Cohort Retention Matrix (2014-2017)
WITH customer_cohorts AS (
    SELECT
        customer_id,
        CAST(SUBSTR(MIN(order_date), 1, 4) AS INTEGER) AS cohort_year
    FROM fact_order_items
    GROUP BY customer_id
),
cohort_activity AS (
    SELECT
        cc.cohort_year,
        f.order_year - cc.cohort_year AS year_offset,
        COUNT(DISTINCT f.customer_id) AS active_customers
    FROM fact_order_items f
    JOIN customer_cohorts cc ON f.customer_id = cc.customer_id
    GROUP BY cc.cohort_year, f.order_year - cc.cohort_year
),
cohort_sizes AS (
    SELECT cohort_year, COUNT(*) AS cohort_size
    FROM customer_cohorts
    GROUP BY cohort_year
)
SELECT
    ca.cohort_year,
    cs.cohort_size,
    ca.year_offset,
    ca.active_customers,
    ROUND(ca.active_customers * 100.0 / cs.cohort_size, 2) AS retention_rate_pct
FROM cohort_activity ca
JOIN cohort_sizes cs ON ca.cohort_year = cs.cohort_year
ORDER BY ca.cohort_year, ca.year_offset;

-- Q10: Repeat Purchase Frequency Distribution & Revenue Contribution
WITH order_buckets AS (
    SELECT
        customer_id,
        segment,
        total_orders,
        lifetime_sales,
        lifetime_profit,
        CASE
            WHEN total_orders = 1 THEN '1 Order (One-Time)'
            WHEN total_orders BETWEEN 2 AND 4 THEN '2-4 Orders (Occasional)'
            WHEN total_orders BETWEEN 5 AND 7 THEN '5-7 Orders (Loyal)'
            ELSE '8+ Orders (VIP)'
        END AS order_tier
    FROM vw_customer_summary
)
SELECT
    order_tier,
    COUNT(customer_id) AS customer_count,
    ROUND(COUNT(customer_id) * 100.0 / SUM(COUNT(customer_id)) OVER (), 2) AS share_of_customers_pct,
    ROUND(SUM(lifetime_sales), 2) AS total_revenue,
    ROUND(SUM(lifetime_sales) * 100.0 / SUM(SUM(lifetime_sales)) OVER (), 2) AS share_of_revenue_pct,
    ROUND(SUM(lifetime_profit), 2) AS total_profit,
    ROUND(AVG(lifetime_sales), 2) AS avg_ltv_sales
FROM order_buckets
GROUP BY order_tier
ORDER BY MIN(total_orders);

-- Q11: RFM Customer Segmentation (Snapshot Date = 2017-12-31)
WITH rfm_raw AS (
    SELECT
        customer_id,
        customer_name,
        segment,
        CAST(julianday('2017-12-31') - julianday(last_order_date) AS INTEGER) AS recency_days,
        total_orders AS frequency,
        lifetime_sales AS monetary,
        lifetime_profit
    FROM vw_customer_summary
),
rfm_scores AS (
    SELECT
        *,
        -- Higher R score = more recent purchase (lower recency_days)
        6 - NTILE(5) OVER (ORDER BY recency_days ASC) AS r_score,
        NTILE(5) OVER (ORDER BY frequency ASC) AS f_score,
        NTILE(5) OVER (ORDER BY monetary ASC) AS m_score
    FROM rfm_raw
),
rfm_labeled AS (
    SELECT
        *,
        CASE
            WHEN r_score >= 4 AND f_score >= 4 AND m_score >= 4 THEN 'Champions'
            WHEN r_score >= 3 AND f_score >= 3 THEN 'Loyal Customers'
            WHEN r_score >= 4 AND f_score <= 2 THEN 'Recent / Promising'
            WHEN r_score <= 2 AND f_score >= 3 THEN 'At-Risk High-Value'
            WHEN r_score = 2 AND f_score <= 2 THEN 'Hibernating'
            ELSE 'Needs Attention / Dormant'
        END AS rfm_segment
    FROM rfm_scores
)
SELECT
    rfm_segment,
    COUNT(customer_id) AS customers,
    ROUND(COUNT(customer_id) * 100.0 / SUM(COUNT(customer_id)) OVER (), 2) AS share_of_customers_pct,
    ROUND(AVG(recency_days), 1) AS avg_recency_days,
    ROUND(AVG(frequency), 2) AS avg_orders,
    ROUND(SUM(monetary), 2) AS total_revenue,
    ROUND(SUM(monetary) * 100.0 / SUM(SUM(monetary)) OVER (), 2) AS share_of_revenue_pct,
    ROUND(SUM(lifetime_profit), 2) AS total_profit
FROM rfm_labeled
GROUP BY rfm_segment
ORDER BY total_revenue DESC;
