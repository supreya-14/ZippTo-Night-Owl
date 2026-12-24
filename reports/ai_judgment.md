# ZippTo Night Owl — AI Judgment & Verification Log (M7)

## 1. Where AI Helped
- **Rapid exploratory auditing:** Generated `src/01_inspect_raw_data.py` and `src/01b_inspect_edge_cases.py` to scan all 340,249 raw order rows across dimensions, uncovering non-obvious traps quickly (cross-system duplicate pairs, exact +6-hour refund timestamp lag, `discount > gmv` isolated exclusively to `is_test = True` rows, and verifying 0 zero-order store-nights).
- **Dual-engine verification:** Authored both SQL (`sql/all_12_questions.sql` on SQLite) and independent Python/pandas logic (`src/03_business_questions_and_verify.py`) with automated assertions comparing every single one of the 12 business questions.
- **Statistical rigor & deliverables:** Implemented SRM chi-square testing, Welch's t-tests, two-proportion z-tests, weekly novelty linear trend testing, an interactive Streamlit/Plotly dashboard (`app.py`), and a ReportLab one-page CFO PDF memo (`src/04_generate_cfo_pdf.py`).

## 2. How AI-Generated Calculations Were Verified
1. **Conservation checks inside the cleaning pipeline (`src/02_data_cleaning.py`):**
   - Verified `340,249 = 3,702 (dups) + 900 (unique test) + 316,981 (delivered) + 8,661 (cancelled) + 10,005 (refunded)`.
   - Verified `0` conflicting canonical fields across all 3,702 duplicate `order_id` pairs after UTC→IST conversion and city normalization.
   - Verified `0` orphan refunds and `0` city mismatches against `stores.csv`.
   - Verified night store fixed cost conservation: `₹2,060,800.00` (from explicit 16 × 56 = 896 store-night grid) == `₹2,060,800.00` (allocated across 29,343 night orders).
2. **SQL vs Python cross-verification (`src/03_business_questions_and_verify.py`):**
   - Automated `assert` checks confirmed **100% match** between independent SQLite queries and pandas computations across all 12 questions (tolerance `< 0.02` for rounding).
3. **Code-to-data review before finalizing executive narrative:**
   - Every statistic placed into the CFO PDF memo and dashboard is loaded dynamically from `data/cleaned/analytics_results.json` — and every prose claim was checked directly against printed outputs before final generation.

## 3. Actual Verified Example Where AI Gave an Incorrect Statement (Caught & Corrected)
- **Where it happened:** While drafting `src/04_generate_cfo_pdf.py` (in parallel before the background script `src/03_business_questions_and_verify.py` finished printing the computed break-even numbers).
- **What the AI wrote incorrectly:** The draft executive summary and Risk #1 in `src/04_generate_cfo_pdf.py` claimed that free-delivery night orders run at **"negative variable margin before fixed store costs even apply"** and wrote a static fallback assumption blaming the ₹25 delivery fee waiver for pushing *variable* contribution margin below zero.
- **How the error was identified:** As soon as `src/03_business_questions_and_verify.py` completed and printed the verified unit economics from `cost_sheet.json` and `cost_rider_by_hour.csv`:
  - `Night Variable CM / order (Control, ₹25 fee)` = **+₹61.99** (`37.1` orders/store-night to break even)
  - `Night Variable CM / order (Free Delivery, ₹0 fee)` = **+₹37.26** (`61.7` orders/store-night to break even)
  - `Fixed night store cost allocation` ≈ **₹70.17/order** (free delivery arm) / **₹70.30/order** (control arm)
  - `Total CM / order (Free Delivery)` = `+₹37.26 − ₹70.17` = **−₹32.91/order**
- **Correction applied:** Fixed `src/04_generate_cfo_pdf.py` before generating the final PDF so it distinguishes **positive variable CM (+₹37.26/order)** from **negative total CM (−₹32.91/order after fixed store costs)**, and updated the chart/narrative to accurately show that Bengaluru (45.0 ord/store-night) and Mumbai (40.1 ord/store-night) *already clear* the 37.1-order Control break-even threshold!
- **Takeaway:** Never write executive narrative conclusions *before* reading the verified numerical output — even directionally plausible financial intuition ("free delivery = negative variable margin") can be subtly wrong and lead a CFO to the wrong store-closure decision.

## 4. Quantitative Verification of Naive Analysis Errors (Real Dataset Impact)
In addition to the prose error above, we directly measured how three common naive mistakes distort results on **this exact dataset**:

| Trap | Naive Approach | Wrong Result | Verified Correct Result | Error Magnitude |
|---|---|---:|---:|---|
| Duplicates (Q10) | `orders.drop_duplicates()` (exact row only) | 1,133 removed | **3,702 removed** | Misses **2,569** cross-system/spelling duplicates |
| Timezone (Q3) | Parse `created_at` hour without UTC→IST conversion | 23,837 night orders (**13.73%**) | **29,343 night orders (16.89%)** | Misclassifies **5,506** night orders (-3.16 pp!) |
| Refund Timestamp Lag (Q9) | Group refunds by refund row's `created_at_ist` (+6h lag) | Night **3.71%** / Day **1.66%** | Night **2.72%** / Day **1.81%** | Overstates Night refund rate by **+0.99 pp (+36% relative!)** |

*Note: Checking `refund_ts - orig_order_ts` proved every single refund row is stamped exactly +21,600 seconds (+6 hours) after its original order, shifting 4,303 refunds across Night/Day boundaries and 33 refunds across the launch date boundary.*
