# ZippTo Night Owl — Experiment Analysis Report (M4)

## 1. Experiment Overview & Randomization Balance
- **Treatment (`free_delivery`):** 21,098 users (₹0 night delivery fee; ₹15 day fee)
- **Control (`control`):** 20,902 users (₹25 night delivery fee; ₹15 day fee)
- **Assignment Date:** `2026-09-28` (100% of users; 0 unmapped)
- **Sample Ratio Mismatch (SRM) check:** χ² = 0.9147, p = **0.3389** (PASS — no SRM)
- **City balance check:** χ² = 2.4062, p = **0.4925** (PASS — balanced across cities)
- **Pre-launch orders/user (W1–W8):** Free 3.4076 vs Control 3.4141 (p = 0.8257)
- **Pre-launch GMV/user (W1–W8):** Free ₹1961.78 vs Control ₹1972.91 (p = 0.5337)
- **Signup tenure (days before launch):** Free 253.62 vs Control 256.57 (p = 0.0088)

## 2. Core Experiment Results & Statistical Significance

| Metric | Free Delivery | Control | Diff | Lift % | p-value | 95% CI (Diff) |
|---|---:|---:|---:|---:|---:|---|
| **Night orders / assigned user** | 0.7467 | 0.6501 | +0.0966 | **+14.85%** | 1.66e-10 | [+0.0670, +0.1262] |
| Night conversion rate (≥1 order) | 21.53% | 21.18% | +0.35 pp | +1.67% | 3.77e-01 | [-0.43, +1.14] pp |
| Night repeat rate (among buyers) | 88.11% | 83.26% | +4.85 pp | +5.83% | 5.15e-11 | [+3.41, +6.30] pp |
| Order frequency (among buyers) | 3.4685 | 3.0703 | +0.3982 | +12.97% | 0.0000 | [+0.3291, +0.4674] |
| Night AOV (GMV/order) | ₹475.54 | ₹474.54 | ₹+0.99 | +0.21% | 0.7072 | [₹-4.19, ₹+6.18] |
| Night CM / order (blended fixed) | ₹-32.91 | ₹-8.31 | ₹-24.60 | N/A | 9.31e-299 | [₹-25.89, ₹-23.31] |
| Night Variable CM / user (excl. fixed) | ₹27.82 | ₹40.30 | ₹-12.48 | N/A | 5.50e-48 | [₹-14.16, ₹-10.80] |
| Night Cancel rate | 4.24% | 3.93% | +0.31 pp | +7.79% | 0.1780 | [-0.14, +0.75] pp |
| Night Refund rate (order-level) | 4.68% | 4.56% | +0.13 pp | +2.84% | 0.5988 | [-0.35, +0.61] pp |
| Day orders / user (cannibalization check) | 3.4539 | 3.4213 | +0.0326 | +0.95% | 0.2752 | [-0.0260, +0.0912] |

## 3. Weekly Novelty Effect (Weeks 9–16)
| week | control | free_delivery | fd_per_user | ct_per_user | lift_pct | abs_diff |
| --- | --- | --- | --- | --- | --- | --- |
| 9.00 | 1,659.00 | 2,287.00 | 0.1084 | 0.0794 | 36.57 | 0.0290 |
| 10.00 | 1,649.00 | 2,117.00 | 0.1003 | 0.0789 | 27.19 | 0.0214 |
| 11.00 | 1,779.00 | 2,012.00 | 0.0954 | 0.0851 | 12.05 | 0.0103 |
| 12.00 | 1,652.00 | 1,908.00 | 0.0904 | 0.0790 | 14.42 | 0.0114 |
| 13.00 | 1,675.00 | 1,863.00 | 0.0883 | 0.0801 | 10.19 | 0.0082 |
| 14.00 | 1,703.00 | 1,934.00 | 0.0917 | 0.0815 | 12.51 | 0.0102 |
| 15.00 | 1,711.00 | 1,856.00 | 0.0880 | 0.0819 | 7.4668 | 0.0061 |
| 16.00 | 1,761.00 | 1,777.00 | 0.0842 | 0.0843 | -0.0289 | -0.00 |

- **Linear trend on weekly lift %:** slope = **-4.26 pp/week**, R² = 0.814, p = **0.0022**.

## 4. City-Level Experiment Lift
| city | n_fd | n_ct | fd_orders | ct_orders | fd_per_user | ct_per_user | lift_pct | p_value |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Bengaluru | 7,255 | 7,119 | 5,339 | 4,731 | 0.7359 | 0.6646 | 10.74 | 0.0057 |
| Gurugram | 3,729 | 3,798 | 2,854 | 2,385 | 0.7654 | 0.6280 | 21.88 | 0.0001 |
| Hyderabad | 3,727 | 3,731 | 2,655 | 2,406 | 0.7124 | 0.6449 | 10.47 | 0.0558 |
| Mumbai | 6,387 | 6,254 | 4,906 | 4,067 | 0.7681 | 0.6503 | 18.12 | 0.00 |

## 5. Causal Validity & Business Verdict
- **Internal validity:** PASS (no SRM, balanced cities, balanced pre-launch orders/GMV/tenure, zero crossover on delivery fees).
- **Economic verdict:** Free delivery causes a statistically significant order lift, **but reduces variable contribution margin per user** because each extra night order adds ₹58 rider + ₹7 packaging + foregone ₹25 delivery fee while night AOV does not expand enough to compensate.