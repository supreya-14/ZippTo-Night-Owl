-- =============================================================================
-- ZippTo Night Owl — All 12 Business Questions (SQLite)
-- Database: data/cleaned/zippto.db
--
-- Business Definitions:
--   Night        = orders placed between 00:00 and 03:59 IST (is_night = 1)
--   Day          = all other orders (is_night = 0)
--   Since launch = orders placed on or after 2026-09-28 00:00 IST (Weeks 9-16)
--   Cleaned data = delivered orders only, duplicates & test orders removed,
--                  city spellings fixed, UTC converted to IST
--   Refunds      = separate negative rows linked by base_order_id (order_id sans '-R')
--   Costs        = cost_sheet.json & cost_rider_by_hour.csv
-- =============================================================================

-- Q1: How many delivered orders are there after cleaning across all 16 weeks?
-- [Q1]
SELECT
    COUNT(*) AS total_delivered_orders
FROM delivered_orders;

-- Q2: What is the net GMV (GMV minus refunds) by city since launch? Rank the cities.
-- [Q2]
WITH refund_by_order AS (
    SELECT
        base_order_id AS order_id,
        SUM(ABS(gmv)) AS refund_gmv
    FROM refunds
    GROUP BY base_order_id
)
SELECT
    RANK() OVER (ORDER BY SUM(d.gmv - COALESCE(r.refund_gmv, 0.0)) DESC) AS gmv_rank,
    d.city,
    COUNT(*) AS delivered_orders,
    ROUND(SUM(d.gmv), 2) AS gross_gmv,
    ROUND(SUM(COALESCE(r.refund_gmv, 0.0)), 2) AS refunded_gmv,
    ROUND(SUM(d.gmv - COALESCE(r.refund_gmv, 0.0)), 2) AS net_gmv
FROM delivered_orders d
LEFT JOIN refund_by_order r ON d.order_id = r.order_id
WHERE d.created_at_ist >= '2026-09-28 00:00:00'
GROUP BY d.city
ORDER BY net_gmv DESC;

-- Q3: What percentage of orders since launch are night orders?
-- [Q3]
SELECT
    COUNT(*) AS total_orders_since_launch,
    SUM(CASE WHEN CAST(strftime('%H', created_at_ist) AS INTEGER) < 4 THEN 1 ELSE 0 END) AS night_orders,
    SUM(CASE WHEN CAST(strftime('%H', created_at_ist) AS INTEGER) >= 4 THEN 1 ELSE 0 END) AS day_orders,
    ROUND(
        100.0 * SUM(CASE WHEN CAST(strftime('%H', created_at_ist) AS INTEGER) < 4 THEN 1 ELSE 0 END)
        / COUNT(*),
        4
    ) AS night_order_share_pct
FROM delivered_orders
WHERE created_at_ist >= '2026-09-28 00:00:00';

-- Q4: What is the average order value (GMV) of night orders and day orders since launch?
-- [Q4]
SELECT
    CASE
        WHEN CAST(strftime('%H', created_at_ist) AS INTEGER) < 4 THEN 'Night'
        ELSE 'Day'
    END AS daypart,
    COUNT(*) AS orders,
    ROUND(SUM(gmv), 2) AS total_gmv,
    ROUND(AVG(gmv), 2) AS aov_gmv
FROM delivered_orders
WHERE created_at_ist >= '2026-09-28 00:00:00'
GROUP BY daypart
ORDER BY daypart DESC;

-- Q5: What is the on-time % (delivered within promised minutes) for night and day orders since launch?
-- [Q5]
SELECT
    CASE
        WHEN CAST(strftime('%H', created_at_ist) AS INTEGER) < 4 THEN 'Night'
        ELSE 'Day'
    END AS daypart,
    COUNT(*) AS orders,
    SUM(CASE WHEN delivered_minutes <= promised_minutes THEN 1 ELSE 0 END) AS on_time_orders,
    ROUND(
        100.0 * SUM(CASE WHEN delivered_minutes <= promised_minutes THEN 1 ELSE 0 END)
        / COUNT(*),
        2
    ) AS on_time_pct,
    ROUND(AVG(delivered_minutes), 2) AS avg_delivered_min,
    ROUND(AVG(promised_minutes), 2) AS avg_promised_min
FROM delivered_orders
WHERE created_at_ist >= '2026-09-28 00:00:00'
GROUP BY daypart
ORDER BY daypart DESC;

