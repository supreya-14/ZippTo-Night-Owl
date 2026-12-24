"""
app.py
ZippTo Night Owl — Interactive Executive Dashboard (Streamlit + Plotly)
Run with: streamlit run app.py
"""

from pathlib import Path
import sys
import pandas as pd
import streamlit as st

PROJECT_ROOT = Path(__file__).resolve().parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from dashboard.data_loader import (
    load_delivered_orders,
    load_store_nights,
    load_experiment_users,
    load_analytics_results,
    load_cleaning_audit,
)
from dashboard.charts import (
    chart_weekly_trends,
    chart_hourly_orders_and_cm,
    chart_city_profitability,
    chart_city_net_gmv,
    chart_night_cm_waterfall,
    chart_refund_ontime_comparison,
    chart_experiment_weekly_novelty,
    chart_experiment_city_lift,
    chart_store_night_orders_dist,
)

st.set_page_config(
    page_title="ZippTo Night Owl — Analytics Dashboard",
    page_icon="🦉",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Subtle professional styling
st.markdown(
    """
    <style>
    .block-container { padding-top: 1.5rem; padding-bottom: 2rem; }
    div[data-testid="metric-container"] {
        background-color: #F8FAFC;
        border: 1px solid #E2E8F0;
        border-radius: 10px;
        padding: 12px 16px;
    }
    .stTabs [data-baseweb="tab-list"] { gap: 8px; }
    .stTabs [data-baseweb="tab"] {
        background-color: #F1F5F9;
        border-radius: 8px 8px 0 0;
        padding: 8px 18px;
        font-weight: 600;
    }
    .stTabs [aria-selected="true"] {
        background-color: #1E293B !important;
        color: #FFFFFF !important;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# Load data
df_all = load_delivered_orders()
sn_df = load_store_nights()
exp_users = load_experiment_users()
results = load_analytics_results()
audit = load_cleaning_audit()

# ------------------------------------------------------------------
# Sidebar Filters
# ------------------------------------------------------------------
st.sidebar.markdown("## 🦉 ZippTo Night Owl")
st.sidebar.caption("Interactive Analytics Dashboard · v1.1")
st.sidebar.markdown("---")

all_cities = sorted(df_all["city"].unique().tolist())
sel_cities = st.sidebar.multiselect("City", options=all_cities, default=all_cities)

week_range = st.sidebar.slider(
    "Week Range (W9 = Night Launch)",
    min_value=1,
    max_value=16,
    value=(9, 16),
)

band_order = [
    "00:00-03:59 (Night)",
    "06:00-10:59 (Morning)",
    "11:00-15:59 (Afternoon)",
    "16:00-21:59 (Evening Peak)",
    "22:00-23:59 (Late Evening)",
]
avail_bands = [b for b in band_order if b in df_all["hour_band"].unique()]
sel_bands = st.sidebar.multiselect("Hour Band (IST)", options=avail_bands, default=avail_bands)

all_groups = sorted(df_all["experiment_group"].unique().tolist())
sel_groups = st.sidebar.multiselect("Experiment Group", options=all_groups, default=all_groups)

st.sidebar.markdown("---")
st.sidebar.info(
    "**Definitions**\n"
    "- Night: 00:00–03:59 IST\n"
    "- Since launch: Week 9–16 (≥ 28 Sep 2026 IST)\n"
    "- Cleaned delivered orders only\n"
    "- Fixed night store cost: ₹2,300/store-night"
)

# Apply filters
filtered = df_all[
    df_all["city"].isin(sel_cities)
    & df_all["week"].between(week_range[0], week_range[1])
    & df_all["hour_band"].isin(sel_bands)
    & df_all["experiment_group"].isin(sel_groups)
].copy()

# Header
st.title("🦉 ZippTo Night Owl — Executive Analytics Dashboard")
st.caption(
    f"Showing **{len(filtered):,}** delivered orders · Weeks **{week_range[0]}–{week_range[1]}** · "
    f"Cities: **{', '.join(sel_cities) if sel_cities else 'None'}** · "
    f"Experiment: **{', '.join(sel_groups) if sel_groups else 'None'}**"
)

if len(filtered) == 0:
    st.warning("No orders match the current filter selection. Please widen at least one filter in the sidebar.")
    st.stop()

# ------------------------------------------------------------------
# Top KPI Row (Dynamic with filters)
# ------------------------------------------------------------------
total_orders = len(filtered)
net_gmv = filtered["net_gmv"].sum()
gross_gmv = filtered["gmv"].sum()
aov = filtered["gmv"].mean()
total_cm = filtered["contribution_margin"].sum()
cm_per_order = total_cm / total_orders
night_pct = 100.0 * filtered["is_night"].mean()
refund_pct = 100.0 * filtered["refund_gmv_abs"].sum() / gross_gmv if gross_gmv > 0 else 0.0
cust_counts = filtered.groupby("customer_id").size()
repeat_pct = 100.0 * (cust_counts >= 2).mean() if len(cust_counts) > 0 else 0.0

k1, k2, k3, k4, k5, k6 = st.columns(6)
k1.metric("Delivered Orders", f"{total_orders:,}", f"{night_pct:.1f}% night")
k2.metric("Net GMV", f"₹{net_gmv/1e6:.2f}M", f"₹{net_gmv:,.0f}")
k3.metric("Avg Order Value", f"₹{aov:.2f}")
k4.metric("Contribution Margin", f"₹{total_cm/1e6:.2f}M", f"₹{cm_per_order:.2f} / order")
k5.metric("Refund Rate (% GMV)", f"{refund_pct:.2f}%")
k6.metric("Repeat Customer Rate", f"{repeat_pct:.2f}%")

st.markdown("---")

# ------------------------------------------------------------------
# Tabs
# ------------------------------------------------------------------
tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs([
    "📊 Overview & Trends",
    "💰 Unit Economics",
    "🧪 Experiment Analysis",
    "❓ All 12 Questions",
    "🧹 Data Quality (M1)",
    "🤖 AI Judgment (M7)",
])

# --- TAB 1: Overview & Trends ---
with tab1:
    c1, c2 = st.columns(2)
    with c1:
        st.plotly_chart(chart_weekly_trends(filtered), width="stretch")
    with c2:
        st.plotly_chart(chart_hourly_orders_and_cm(filtered), width="stretch")

    c3, c4 = st.columns(2)
    with c3:
        st.plotly_chart(chart_city_net_gmv(filtered), width="stretch")
    with c4:
        st.plotly_chart(chart_refund_ontime_comparison(filtered), width="stretch")

    st.subheader("Night vs Day Summary (Current Filter)")
    nd_tbl = filtered.groupby("daypart", as_index=False).agg(
        Orders=("order_id", "count"),
        Gross_GMV=("gmv", "sum"),
        Net_GMV=("net_gmv", "sum"),
        AOV=("gmv", "mean"),
        On_Time_Pct=("is_on_time", lambda s: 100.0 * s.mean()),
        Refund_GMV=("refund_gmv_abs", "sum"),
        Total_CM=("contribution_margin", "sum"),
    )
    nd_tbl["Refund_Rate_Pct"] = 100.0 * nd_tbl["Refund_GMV"] / nd_tbl["Gross_GMV"]
    nd_tbl["CM_Per_Order"] = nd_tbl["Total_CM"] / nd_tbl["Orders"]
    st.dataframe(
        nd_tbl[["daypart", "Orders", "Net_GMV", "AOV", "On_Time_Pct", "Refund_Rate_Pct", "Total_CM", "CM_Per_Order"]]
        .rename(columns={
            "daypart": "Daypart",
            "Net_GMV": "Net GMV (₹)",
            "AOV": "AOV (₹)",
            "On_Time_Pct": "On-Time (%)",
            "Refund_Rate_Pct": "Refund Rate (%)",
            "Total_CM": "Total CM (₹)",
            "CM_Per_Order": "CM / Order (₹)",
        })
        .style.format({
            "Orders": "{:,}",
            "Net GMV (₹)": "₹{:,.2f}",
            "AOV (₹)": "₹{:.2f}",
            "On-Time (%)": "{:.2f}%",
            "Refund Rate (%)": "{:.2f}%",
            "Total CM (₹)": "₹{:,.2f}",
            "CM / Order (₹)": "₹{:.2f}",
        }),
        width="stretch",
        hide_index=True,
    )

# --- TAB 2: Unit Economics ---
with tab2:
    st.markdown("#### Night vs Day Profitability & Cost Drivers (Since Launch Benchmarks)")
    col_w, col_c = st.columns(2)
    with col_w:
        st.plotly_chart(chart_night_cm_waterfall(results), width="stretch")
    with col_c:
        st.plotly_chart(chart_city_profitability(filtered), width="stretch")

    st.plotly_chart(chart_store_night_orders_dist(sn_df[sn_df["city"].isin(sel_cities)]), width="stretch")

    be = results["unit_economics"]["breakeven_orders_per_store_night"]
    b1, b2, b3 = st.columns(3)
    b1.metric("Break-Even (Blended)", f"{be['blended']:.1f} orders/store-night", f"Var CM: ₹{be['avg_var_cm_blended']:.2f}/ord")
    b2.metric("Break-Even (Control ₹25 Fee)", f"{be['control_fee_25']:.1f} orders/store-night", f"Var CM: ₹{be['avg_var_cm_control']:.2f}/ord")
    b3.metric("Break-Even (Free Delivery ₹0)", "N/A (Var CM < 0)" if be["avg_var_cm_free_delivery"] <= 0 else f"{be['free_delivery_fee_0']:.1f}", f"Var CM: ₹{be['avg_var_cm_free_delivery']:.2f}/ord")

    st.subheader("City-Wise Night Store Profitability (Since Launch, Verified)")
    q7_df = pd.DataFrame(results["q7_night_cm_by_city"])
    st.dataframe(
        q7_df[["city", "night_orders", "store_nights", "net_revenue", "rider_cost", "packaging_cost", "night_store_cost", "total_cm", "cm_per_night_order"]]
        .rename(columns={
            "city": "City", "night_orders": "Night Orders", "store_nights": "Store-Nights",
            "net_revenue": "Net Rev (₹)", "rider_cost": "Rider Cost (₹)", "packaging_cost": "Packaging (₹)",
            "night_store_cost": "Store Fixed (₹)", "total_cm": "Total CM (₹)", "cm_per_night_order": "CM / Night Order (₹)"
        })
        .style.format({
            "Night Orders": "{:,}", "Store-Nights": "{:,}", "Net Rev (₹)": "₹{:,.2f}",
            "Rider Cost (₹)": "₹{:,.2f}", "Packaging (₹)": "₹{:,.2f}", "Store Fixed (₹)": "₹{:,.2f}",
            "Total CM (₹)": "₹{:,.2f}", "CM / Night Order (₹)": "₹{:.2f}",
        }),
        width="stretch",
        hide_index=True,
    )

# --- TAB 3: Experiment Analysis ---
with tab3:
    exp_d = results["experiment_details"]
    q12 = results["q12_experiment"]
    e1, e2, e3, e4 = st.columns(4)
    e1.metric("Free Delivery Orders/User", f"{q12['free_delivery_per_user']:.4f}", f"{q12['free_delivery_night_orders']:,} orders / {q12['free_delivery_users']:,} users")
    e2.metric("Control Orders/User", f"{q12['control_per_user']:.4f}", f"{q12['control_night_orders']:,} orders / {q12['control_users']:,} users")
    e3.metric("Relative Lift", f"+{q12['lift_pct']:.2f}%", f"p = {exp_d['primary_night_orders_per_user']['p_value']:.2e}")
    e4.metric("SRM Check (p-value)", f"{exp_d['srm_p_value']:.4f}", "PASS (balanced)" if exp_d["srm_p_value"] >= 0.05 else "FAIL")

    ec1, ec2 = st.columns(2)
    with ec1:
        st.plotly_chart(chart_experiment_weekly_novelty(results), width="stretch")
    with ec2:
        st.plotly_chart(chart_experiment_city_lift(results), width="stretch")

    st.subheader("Full Statistical Scorecard (Free Delivery vs Control)")
    rows = [
        ("Night Orders / Assigned User", f"{exp_d['primary_night_orders_per_user']['mean_treat']:.4f}", f"{exp_d['primary_night_orders_per_user']['mean_ctrl']:.4f}", f"{exp_d['primary_night_orders_per_user']['rel_lift_pct']:+.2f}%", f"{exp_d['primary_night_orders_per_user']['p_value']:.2e}"),
        ("Night Conversion Rate (≥1 order)", f"{100*exp_d['conversion_rate']['p_treat']:.2f}%", f"{100*exp_d['conversion_rate']['p_ctrl']:.2f}%", f"{exp_d['conversion_rate']['rel_lift_pct']:+.2f}%", f"{exp_d['conversion_rate']['p_value']:.2e}"),
        ("Repeat Rate (among buyers)", f"{100*exp_d['repeat_among_buyers']['p_treat']:.2f}%", f"{100*exp_d['repeat_among_buyers']['p_ctrl']:.2f}%", f"{exp_d['repeat_among_buyers']['rel_lift_pct']:+.2f}%", f"{exp_d['repeat_among_buyers']['p_value']:.2e}"),
        ("Night Orders / Buyer", f"{exp_d['frequency_among_buyers']['mean_treat']:.4f}", f"{exp_d['frequency_among_buyers']['mean_ctrl']:.4f}", f"{exp_d['frequency_among_buyers']['rel_lift_pct']:+.2f}%", f"{exp_d['frequency_among_buyers']['p_value']:.4f}"),
        ("Night AOV (GMV)", f"₹{exp_d['night_aov']['mean_treat']:.2f}", f"₹{exp_d['night_aov']['mean_ctrl']:.2f}", f"{exp_d['night_aov']['rel_lift_pct']:+.2f}%", f"{exp_d['night_aov']['p_value']:.4f}"),
        ("Night Variable CM / User", f"₹{exp_d['night_var_cm_per_user']['mean_treat']:.2f}", f"₹{exp_d['night_var_cm_per_user']['mean_ctrl']:.2f}", "N/A", f"{exp_d['night_var_cm_per_user']['p_value']:.2e}"),
        ("Day Orders / User (Cannibalization)", f"{exp_d['day_post_orders_per_user']['mean_treat']:.4f}", f"{exp_d['day_post_orders_per_user']['mean_ctrl']:.4f}", f"{exp_d['day_post_orders_per_user']['rel_lift_pct']:+.2f}%", f"{exp_d['day_post_orders_per_user']['p_value']:.4f}"),
    ]
    st.dataframe(pd.DataFrame(rows, columns=["Metric", "Free Delivery", "Control", "Lift", "p-value"]), width="stretch", hide_index=True)

# --- TAB 4: All 12 Questions ---
with tab4:
    md_path = PROJECT_ROOT / "reports" / "all_12_answers.md"
    if md_path.exists():
        st.markdown(md_path.read_text(encoding="utf-8"))
    else:
        st.warning("Run src/03_business_questions_and_verify.py first to generate all_12_answers.md.")

# --- TAB 5: Data Quality ---
with tab5:
    dq_path = PROJECT_ROOT / "reports" / "data_quality_report.md"
    if dq_path.exists():
        st.markdown(dq_path.read_text(encoding="utf-8"))
    else:
        st.warning("Run src/02_data_cleaning.py first to generate data_quality_report.md.")

# --- TAB 6: AI Judgment ---
with tab6:
    ai_path = PROJECT_ROOT / "reports" / "ai_judgment.md"
    if ai_path.exists():
        st.markdown(ai_path.read_text(encoding="utf-8"))
    else:
        st.info("AI Judgment report will be generated in reports/ai_judgment.md.")
