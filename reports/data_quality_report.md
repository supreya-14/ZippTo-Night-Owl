# ZippTo Night Owl — Data Quality & Cleaning Report (M1)

## 1. Executive Summary

| Stage | Row Count | Notes |
|---|---:|---|
| Raw `orders.csv` | 340,249 | Unmodified source file (16 weeks, 2026-08-03 to 2026-11-22 IST order dates) |
| After deduplication by `order_id` | 336,547 | Removed **3,702** duplicate rows (incl. 17 test dupes) |
| After removing QA test orders (`is_test = True`) | 335,647 | Removed **900** unique test orders (917 raw rows) |
| Clean `DELIVERED` orders (all 16 weeks) | **316,981** | Primary analysis base |
| Clean `REFUNDED` rows (negative GMV, `-R`) | 10,005 | Linked via `base_order_id` to delivered orders (100% matched) |
| Clean `CANCELLED` orders | 8,661 | Excluded from delivered analysis, retained for audit |
| Clean `DELIVERED` since launch (Week 9–16) | 173,726 | Day: 144,383 / Night: 29,343 |

## 2. Dimension & Reference Tables Audit

| File | Rows | Nulls | Exact Duplicates | Primary Key Check |
|---|---:|---:|---:|---|
| `customers.csv` | 42,000 | 0 | 0 | 42,000 unique `customer_id` |
| `stores.csv` | 28 | 0 | 0 | 28 unique `store_id` (16 `night_enabled = True`, 4/city) |
| `riders.csv` | 240 | 0 | 0 | 240 unique `rider_id` (60/city) |
| `experiment_assignment.csv` | 42,000 | 0 | 0 | 100% 1:1 match with `customers.csv` (`assigned_at = 2026-09-28`) |
| `cost_rider_by_hour.csv` | 24 | 0 | 0 | Complete coverage for hours 0–23 |
| `cost_sheet.json` | 1 object | 0 | N/A | 22% gross margin, ₹7 packaging, ₹2,300/store-night |

## 3. Detailed Data Quality Issues & Corrections

| # | Issue | Affected Rows | Impact if Unfixed | Correction Applied |
|---|---|---:|---|---|
| 1 | **Duplicate `order_id` rows** (cross-system & spelling dupes) | 3,702 (1,133 exact + 2,569 cross-system/spelling) | Naive `drop_duplicates()` misses 2,569 duplicates, inflating orders, GMV & costs | Canonicalized timestamps & city first, verified 0 conflicting fields, deduplicated by `order_id` (preferring `app`) |
| 2 | **Mixed UTC & IST timestamps** (`legacy_pos` ends with `Z`) | 102,224 UTC / 238,025 IST | Misclassifies night (00:00–04:00 IST) vs day orders & wrong rider hourly cost | Parsed `Z` rows as UTC and converted to `Asia/Kolkata` (+05:30 IST); `app` rows parsed directly as IST |
| 3 | **City spelling, casing & whitespace inconsistencies** | 102,359 rows (9 non-canonical variants of 4 cities) | Splits single cities into multiple rows in rankings & P&Ls | Trimmed, lowercased, mapped aliases (`Bangalore`/`BLR`→Bengaluru, `Bombay`→Mumbai, `Gurgaon`→Gurugram, `Hyd`→Hyderabad); verified 100% match with `stores.csv` |
| 4 | **QA test orders** (`is_test = True`, `customer_id = C_TEST_QA`, `order_id = T*`, `gmv = ₹1`) | 917 raw (900 unique) | Distorts GMV, AOV, and causes all 171 `discount > gmv` anomalies | Excluded all `is_test = True` rows after deduplication (0 test refunds exist) |
| 5 | **Refund timestamp lag (+6 hours)** | 10,005 unique refunds (4,303 night/day mismatches; 33 launch-cutoff mismatches) | Grouping refunds by refund timestamp corrupts night/day refund rates & post-launch GMV | Stripped `-R` suffix to create `base_order_id` and linked 100% of refunds to original order's date, hour, night flag & launch flag |
| 6 | **Missing values** (`promo_code`, `delivered_minutes`) | `promo_code`: 280,899; `delivered_minutes`: 18,921 | Nulls in promo cause group-by drops; cancelled/refunded rows naturally lack delivery time | Filled `promo_code` nulls with `'NONE'`; verified **0** missing `delivered_minutes` on `DELIVERED` rows |
| 7 | **Zero-order store-nights check** | 896 store-nights (16 stores × 56 nights) | Omitting zero-order nights understates fixed night store cost (₹2,300/store-night) | Built explicit Cartesian grid of 16 × 56 = 896 store-nights; verified 0 zero-order store-nights in this dataset (min 10 orders/store-night) |

## 4. Duplicate Breakdown Details

- **By status**: `DELIVERED`: 3,477, `REFUNDED`: 123, `CANCELLED`: 102
- **By `is_test`**: `False`: 3,685, `True`: 17
- **By `source_system` of duplicate copy**: `app`: 2,615, `legacy_pos`: 1,087
- **Conflicting canonical fields after UTC→IST & city normalization**: **0** (100% true duplicates!)

## 5. Raw City Value Counts

| Raw City String | Raw Rows | Canonical City |
|---|---:|---|
| `'Bengaluru'` | 80,300 | Bengaluru |
| `'Mumbai'` | 72,839 | Mumbai |
| `'Gurugram'` | 42,640 | Gurugram |
| `'Hyderabad'` | 42,111 | Hyderabad |
| `'Bombay'` | 15,687 | Mumbai |
| `'mumbai'` | 15,577 | Mumbai |
| `'bengaluru '` | 11,624 | Bengaluru |
| `'Bangalore'` | 11,578 | Bengaluru |
| `'BLR'` | 11,501 | Bengaluru |
| `'Gurgaon'` | 9,228 | Gurugram |
| `'gurugram'` | 9,088 | Gurugram |
| `'hyderabad '` | 9,041 | Hyderabad |
| `'Hyd'` | 9,035 | Hyderabad |

## 6. Post-Cleaning Validation Checks

- Order ID format (`^O\d+(-R)?$`): **0** invalid rows remaining.
- Referential integrity: **0** orphan `customer_id`, `store_id`, `rider_id`, or `refund` rows.
- `city` vs `stores.csv` city: **100%** exact match.
- `discount > gmv` on non-refund orders: **0** rows remaining (all 171 raw occurrences were QA test orders).
- Night orders at non-night-enabled stores: **0** rows.
- Night orders before launch (Weeks 1–8): **0** rows.
- Store-night fixed cost conservation: ₹2,060,800.00 (grid) == ₹2,060,800.00 (allocated to orders).