-- Q6: What is the contribution margin per order for night and day orders since launch?
--     Includes net revenue after discounts (0.22*(GMV - discount) + delivery_fee),
--     minus rider cost, minus packaging cost, minus night store cost (incl. zero-order store-nights).
-- [Q6]
WITH order_economics AS (
    SELECT
        CASE
            WHEN CAST(strftime('%H', d.created_at_ist) AS INTEGER) < 4 THEN 'Night'
            ELSE 'Day'
        END AS daypart,
        COUNT(*) AS orders,
        SUM(d.gmv) AS gmv,
        SUM(d.discount) AS discount,
        SUM(d.delivery_fee) AS delivery_fee,
        SUM(cs.gross_margin_on_goods * (d.gmv - d.discount) + d.delivery_fee) AS net_revenue,
        SUM(rc.rider_cost_per_order) AS rider_cost,
        SUM(cs.packaging_cost_per_order) AS packaging_cost
    FROM delivered_orders d
    CROSS JOIN cost_sheet cs
    JOIN cost_rider_by_hour rc
        ON CAST(strftime('%H', d.created_at_ist) AS INTEGER) = rc.hour
    WHERE d.created_at_ist >= '2026-09-28 00:00:00'
    GROUP BY daypart
),
night_store_totals AS (
    -- Explicitly sums across ALL night-enabled store-nights (including any 0-order nights)
    SELECT
        'Night' AS daypart,
        COUNT(*) AS store_nights,
        SUM(CASE WHEN night_orders = 0 THEN 1 ELSE 0 END) AS zero_order_store_nights,
        SUM(night_store_cost) AS total_night_store_cost
    FROM store_nights
)
SELECT
    oe.daypart,
    oe.orders,
    ROUND(oe.net_revenue, 2) AS net_revenue,
    ROUND(oe.rider_cost, 2) AS rider_cost,
    ROUND(oe.packaging_cost, 2) AS packaging_cost,
    ROUND(COALESCE(nst.total_night_store_cost, 0.0), 2) AS night_store_cost,
    ROUND(
        oe.net_revenue - oe.rider_cost - oe.packaging_cost - COALESCE(nst.total_night_store_cost, 0.0),
        2
    ) AS total_contribution_margin,
    ROUND(
        (oe.net_revenue - oe.rider_cost - oe.packaging_cost - COALESCE(nst.total_night_store_cost, 0.0))
        / oe.orders,
        2
    ) AS cm_per_order
FROM order_economics oe
LEFT JOIN night_store_totals nst ON oe.daypart = nst.daypart
ORDER BY oe.daypart DESC;

-- Q7: Which city has the most negative contribution margin per night order?
-- [Q7]
WITH night_city_econ AS (
    SELECT
        d.city,
        COUNT(*) AS night_orders,
        SUM(cs.gross_margin_on_goods * (d.gmv - d.discount) + d.delivery_fee) AS net_revenue,
        SUM(rc.rider_cost_per_order) AS rider_cost,
        SUM(cs.packaging_cost_per_order) AS packaging_cost
    FROM delivered_orders d
    CROSS JOIN cost_sheet cs
    JOIN cost_rider_by_hour rc
        ON CAST(strftime('%H', d.created_at_ist) AS INTEGER) = rc.hour
    WHERE d.created_at_ist >= '2026-09-28 00:00:00'
      AND CAST(strftime('%H', d.created_at_ist) AS INTEGER) < 4
    GROUP BY d.city
),
night_city_store_cost AS (
    -- Includes all night-enabled store-nights per city (even 0-order store-nights)
    SELECT
        city,
        COUNT(*) AS store_nights,
        SUM(night_store_cost) AS night_store_cost
    FROM store_nights
    GROUP BY city
)
SELECT
    e.city,
    e.night_orders,
    s.store_nights,
    ROUND(e.net_revenue, 2) AS net_revenue,
    ROUND(e.rider_cost, 2) AS rider_cost,
    ROUND(e.packaging_cost, 2) AS packaging_cost,
    ROUND(s.night_store_cost, 2) AS night_store_cost,
    ROUND(e.net_revenue - e.rider_cost - e.packaging_cost - s.night_store_cost, 2) AS total_cm,
    ROUND((e.net_revenue - e.rider_cost - e.packaging_cost - s.night_store_cost) / e.night_orders, 2) AS cm_per_night_order
FROM night_city_econ e
JOIN night_city_store_cost s ON e.city = s.city
ORDER BY cm_per_night_order ASC;

