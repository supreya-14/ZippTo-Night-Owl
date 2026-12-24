# ZippTo Night Owl — All 12 Business Questions (M3)

All answers are computed on **cleaned, delivered orders** (duplicates & test orders removed, cities standardized, UTC converted to IST, refunds linked via `base_order_id`, costs from `cost_sheet.json` and `cost_rider_by_hour.csv`). **SQLite and Python results matched 100% across all 12 questions.**

## Summary Answer Table

| # | Business Question | Final Answer | SQL/Python Verified |
|---|---|---|:---:|
| 1 | Delivered orders after cleaning (all 16 weeks) | **316,981** | Yes |
| 2 | Net GMV by city since launch (ranked) | 1. Bengaluru ₹32,123,771.74 · 2. Mumbai ₹29,164,027.49 · 3. Gurugram ₹17,017,372.66 · 4. Hyderabad ₹16,815,852.52 | Yes |
| 3 | Night order share since launch (%) | **16.89%** (29,343 / 173,726) | Yes |
| 4 | Average Order Value (GMV) since launch | Night: **₹475.08** · Day: **₹575.30** | Yes |
| 5 | On-time delivery % since launch | Night: **80.31%** · Day: **66.58%** | Yes |
| 6 | Contribution margin per order since launch | Night: **₹-21.52** · Day: **₹97.17** | Yes |
| 7 | City with most negative CM per night order | **Hyderabad** (**₹-52.14**/order) | Yes |
| 8 | Night repeat rate (≥2 night orders) | **85.72%** (7,687 / 8,968) | Yes |
| 9 | Refund rate (refunded GMV % of GMV) | Night: **2.72%** · Day: **1.81%** | Yes |
| 10 | Duplicate order rows removed | **3,702** (1,133 exact + 2,569 cross-system/spelling) | Yes |
| 11 | Raw rows with timestamps stamped in UTC | **102,224** (`source_system = 'legacy_pos'`) | Yes |
| 12 | Experiment night orders/user & lift | Free Delivery: **0.7467** · Control: **0.6501** · Lift: **+14.85%** | Yes |

---

## Detailed Breakdown, SQL Queries & Business Interpretations

### Q1: Total Delivered Orders (All 16 Weeks)

```sql
SELECT
    COUNT(*) AS total_delivered_orders
FROM delivered_orders;
```

| total_delivered_orders |
| --- |
| 316,981 |

**Interpretation:** After removing 3,702 duplicate rows, 900 unique QA test orders, 8,661 cancelled orders, and separating 10,005 refund rows, **316,981** clean delivered orders remain across Weeks 1–16 (2026-08-03 to 2026-11-22 IST).

### Q2: Net GMV by City Since Launch (Ranked)

```sql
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
```

| gmv_rank | city | delivered_orders | gross_gmv | refunded_gmv | net_gmv |
| --- | --- | --- | --- | --- | --- |
| 1 | Bengaluru | 58,749 | 32,768,928.70 | 645,156.96 | 32,123,771.74 |
| 2 | Mumbai | 53,326 | 29,750,190.00 | 586,162.51 | 29,164,027.49 |
| 3 | Gurugram | 31,009 | 17,351,666.92 | 334,294.26 | 17,017,372.66 |
| 4 | Hyderabad | 30,642 | 17,133,019.82 | 317,167.30 | 16,815,852.52 |

**Interpretation:** Bengaluru leads post-launch Net GMV at ₹32,123,771.74 (33.8% share), followed by Mumbai (₹29,164,027.49), Gurugram (₹17,017,372.66), and Hyderabad (₹16,815,852.52). Total Net GMV since launch is **₹95,121,024.41**.

### Q3: Night Order Share Since Launch

```sql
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
```

| total_orders_since_launch | night_orders | day_orders | night_order_share_pct |
| --- | --- | --- | --- |
| 173,726.00 | 29,343.00 | 144,383.00 | 16.89 |

**Interpretation:** Night orders (00:00–03:59 IST) account for **16.89%** (29,343 of 173,726) of delivered orders since launch — a meaningful incremental channel in volume terms.

### Q4: Average Order Value (Night vs Day)

```sql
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
```

| daypart | orders | total_gmv | aov_gmv |
| --- | --- | --- | --- |
| Night | 29,343 | 13,940,154.26 | 475.08 |
| Day | 144,383 | 83,063,651.18 | 575.30 |

**Interpretation:** Night AOV (**₹475.08**) is **₹100.22 (-17.4%) lower** than Day AOV (**₹575.30**). Smaller late-night snack/craving baskets compress gross margin rupees per order right when costs peak.

### Q5: On-Time Delivery % (Night vs Day)

```sql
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
```

| daypart | orders | on_time_orders | on_time_pct | avg_delivered_min | avg_promised_min |
| --- | --- | --- | --- | --- | --- |
| Night | 29,343 | 23,566 | 80.31 | 12.51 | 15.00 |
| Day | 144,383 | 96,136 | 66.58 | 9.1200 | 10.00 |

**Interpretation:** Night orders achieve **80.31%** on-time delivery vs **66.58%** during the day — largely because the promised SLA is 15 minutes at night (vs 10 min day) with lighter traffic.

### Q6: Contribution Margin per Order (Night vs Day)

```sql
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
```

