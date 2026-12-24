# ZippTo Night Owl — Unit Economics Report (M2)

## Formula & Cost Basis (`cost_sheet.json` & `cost_rider_by_hour.csv`)
- **Net Revenue** = `22% × (GMV − Discount) + Delivery Fee`
- **Packaging Cost** = `₹7.00 / order`
- **Rider Cost** = `₹58/order` (00–03h), `₹42/order` (04–05h, 22–23h), `₹34/order` (06–21h)
- **Night Store Cost** = `₹2,300 / night-enabled store / night` (16 stores × 56 nights = 896 store-nights = **₹2,060,800.00**, including zero-order check: 0 found)
- **Contribution Margin** = `Net Revenue − Rider Cost − Packaging Cost − Night Store Cost`

## 1. Night vs Day Unit Economics (Since Launch, Weeks 9–16)
| daypart | orders | gmv | discount | delivery_fee | net_revenue | rider_cost | packaging_cost | night_store_cost | contribution_margin | cm_per_order | cm_refund_adj_per_order |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Day (06:00–23:59) | 144,383 | 83,063,651.18 | 1,693,106.82 | 2,165,745.00 | 20,067,264.76 | 5,026,270.00 | 1,010,681.00 | 0.00 | 14,030,313.76 | 97.17 | 94.88 |
| Night (00:00–03:59) | 29,343 | 13,940,154.26 | 318,078.94 | 339,725.00 | 3,336,581.57 | 1,701,894.00 | 205,401.00 | 2,060,800.00 | -631,513.43 | -21.52 | -24.36 |

## 2. City-Wise Night Unit Economics (Since Launch)
| city | night_orders | store_nights | gross_gmv | net_revenue | rider_cost | packaging_cost | night_store_cost | total_cm | cm_per_night_order |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Hyderabad | 5,061 | 224 | 2,420,228.80 | 580,268.83 | 293,538.00 | 35,427.00 | 515,200.00 | -263,896.17 | -52.14 |
| Gurugram | 5,239 | 224 | 2,469,618.56 | 590,355.05 | 303,862.00 | 36,673.00 | 515,200.00 | -265,379.95 | -50.65 |
| Mumbai | 8,973 | 224 | 4,243,680.65 | 1,014,023.42 | 520,434.00 | 62,811.00 | 515,200.00 | -84,421.58 | -9.4100 |
| Bengaluru | 10,070 | 224 | 4,806,626.25 | 1,151,934.28 | 584,060.00 | 70,490.00 | 515,200.00 | -17,815.72 | -1.7700 |

## 3. All Orders by City (Since Launch)
| city | orders | gmv | net_gmv | net_revenue | rider_cost | packaging_cost | night_store_cost | contribution_margin | cm_per_order | on_time_pct | refund_rate_gmv_pct |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Bengaluru | 58,749 | 32,768,928.70 | 32,123,771.74 | 7,908,524.64 | 2,278,802.00 | 411,243.00 | 515,200.00 | 4,703,279.64 | 80.06 | 68.82 | 1.9700 |
| Mumbai | 53,326 | 29,750,190.00 | 29,164,027.49 | 7,177,319.68 | 2,064,692.00 | 373,282.00 | 515,200.00 | 4,224,145.68 | 79.21 | 69.16 | 1.9700 |
| Gurugram | 31,009 | 17,351,666.92 | 17,017,372.66 | 4,183,615.17 | 1,200,930.00 | 217,063.00 | 515,200.00 | 2,250,422.17 | 72.57 | 68.52 | 1.9300 |
| Hyderabad | 30,642 | 17,133,019.82 | 16,815,852.52 | 4,134,386.83 | 1,183,740.00 | 214,494.00 | 515,200.00 | 2,220,952.83 | 72.48 | 69.00 | 1.8500 |

