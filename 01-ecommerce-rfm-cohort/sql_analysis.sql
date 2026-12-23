-- ============================================================================
-- E-Commerce Customer Retention & RFM Analysis (SQLite)
-- ============================================================================

-- 1. Monthly Revenue & Active Customers Trend
SELECT
    strftime('%Y-%m', order_date) AS order_month,
    COUNT(DISTINCT order_id) AS total_orders,
    COUNT(DISTINCT customer_id) AS active_customers,
    ROUND(SUM(total_amount), 2) AS total_revenue,
    ROUND(SUM(total_amount) / COUNT(DISTINCT order_id), 2) AS avg_order_value
FROM transactions
GROUP BY order_month
ORDER BY order_month;

-- 2. RFM Base Metrics per Customer (Reference Date: 2026-01-01)
WITH customer_rfm AS (
    SELECT
        customer_id,
        CAST(julianday('2026-01-01') - julianday(MAX(order_date)) AS INTEGER) AS recency_days,
        COUNT(DISTINCT order_id) AS frequency,
        ROUND(SUM(total_amount), 2) AS monetary
    FROM transactions
    GROUP BY customer_id
),
rfm_scores AS (
    SELECT
        customer_id,
        recency_days,
        frequency,
        monetary,
        NTILE(5) OVER (ORDER BY recency_days DESC) AS r_score,
        NTILE(5) OVER (ORDER BY frequency ASC) AS f_score,
        NTILE(5) OVER (ORDER BY monetary ASC) AS m_score
    FROM customer_rfm
)
SELECT
    customer_id,
    recency_days,
    frequency,
    monetary,
    r_score,
    f_score,
    m_score,
    (r_score + f_score + m_score) AS rfm_total
FROM rfm_scores
ORDER BY rfm_total DESC, monetary DESC
LIMIT 20;

-- 3. Pareto 80/20 Check: Share of Revenue by Top 20% Customers
WITH customer_rev AS (
    SELECT
        customer_id,
        SUM(total_amount) AS revenue
    FROM transactions
    GROUP BY customer_id
),
ranked AS (
    SELECT
        customer_id,
        revenue,
        NTILE(5) OVER (ORDER BY revenue DESC) AS revenue_quintile
    FROM customer_rev
)
SELECT
    revenue_quintile,
    COUNT(*) AS customer_count,
    ROUND(SUM(revenue), 2) AS quintile_revenue,
    ROUND(100.0 * SUM(revenue) / (SELECT SUM(revenue) FROM customer_rev), 2) AS revenue_pct
FROM ranked
GROUP BY revenue_quintile
ORDER BY revenue_quintile;

