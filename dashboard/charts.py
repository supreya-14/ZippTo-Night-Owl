"""
dashboard/charts.py
Reusable Plotly visualizations for the ZippTo Night Owl Streamlit dashboard.
Color palette: Deep Navy (Day/Brand), Night Indigo/Amber (Night), Teal (Positive), Coral (Loss).
"""

import plotly.express as px
import plotly.graph_objects as go
import pandas as pd

NAVY = "#1E293B"
BLUE = "#2563EB"
AMBER = "#D97706"
INDIGO = "#4F46E5"
TEAL = "#0D9488"
CORAL = "#DC2626"
SLATE = "#64748B"

DAYPART_COLORS = {
    "Day (06:00–23:59)": BLUE,
    "Night (00:00–03:59)": AMBER,
}


def _style(fig, title: str, height: int = 380):
    fig.update_layout(
        title=dict(text=title, font=dict(size=15, color=NAVY)),
        height=height,
        margin=dict(l=40, r=24, t=52, b=40),
        template="plotly_white",
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
        font=dict(family="Inter, Segoe UI, sans-serif", size=12, color=NAVY),
    )
    return fig


def chart_weekly_trends(df: pd.DataFrame):
    wk = df.groupby(["week", "daypart"], as_index=False).agg(orders=("order_id", "count"), net_gmv=("net_gmv", "sum"))
    fig = px.bar(
        wk, x="week", y="orders", color="daypart",
        color_discrete_map=DAYPART_COLORS,
        barmode="stack",
        labels={"week": "Week (W9 = Launch)", "orders": "Delivered Orders", "daypart": "Daypart"},
    )
    fig.add_vline(x=8.5, line_dash="dash", line_color=CORAL, annotation_text="Night Launch (W9)")
    return _style(fig, "Weekly Delivered Orders — Day vs Night")


def chart_hourly_orders_and_cm(df: pd.DataFrame):
    hr = df.groupby("hour_ist", as_index=False).agg(
        orders=("order_id", "count"),
        cm_per_order=("contribution_margin", "mean"),
    )
    fig = go.Figure()
    bar_colors = [AMBER if h < 4 else BLUE for h in hr["hour_ist"]]
    fig.add_trace(go.Bar(
        x=hr["hour_ist"], y=hr["orders"],
        name="Delivered Orders",
        marker_color=bar_colors,
        opacity=0.88,
        yaxis="y1",
    ))
    fig.add_trace(go.Scatter(
        x=hr["hour_ist"], y=hr["cm_per_order"],
        name="CM / Order (₹)",
        mode="lines+markers",
        line=dict(color=CORAL, width=2.5),
        marker=dict(size=6),
        yaxis="y2",
    ))
    fig.update_layout(
        xaxis=dict(title="Hour of Day (IST)", tickmode="linear", dtick=1),
        yaxis=dict(title="Delivered Orders", showgrid=True),
        yaxis2=dict(title="Contribution Margin / Order (₹)", overlaying="y", side="right", zeroline=True, zerolinecolor=SLATE),
    )
    return _style(fig, "Hourly Order Volume vs Contribution Margin per Order (IST)")


def chart_city_profitability(df: pd.DataFrame):
    city_dp = df.groupby(["city", "daypart"], as_index=False).agg(
        orders=("order_id", "count"),
        cm_total=("contribution_margin", "sum"),
        net_gmv=("net_gmv", "sum"),
    )
    city_dp["cm_per_order"] = city_dp["cm_total"] / city_dp["orders"]
    fig = px.bar(
        city_dp, x="city", y="cm_per_order", color="daypart",
        barmode="group",
        color_discrete_map=DAYPART_COLORS,
        text_auto=".2f",
        labels={"city": "City", "cm_per_order": "CM / Order (₹)", "daypart": "Daypart"},
    )
    fig.add_hline(y=0, line_color=NAVY, line_width=1)
    fig.update_traces(textposition="outside")
    return _style(fig, "City-Wise Contribution Margin per Order — Night vs Day (₹)")


def chart_city_net_gmv(df: pd.DataFrame):
    city_gmv = df.groupby(["city", "daypart"], as_index=False)["net_gmv"].sum()
    city_order = df.groupby("city")["net_gmv"].sum().sort_values(ascending=False).index.tolist()
    fig = px.bar(
        city_gmv, x="city", y="net_gmv", color="daypart",
        color_discrete_map=DAYPART_COLORS,
        category_orders={"city": city_order},
        labels={"city": "City", "net_gmv": "Net GMV (₹)", "daypart": "Daypart"},
    )
    return _style(fig, "Net GMV by City (GMV minus Refunds, ₹)")