## 4. Hour Band Profitability (Since Launch)
| hour_band | orders | aov | net_revenue | rider_cost | packaging_cost | night_store_cost | contribution_margin | cm_per_order | on_time_pct | refund_rate_gmv_pct |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 00:00-03:59 (Night) | 29,343 | 475.08 | 3,336,581.57 | 1,701,894.00 | 205,401.00 | 2,060,800.00 | -631,513.43 | -21.52 | 80.31 | 2.7200 |
| 06:00-10:59 (Morning) | 21,782 | 573.79 | 3,020,386.07 | 740,588.00 | 152,474.00 | 0.00 | 2,127,324.07 | 97.66 | 66.46 | 1.9100 |
| 11:00-15:59 (Afternoon) | 39,267 | 578.00 | 5,480,430.48 | 1,335,078.00 | 274,869.00 | 0.00 | 3,870,483.48 | 98.57 | 67.12 | 1.8500 |
| 16:00-21:59 (Evening Peak) | 68,678 | 574.20 | 9,528,931.70 | 2,335,052.00 | 480,746.00 | 0.00 | 6,713,133.70 | 97.75 | 66.16 | 1.7500 |
| 22:00-23:59 (Late Evening) | 14,656 | 575.48 | 2,037,516.51 | 615,552.00 | 102,592.00 | 0.00 | 1,319,372.51 | 90.02 | 67.34 | 1.8500 |

## 5. Night Profitability by Experiment Arm (Critical CFO Finding)
| experiment_group | orders | aov | discount | delivery_fee | net_revenue | rider_cost | packaging_cost | night_store_cost | contribution_margin | cm_per_order |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| control | 13,589 | 474.54 | 149,115.64 | 339,725.00 | 1,725,602.99 | 788,162.00 | 95,123.00 | 955,309.47 | -112,991.48 | -8.3100 |
| free_delivery | 15,754 | 475.54 | 168,963.30 | 0.00 | 1,610,978.58 | 913,732.00 | 110,278.00 | 1,105,490.53 | -518,521.94 | -32.91 |

## 6. Break-Even Orders per Store-Night
- **Blended (mix of control & free delivery):** Variable CM = ₹48.71/order → **47.2 orders/store-night** needed to cover ₹2,300 fixed cost.
- **Control (₹25 delivery fee):** Variable CM = ₹61.99/order → **37.1 orders/store-night** needed to break even.
- **Free Delivery (₹0 delivery fee):** Variable CM = ₹37.26/order → **61.7 orders/store-night**.

## 7. All 16 Night Stores by CM/Order
| store_id | city | night_orders | orders_per_night | night_store_cost | total_cm | cm_per_order |
| --- | --- | --- | --- | --- | --- | --- |
| SHYD02 | Hyderabad | 1,240 | 22.14 | 128,800.00 | -67,020.58 | -54.05 |
| SHYD00 | Hyderabad | 1,260 | 22.50 | 128,800.00 | -67,813.49 | -53.82 |
| SGUR00 | Gurugram | 1,269 | 22.66 | 128,800.00 | -67,416.63 | -53.13 |
| SHYD01 | Hyderabad | 1,263 | 22.55 | 128,800.00 | -66,070.15 | -52.31 |
| SGUR01 | Gurugram | 1,340 | 23.93 | 128,800.00 | -67,436.82 | -50.33 |
| SGUR03 | Gurugram | 1,322 | 23.61 | 128,800.00 | -66,291.66 | -50.14 |
| SGUR02 | Gurugram | 1,308 | 23.36 | 128,800.00 | -64,234.84 | -49.11 |
| SHYD03 | Hyderabad | 1,298 | 23.18 | 128,800.00 | -62,991.95 | -48.53 |
| SMUM03 | Mumbai | 2,245 | 40.09 | 128,800.00 | -26,060.90 | -11.61 |
| SMUM00 | Mumbai | 2,169 | 38.73 | 128,800.00 | -21,832.70 | -10.07 |
| SMUM01 | Mumbai | 2,248 | 40.14 | 128,800.00 | -21,989.74 | -9.7800 |
| SMUM02 | Mumbai | 2,311 | 41.27 | 128,800.00 | -14,538.25 | -6.2900 |
| SBEN02 | Bengaluru | 2,494 | 44.54 | 128,800.00 | -6,855.60 | -2.7500 |
| SBEN00 | Bengaluru | 2,517 | 44.95 | 128,800.00 | -5,952.62 | -2.3600 |
| SBEN03 | Bengaluru | 2,471 | 44.12 | 128,800.00 | -5,644.12 | -2.2800 |
| SBEN01 | Bengaluru | 2,588 | 46.21 | 128,800.00 | 636.62 | 0.2500 |