-- Q8: Night repeat rate: among customers with >= 1 night order since launch,
--     what % placed 2 or more night orders?
-- [Q8]
WITH customer_night_orders AS (
    SELECT
        customer_id,
        COUNT(*) AS night_order_count
    FROM delivered_orders
    WHERE created_at_ist >= '2026-09-28 00:00:00'
      AND CAST(strftime('%H', created_at_ist) AS INTEGER) < 4
    GROUP BY customer_id
)
SELECT
    COUNT(*) AS unique_night_customers,
    SUM(CASE WHEN night_order_count >= 2 THEN 1 ELSE 0 END) AS repeat_night_customers,
    ROUND(
        100.0 * SUM(CASE WHEN night_order_count >= 2 THEN 1 ELSE 0 END)
        / COUNT(*),
        2
    ) AS night_repeat_rate_pct
FROM customer_night_orders;

-- Q9: Refund rate (refunded GMV as % of GMV) for night and day orders since launch.
-- [Q9]
WITH refund_by_order AS (
    SELECT
        base_order_id AS order_id,
        SUM(ABS(gmv)) AS refund_gmv
    FROM refunds
    GROUP BY base_order_id
)
SELECT
    CASE
        WHEN CAST(strftime('%H', d.created_at_ist) AS INTEGER) < 4 THEN 'Night'
        ELSE 'Day'
    END AS daypart,
    COUNT(*) AS orders,
    SUM(CASE WHEN COALESCE(r.refund_gmv, 0.0) > 0 THEN 1 ELSE 0 END) AS refunded_orders,
    ROUND(SUM(d.gmv), 2) AS gross_gmv,
    ROUND(SUM(COALESCE(r.refund_gmv, 0.0)), 2) AS refunded_gmv,
    ROUND(100.0 * SUM(COALESCE(r.refund_gmv, 0.0)) / SUM(d.gmv), 2) AS refund_rate_gmv_pct,
    ROUND(100.0 * SUM(CASE WHEN COALESCE(r.refund_gmv, 0.0) > 0 THEN 1 ELSE 0 END) / COUNT(*), 2) AS refund_rate_order_pct
FROM delivered_orders d
LEFT JOIN refund_by_order r ON d.order_id = r.order_id
WHERE d.created_at_ist >= '2026-09-28 00:00:00'
GROUP BY daypart
ORDER BY daypart DESC;

-- Q10: How many duplicate order rows were removed?
-- [Q10]
SELECT
    COUNT(*) AS raw_rows,
    COUNT(DISTINCT order_id) AS unique_order_ids,
    COUNT(*) - COUNT(DISTINCT order_id) AS duplicate_order_rows_removed
FROM raw_orders;

-- Q11: How many raw rows have timestamps stamped in UTC?
-- [Q11]
SELECT
    SUM(CASE WHEN created_at LIKE '%Z' THEN 1 ELSE 0 END) AS raw_utc_rows,
    SUM(CASE WHEN created_at NOT LIKE '%Z' THEN 1 ELSE 0 END) AS raw_ist_rows,
    COUNT(*) AS total_raw_rows
FROM raw_orders;

-- Q12: Experiment analysis — night orders per assigned user (free_delivery vs control)
--      and percentage lift since launch.
-- [Q12]
WITH group_users AS (
    SELECT
        experiment_group,
        COUNT(*) AS assigned_users
    FROM experiment_assignment
    GROUP BY experiment_group
),
group_night_orders AS (
    SELECT
        ea.experiment_group,
        COUNT(*) AS night_orders,
        COUNT(DISTINCT d.customer_id) AS converting_users
    FROM delivered_orders d
    JOIN experiment_assignment ea ON d.customer_id = ea.customer_id
    WHERE d.created_at_ist >= '2026-09-28 00:00:00'
      AND CAST(strftime('%H', d.created_at_ist) AS INTEGER) < 4
    GROUP BY ea.experiment_group
),
metrics AS (
    SELECT
        gu.experiment_group,
        gu.assigned_users,
        gno.night_orders,
        gno.converting_users,
        CAST(gno.night_orders AS REAL) / gu.assigned_users AS night_orders_per_user
    FROM group_users gu
    JOIN group_night_orders gno ON gu.experiment_group = gno.experiment_group
)
SELECT
    m.experiment_group,
    m.assigned_users,
    m.night_orders,
    m.converting_users,
    ROUND(m.night_orders_per_user, 6) AS night_orders_per_user,
    ROUND(
        100.0 * (
            (SELECT night_orders_per_user FROM metrics WHERE experiment_group = 'free_delivery')
            / (SELECT night_orders_per_user FROM metrics WHERE experiment_group = 'control')
            - 1.0
        ),
        2
    ) AS lift_pct_free_vs_control
FROM metrics m
ORDER BY m.experiment_group DESC;