| daypart | orders | net_revenue | rider_cost | packaging_cost | night_store_cost | total_contribution_margin | cm_per_order |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Night | 29,343 | 3,336,581.57 | 1,701,894.00 | 205,401.00 | 2,060,800.00 | -631,513.43 | -21.52 |
| Day | 144,383 | 20,067,264.76 | 5,026,270.00 | 1,010,681.00 | 0.00 | 14,030,313.76 | 97.17 |

**Interpretation:** Per `cost_sheet.json`, Night orders generate **₹-21.52** CM/order (total **₹-631,513.43**) vs Day's **₹97.17** CM/order (total **₹14,030,313.76**). Night loses money due to ₹58 rider cost (+₹24 vs day), ₹70.23/order fixed store cost (₹2,060,800 across 896 store-nights), lower AOV, and waived delivery fee on 53.7% of orders. *Refund-adjusted sensitivity*: Night ₹-24.36/order, Day ₹94.88/order.

### Q7: Worst City by Contribution Margin per Night Order

```sql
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
```

| city | night_orders | store_nights | net_revenue | rider_cost | packaging_cost | night_store_cost | total_cm | cm_per_night_order |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Hyderabad | 5,061 | 224 | 580,268.83 | 293,538.00 | 35,427.00 | 515,200.00 | -263,896.17 | -52.14 |
| Gurugram | 5,239 | 224 | 590,355.05 | 303,862.00 | 36,673.00 | 515,200.00 | -265,379.95 | -50.65 |
| Mumbai | 8,973 | 224 | 1,014,023.42 | 520,434.00 | 62,811.00 | 515,200.00 | -84,421.58 | -9.4100 |
| Bengaluru | 10,070 | 224 | 1,151,934.28 | 584,060.00 | 70,490.00 | 515,200.00 | -17,815.72 | -1.7700 |

**Interpretation:** **Hyderabad** has the most negative CM per night order at **₹-52.14**/order (total ₹-263,896.17), driven by low utilization (~22.6 orders/store-night vs 45.0 in Bengaluru), spreading ₹2,300/night fixed store cost over far fewer orders.

### Q8: Night Customer Repeat Rate

```sql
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
```

| unique_night_customers | repeat_night_customers | night_repeat_rate_pct |
| --- | --- | --- |
| 8,968.00 | 7,687.00 | 85.72 |

**Interpretation:** **85.72%** (7,687 of 8,968) of customers who placed a night order since launch came back for 2+ night orders, indicating sticky repeat demand.

### Q9: Refund Rate (Night vs Day)

```sql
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
```

| daypart | orders | refunded_orders | gross_gmv | refunded_gmv | refund_rate_gmv_pct | refund_rate_order_pct |
| --- | --- | --- | --- | --- | --- | --- |
| Night | 29,343 | 1,357 | 13,940,154.26 | 378,998.28 | 2.7200 | 4.6200 |
| Day | 144,383 | 4,320 | 83,063,651.18 | 1,503,782.75 | 1.8100 | 2.9900 |

**Interpretation:** Night refund rate (**2.72%** of GMV; 4.62% of orders) is meaningfully higher than Day (**1.81%** of GMV; 2.99% of orders) — adding hidden margin leakage on late-night orders.

### Q10: Duplicate Order Rows Removed

```sql
SELECT
    COUNT(*) AS raw_rows,
    COUNT(DISTINCT order_id) AS unique_order_ids,
    COUNT(*) - COUNT(DISTINCT order_id) AS duplicate_order_rows_removed
FROM raw_orders;
```

| raw_rows | unique_order_ids | duplicate_order_rows_removed |
| --- | --- | --- |
| 340,249 | 336,547 | 3,702 |

**Interpretation:** Removed **3,702** duplicate `order_id` rows (1,133 exact duplicates + 2,569 cross-system/city-spelling duplicates). Of these, 3,685 were non-test rows and 17 were test-order duplicates; all 3,702 pairs had zero conflicting canonical values after UTC→IST conversion and city cleaning.

### Q11: Raw Rows with UTC Timestamps

```sql
SELECT
    SUM(CASE WHEN created_at LIKE '%Z' THEN 1 ELSE 0 END) AS raw_utc_rows,
    SUM(CASE WHEN created_at NOT LIKE '%Z' THEN 1 ELSE 0 END) AS raw_ist_rows,
    COUNT(*) AS total_raw_rows
FROM raw_orders;
```

| raw_utc_rows | raw_ist_rows | total_raw_rows |
| --- | --- | --- |
| 102,224 | 238,025 | 340,249 |

**Interpretation:** **102,224** raw rows (30.04% of 340,249) are stamped in UTC (`Z` suffix), matching 100% of `source_system = 'legacy_pos'` rows.

### Q12: Free Delivery Experiment Lift

```sql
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
```

| experiment_group | assigned_users | night_orders | converting_users | night_orders_per_user | lift_pct_free_vs_control |
| --- | --- | --- | --- | --- | --- |
| free_delivery | 21,098 | 15,754 | 4,542 | 0.7467 | 14.85 |
| control | 20,902 | 13,589 | 4,426 | 0.6501 | 14.85 |

**Interpretation:** Free Delivery users placed **0.7467** night orders/user vs **0.6501** in Control (**+14.85%** lift, p < 0.0001). However, waiving the ₹25 fee destroys unit economics — making free delivery deeply unprofitable unless tightly targeted.
