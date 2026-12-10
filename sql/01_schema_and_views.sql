-- ============================================================================
-- 01_schema_and_views.sql
-- Star Schema DDL & Analytical Views for Retail Margin & Retention Analytics
-- Engine: SQLite 3.x
-- ============================================================================

DROP VIEW IF EXISTS vw_order_enriched;
DROP VIEW IF EXISTS vw_customer_summary;
DROP TABLE IF EXISTS fact_order_items;
DROP TABLE IF EXISTS dim_products;
DROP TABLE IF EXISTS dim_customers;

CREATE TABLE dim_customers (
    customer_id   TEXT PRIMARY KEY,
    customer_name TEXT NOT NULL,
    segment       TEXT NOT NULL
);

CREATE TABLE dim_products (
    product_id    TEXT PRIMARY KEY,
    product_name  TEXT NOT NULL,
    category      TEXT NOT NULL,
    sub_category  TEXT NOT NULL
);

CREATE TABLE fact_order_items (
    row_id         INTEGER PRIMARY KEY,
    order_id       TEXT NOT NULL,
    order_date     TEXT NOT NULL,
    ship_date      TEXT NOT NULL,
    ship_mode      TEXT NOT NULL,
    customer_id    TEXT NOT NULL REFERENCES dim_customers(customer_id),
    product_id     TEXT NOT NULL REFERENCES dim_products(product_id),
    country        TEXT NOT NULL,
    city           TEXT NOT NULL,
    state          TEXT NOT NULL,
    postal_code    TEXT,
    region         TEXT NOT NULL,
    sales          REAL NOT NULL,
    quantity       INTEGER NOT NULL,
    discount       REAL NOT NULL,
    profit         REAL NOT NULL,
    shipping_days  INTEGER NOT NULL,
    discount_band  TEXT NOT NULL,
    is_loss_item   INTEGER NOT NULL,
    order_year     INTEGER NOT NULL,
    order_quarter  TEXT NOT NULL,
    order_month    TEXT NOT NULL
);

CREATE INDEX idx_fact_order_id    ON fact_order_items(order_id);
CREATE INDEX idx_fact_customer_id ON fact_order_items(customer_id);
CREATE INDEX idx_fact_product_id  ON fact_order_items(product_id);
CREATE INDEX idx_fact_order_date  ON fact_order_items(order_date);

-- Enriched analytical view joining star dimensions
CREATE VIEW vw_order_enriched AS
SELECT
    f.row_id,
    f.order_id,
    f.order_date,
    f.order_year,
    f.order_quarter,
    f.order_month,
    f.ship_date,
    f.ship_mode,
    f.shipping_days,
    f.customer_id,
    c.customer_name,
    c.segment,
    f.region,
    f.state,
    f.city,
    f.product_id,
    p.product_name,
    p.category,
    p.sub_category,
    f.sales,
    f.quantity,
    f.discount,
    f.discount_band,
    f.profit,
    ROUND(CASE WHEN f.sales > 0 THEN (f.profit * 100.0 / f.sales) ELSE 0 END, 2) AS profit_margin_pct,
    f.is_loss_item
FROM fact_order_items f
JOIN dim_customers c ON f.customer_id = c.customer_id
JOIN dim_products  p ON f.product_id  = p.product_id;

-- Customer-level lifetime summary view for retention & RFM
CREATE VIEW vw_customer_summary AS
SELECT
    c.customer_id,
    c.customer_name,
    c.segment,
    MIN(f.order_date) AS first_order_date,
    MAX(f.order_date) AS last_order_date,
    CAST(SUBSTR(MIN(f.order_date), 1, 4) AS INTEGER) AS cohort_year,
    COUNT(DISTINCT f.order_id) AS total_orders,
    COUNT(f.row_id) AS total_line_items,
    SUM(f.quantity) AS total_units,
    ROUND(SUM(f.sales), 2) AS lifetime_sales,
    ROUND(SUM(f.profit), 2) AS lifetime_profit,
    ROUND(AVG(f.discount) * 100.0, 2) AS avg_discount_pct,
    ROUND(CASE WHEN SUM(f.sales) > 0 THEN (SUM(f.profit) * 100.0 / SUM(f.sales)) ELSE 0 END, 2) AS lifetime_margin_pct
FROM dim_customers c
JOIN fact_order_items f ON c.customer_id = f.customer_id
GROUP BY c.customer_id, c.customer_name, c.segment;
