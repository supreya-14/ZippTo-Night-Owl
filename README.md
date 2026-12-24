# ZippTo Night Owl — Data Analyst Challenge (v1.1)

End-to-end analytics, data quality audit, unit economics modeling, A/B experiment evaluation, SQL/Python verification, interactive Streamlit dashboard, and one-page CFO decision memo for **ZippTo Night Owl**.

## Project Structure

```text
ZippTo-Night-Owl/
├── data/
│   ├── raw/                  # Unmodified original dataset (9 files)
│   └── cleaned/              # Cleaned CSVs, zippto.db (SQLite), JSON audit & results
├── notebooks/
│   └── zippto_night_owl_walkthrough.ipynb
├── sql/
│   └── all_12_questions.sql  # Verified SQLite queries for Q1–Q12
├── src/
│   ├── 01_inspect_raw_data.py
│   ├── 01b_inspect_edge_cases.py
│   ├── 02_data_cleaning.py
│   ├── 03_business_questions_and_verify.py
│   └── 04_generate_cfo_pdf.py
├── dashboard/
│   ├── data_loader.py
│   └── charts.py
├── reports/
│   ├── data_quality_report.md     # M1
│   ├── unit_economics_report.md   # M2
│   ├── all_12_answers.md          # M3
│   ├── experiment_analysis.md     # M4
│   ├── CFO_One_Page_Memo.pdf      # M6
│   └── ai_judgment.md             # M7
├── app.py                    # M5: Interactive Streamlit Dashboard
├── requirements.txt
└── README.md
```

## Quick Start

```bash
pip install -r requirements.txt

# 1. Inspect raw data & edge cases
python src/01_inspect_raw_data.py
python src/01b_inspect_edge_cases.py

# 2. Clean data & build SQLite DB (never modifies data/raw/)
python src/02_data_cleaning.py

# 3. Execute all 12 SQL + Python checks & generate M2/M3/M4 reports
python src/03_business_questions_and_verify.py

# 4. Generate one-page CFO PDF memo (M6)
python src/04_generate_cfo_pdf.py

# 5. Launch interactive dashboard (M5)
streamlit run app.py
```

## Headline Results (Verified SQL == Python)

| # | Metric | Answer |
|---|---|---|
| 1 | Clean delivered orders (16 weeks) | **316,981** |
| 2 | Net GMV since launch (ranked) | 1. Bengaluru ₹32,123,771.74 · 2. Mumbai ₹29,164,027.49 · 3. Gurugram ₹17,017,372.66 · 4. Hyderabad ₹16,815,852.52 |
| 3 | Night order share since launch | **16.89%** (29,343 / 173,726) |
| 4 | Average Order Value (GMV) | Night **₹475.08** · Day **₹575.30** |
| 5 | On-time delivery % | Night **80.31%** · Day **66.58%** |
| 6 | Contribution margin / order | Night **₹-21.52** · Day **₹97.17** |
| 7 | Worst city (night CM / order) | **Hyderabad** (**₹-52.14** / order) |
| 8 | Night repeat rate (≥2 orders) | **85.72%** (7,687 / 8,968) |
| 9 | Refund rate (% GMV) | Night **2.72%** · Day **1.81%** |
| 10 | Duplicate order rows removed | **3,702** (1,133 exact + 2,569 cross-system/spelling) |
| 11 | Raw rows stamped in UTC | **102,224** (`source_system = 'legacy_pos'`) |
| 12 | Experiment (night orders/user & lift) | Free Delivery **0.7467** vs Control **0.6501** (**+14.85%** lift, p = 1.66e-10; decayed to **−0.03%** by Week 16) |

## Mandatory Deliverables Checklist

- **M1 — Data quality:** `reports/data_quality_report.md`, `src/02_data_cleaning.py`
- **M2 — Unit economics:** `reports/unit_economics_report.md`
- **M3 — All 12 questions (SQL + Python):** `sql/all_12_questions.sql`, `reports/all_12_answers.md`
- **M4 — Experiment analysis:** `reports/experiment_analysis.md`
- **M5 — Interactive dashboard:** `app.py`, `dashboard/`
- **M6 — One-page CFO memo:** `reports/CFO_One_Page_Memo.pdf`
- **M7 — AI judgment:** `reports/ai_judgment.md`