def chart_night_cm_waterfall(results: dict):
    q6 = results["q6_cm_per_order_since_launch"]
    n_ord = results["q3_night_share"]["night_orders"]
    vals = [
        q6["night_net_revenue"] / n_ord,
        -q6["night_rider_cost"] / n_ord,
        -q6["night_packaging_cost"] / n_ord,
        -q6["night_store_cost"] / n_ord,
        q6["night_cm_per_order"],
    ]
    labels = ["Net Revenue<br>(22% goods + fee)", "Rider Cost<br>(₹58/order)", "Packaging<br>(₹7/order)", "Store Fixed Cost<br>(₹2,300/store-night)", "Night CM<br>/ Order"]
    fig = go.Figure(go.Waterfall(
        orientation="v",
        measure=["relative", "relative", "relative", "relative", "total"],
        x=labels,
        y=vals,
        text=[f"₹{v:+.2f}" if i < 4 else f"₹{v:.2f}" for i, v in enumerate(vals)],
        textposition="outside",
        increasing=dict(marker=dict(color=TEAL)),
        decreasing=dict(marker=dict(color=CORAL)),
        totals=dict(marker=dict(color=INDIGO if vals[-1] >= 0 else CORAL)),
    ))
    fig.add_hline(y=0, line_color=NAVY, line_width=1)
    fig.update_yaxes(title="₹ per Night Order")
    return _style(fig, "Night Order Unit Economics Waterfall (₹ / Order, Since Launch)", height=400)


def chart_refund_ontime_comparison(df: pd.DataFrame):
    comp = df.groupby("daypart", as_index=False).agg(
        gmv=("gmv", "sum"),
        refunded_gmv=("refund_gmv_abs", "sum"),
        on_time_orders=("is_on_time", "sum"),
        orders=("order_id", "count"),
    )
    comp["Refund Rate (% GMV)"] = 100.0 * comp["refunded_gmv"] / comp["gmv"]
    comp["On-Time Delivery (%)"] = 100.0 * comp["on_time_orders"] / comp["orders"]
    melted = comp.melt(id_vars="daypart", value_vars=["On-Time Delivery (%)", "Refund Rate (% GMV)"], var_name="Metric", value_name="Pct")
    fig = px.bar(
        melted, x="Metric", y="Pct", color="daypart",
        barmode="group", text_auto=".2f",
        color_discrete_map=DAYPART_COLORS,
        labels={"Pct": "Percentage (%)"},
    )
    fig.update_traces(textposition="outside")
    return _style(fig, "Service Quality: On-Time % vs Refund Rate (% GMV)")


def chart_experiment_weekly_novelty(results: dict):
    wk = pd.DataFrame(results["experiment_details"]["weekly_novelty"])
    fig = go.Figure()
    fig.add_trace(go.Bar(
        x=wk["week"], y=wk["fd_per_user"], name="Free Delivery (orders/user)",
        marker_color=AMBER, yaxis="y1",
    ))
    fig.add_trace(go.Bar(
        x=wk["week"], y=wk["ct_per_user"], name="Control (orders/user)",
        marker_color=SLATE, yaxis="y1",
    ))
    fig.add_trace(go.Scatter(
        x=wk["week"], y=wk["lift_pct"], name="Lift (%)",
        mode="lines+markers+text",
        text=[f"{v:+.1f}%" for v in wk["lift_pct"]],
        textposition="top center",
        line=dict(color=TEAL, width=2.5),
        yaxis="y2",
    ))
    fig.update_layout(
        barmode="group",
        xaxis=dict(title="Week (Post-Launch)", tickmode="linear", dtick=1),
        yaxis=dict(title="Night Orders / Assigned User"),
        yaxis2=dict(title="Relative Lift (%)", overlaying="y", side="right", range=[0, max(wk["lift_pct"]) * 1.45]),
    )
    return _style(fig, "Experiment Weekly Novelty Effect (Weeks 9–16)")


def chart_experiment_city_lift(results: dict):
    c_df = pd.DataFrame(results["experiment_details"]["by_city"])
    fig = px.bar(
        c_df, x="city", y="lift_pct",
        color="lift_pct",
        color_continuous_scale=["#60A5FA", "#0D9488"],
        text_auto=".2f",
        labels={"city": "City", "lift_pct": "Night Orders/User Lift (%)"},
    )
    fig.update_traces(texttemplate="%{y:+.2f}%", textposition="outside")
    fig.update_coloraxes(showscale=False)
    return _style(fig, "Experiment Lift (%) by City — Free Delivery vs Control")


def chart_store_night_orders_dist(sn_df: pd.DataFrame):
    fig = px.box(
        sn_df, x="city", y="night_orders", color="city",
        points="outliers",
        labels={"city": "City", "night_orders": "Orders per Store-Night"},
    )
    fig.update_layout(showlegend=False)
    return _style(fig, "Store-Night Order Volume Distribution (16 Stores × 56 Nights)")
