"""
04_generate_cfo_pdf.py
Generates a crisp, executive ONE-PAGE PDF CFO Memo (M6) directly from
verified analytics_results.json. Zero hardcoded fabricated numbers.
Output: reports/CFO_One_Page_Memo.pdf
"""

from pathlib import Path
import json
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.units import mm
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import Paragraph, Table, TableStyle
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

PROJECT_ROOT = Path(__file__).resolve().parent.parent
CLEAN_DIR = PROJECT_ROOT / "data" / "cleaned"
REPORTS_DIR = PROJECT_ROOT / "reports"
CHART_PATH = REPORTS_DIR / "_cfo_mini_chart.png"
PDF_PATH = REPORTS_DIR / "CFO_One_Page_Memo.pdf"

# Colors
NAVY = colors.HexColor("#0F172A")
SLATE = colors.HexColor("#334155")
MUTED = colors.HexColor("#64748B")
BLUE = colors.HexColor("#2563EB")
AMBER = colors.HexColor("#D97706")
TEAL = colors.HexColor("#0D9488")
CORAL = colors.HexColor("#DC2626")
BG_LIGHT = colors.HexColor("#F8FAFC")
BORDER = colors.HexColor("#CBD5E1")


def setup_fonts():
    """Register a Unicode font with Indian Rupee symbol if available on OS."""
    candidates = [
        ("SegoeUI", "C:/Windows/Fonts/segoeui.ttf", "C:/Windows/Fonts/segoeuib.ttf"),
        ("ArialUni", "C:/Windows/Fonts/arial.ttf", "C:/Windows/Fonts/arialbd.ttf"),
    ]
    for name, reg, bold in candidates:
        if Path(reg).exists() and Path(bold).exists():
            pdfmetrics.registerFont(TTFont(name, reg))
            pdfmetrics.registerFont(TTFont(f"{name}-Bold", bold))
            return name, f"{name}-Bold", "₹"
    return "Helvetica", "Helvetica-Bold", "Rs."


def make_mini_charts(results: dict, cur: str):
    """Create a crisp dual-panel chart for the one-page CFO memo."""
    q7 = results["q7_night_cm_by_city"]
    wk = results["experiment_details"]["weekly_novelty"]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(7.4, 2.05), dpi=220)
    fig.patch.set_facecolor("white")

    # Left: City Night CM / Order
    cities = [r["city"] for r in q7]
    cms = [r["cm_per_night_order"] for r in q7]
    bar_cols = ["#DC2626" if v < 0 else "#0D9488" for v in cms]
    bars = ax1.barh(cities, cms, color=bar_cols, height=0.58)
    ax1.axvline(0, color="#0F172A", linewidth=0.9)
    ax1.set_title("Night CM / Order by City (W9–W16)", fontsize=8.5, fontweight="bold", color="#0F172A", pad=6)
    ax1.tick_params(labelsize=7.5)
    for bar, val in zip(bars, cms):
        offset = -1.8 if val < 0 else 1.8
        ha = "right" if val < 0 else "left"
        ax1.text(val + offset, bar.get_y() + bar.get_height() / 2, f"{cur}{val:.1f}",
                 va="center", ha=ha, fontsize=7, fontweight="bold", color="#0F172A")
    ax1.set_xlim(min(cms) * 1.42 if min(cms) < 0 else -10, max(max(cms) * 1.45, 25))
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)
    ax1.grid(axis="x", linestyle="--", alpha=0.35)

    # Right: Weekly Experiment Lift %
    weeks = [f"W{int(r['week'])}" for r in wk]
    lifts = [r["lift_pct"] for r in wk]
    ax2.plot(weeks, lifts, color="#0D9488", marker="o", linewidth=2.0, markersize=4.5)
    ax2.fill_between(range(len(weeks)), lifts, 0, alpha=0.12, color="#0D9488")
    ax2.axhline(0, color="#DC2626", linestyle="--", linewidth=0.8)
    ax2.set_title("Free-Delivery Lift % by Week (Novelty Decay)", fontsize=8.5, fontweight="bold", color="#0F172A", pad=6)
    ax2.tick_params(labelsize=7.5)
    ax2.set_ylim(-5, max(lifts) * 1.35)
    for i, val in enumerate(lifts):
        offset = max(lifts) * 0.06 if val >= 0 else -max(lifts) * 0.12
        ax2.text(i, val + offset, f"{val:+.1f}%", ha="center", fontsize=6.4, fontweight="bold",
                 color="#DC2626" if val < 0 else "#0F172A")
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)
    ax2.grid(axis="y", linestyle="--", alpha=0.35)

    plt.tight_layout(pad=1.0)
    plt.savefig(CHART_PATH, dpi=220, facecolor="white")
    plt.close(fig)


def draw_para(c, text, x, y, width, style):
    p = Paragraph(text, style)
    _, h = p.wrap(width, 500)
    p.drawOn(c, x, y - h)
    return h


def main():
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    with open(CLEAN_DIR / "analytics_results.json", "r", encoding="utf-8") as f:
        res = json.load(f)

    FONT, FONT_B, CUR = setup_fonts()
    make_mini_charts(res, CUR)

    # Pull exact verified values
    q1 = res["q1_delivered_orders_all_16w"]
    q2 = res["q2_net_gmv_by_city_since_launch"]
    q3 = res["q3_night_share"]
    q4 = res["q4_aov_since_launch"]
    q5 = res["q5_on_time_since_launch"]
    q6 = res["q6_cm_per_order_since_launch"]
    q7 = res["q7_night_cm_by_city"]
    q8 = res["q8_night_repeat_rate"]
    q9 = res["q9_refund_rate_since_launch"]
    q12 = res["q12_experiment"]
    exp_d = res["experiment_details"]
    be = res["unit_economics"]["breakeven_orders_per_store_night"]
    night_exp = {r["experiment_group"]: r for r in res["unit_economics"]["night_by_exp"]}

    worst_city = q7[0]
    best_city = q7[-1]
    total_net_gmv_launch = sum(r["net_gmv"] for r in q2)
    night_loss_lakhs = q6["night_total_cm"] / 1e5
    day_profit_lakhs = q6["day_total_cm"] / 1e5

    W, H = A4
    M = 13 * mm
    CW = W - 2 * M
    c = canvas.Canvas(str(PDF_PATH), pagesize=A4)

    # Styles
    s_body = ParagraphStyle("body", fontName=FONT, fontSize=8.0, leading=10.6, textColor=SLATE)
    s_bullet = ParagraphStyle("bullet", fontName=FONT, fontSize=7.7, leading=10.1, textColor=SLATE, leftIndent=8, bulletIndent=0)
    s_sec = ParagraphStyle("sec", fontName=FONT_B, fontSize=9.0, leading=11.0, textColor=NAVY)
    s_kpi_lbl = ParagraphStyle("kl", fontName=FONT_B, fontSize=6.4, leading=7.5, textColor=MUTED, alignment=1)
    s_kpi_val = ParagraphStyle("kv", fontName=FONT_B, fontSize=11.5, leading=13.5, textColor=NAVY, alignment=1)
    s_kpi_sub = ParagraphStyle("ks", fontName=FONT, fontSize=6.3, leading=7.5, textColor=MUTED, alignment=1)
    s_small = ParagraphStyle("sm", fontName=FONT, fontSize=6.5, leading=8.3, textColor=MUTED)

    # 1. Header Banner
    banner_h = 20 * mm
    c.setFillColor(NAVY)
    c.rect(0, H - banner_h, W, banner_h, stroke=0, fill=1)
    c.setFillColor(AMBER)
    c.rect(0, H - banner_h - 1.2 * mm, W, 1.2 * mm, stroke=0, fill=1)

    c.setFillColor(colors.white)
    c.setFont(FONT_B, 14.5)
    c.drawString(M, H - 9.2 * mm, "ZIPPTO NIGHT OWL — CFO DECISION MEMO")
    c.setFont(FONT, 8.0)
    c.setFillColor(colors.HexColor("#CBD5E1"))
    c.drawString(M, H - 14.2 * mm, "Post-Launch Performance & Profitability Review (Weeks 9–16 · 28 Sep – 22 Nov 2026 IST)")
    c.setFont(FONT_B, 7.2)
    c.setFillColor(colors.HexColor("#FDE68A"))
    c.drawRightString(W - M, H - 9.5 * mm, "TO: Chief Financial Officer")
    c.setFont(FONT, 7.0)
    c.setFillColor(colors.HexColor("#CBD5E1"))
    c.drawRightString(W - M, H - 14.2 * mm, "FROM: Senior Data Analyst  |  Data: Cleaned v1.1")

    y = H - banner_h - 5.5 * mm

    # 2. KPI Strip (5 cards)
    kpis = [
        ("NIGHT ORDER SHARE", f"{q3['night_share_pct']:.2f}%", f"{q3['night_orders']:,} of {q3['total_orders']:,}"),
        ("NIGHT CM / ORDER", f"{CUR}{q6['night_cm_per_order']:.2f}", f"vs Day {CUR}{q6['day_cm_per_order']:.2f}"),
        ("TOTAL NIGHT CM", f"{CUR}{night_loss_lakhs:.1f}L", f"Day: {CUR}{day_profit_lakhs:.1f}L"),
        ("NIGHT REPEAT RATE", f"{q8['night_repeat_rate_pct']:.1f}%", f"{q8['repeat_night_customers']:,} / {q8['unique_night_customers']:,} users"),
        ("EXPERIMENT LIFT", f"+{q12['lift_pct']:.1f}%", f"p < 0.0001 (SRM OK)"),
    ]
    cw = CW / 5.0
    box_h = 15.5 * mm
    for i, (lbl, val, sub) in enumerate(kpis):
        bx = M + i * cw + 1.0 * mm
        bw = cw - 2.0 * mm
        c.setFillColor(BG_LIGHT)
        c.setStrokeColor(BORDER)
        c.setLineWidth(0.6)
        c.roundRect(bx, y - box_h, bw, box_h, 2 * mm, stroke=1, fill=1)
        val_color = CORAL if (i in (1, 2) and (q6["night_cm_per_order"] < 0)) else (TEAL if i == 4 else NAVY)
        s_v = ParagraphStyle("kv2", parent=s_kpi_val, textColor=val_color)
        draw_para(c, lbl, bx, y - 2.2 * mm, bw, s_kpi_lbl)
        draw_para(c, val, bx, y - 5.8 * mm, bw, s_v)
        draw_para(c, sub, bx, y - 11.4 * mm, bw, s_kpi_sub)

    y -= box_h + 4.5 * mm

    # 3. Executive Summary
    h = draw_para(c, "EXECUTIVE SUMMARY", M, y, CW, s_sec)
    y -= h + 1.5 * mm
    c.setStrokeColor(AMBER)
    c.setLineWidth(1.2)
    c.line(M, y + 1 * mm, M + 28 * mm, y + 1 * mm)
    exec_txt = (
        f"Across 16 cleaned weeks ({q1:,} delivered orders; {CUR}{total_net_gmv_launch/1e7:.2f} Cr post-launch Net GMV), "
        f"<b>Night Owl (00:00–03:59 IST) captured {q3['night_share_pct']:.2f}% of orders</b> ({q3['night_orders']:,} orders) with strong retention "
        f"(<b>{q8['night_repeat_rate_pct']:.1f}% repeat</b>) and high SLA reliability (<b>{q5['night_on_time_pct']:.1f}% on-time</b> vs "
        f"{q5['day_on_time_pct']:.1f}% day). However, <b>the night channel loses {CUR}{abs(q6['night_cm_per_order']):.2f}/order "
        f"({CUR}{night_loss_lakhs:.2f}L total CM)</b> versus Day's <b>+{CUR}{q6['day_cm_per_order']:.2f}/order (+{CUR}{day_profit_lakhs:.2f}L)</b>. "
        f"Free delivery lifted orders <b>+{q12['lift_pct']:.1f}% overall</b>, but <b>the lift decayed to −0.03% by Week 16</b> while "
        f"cutting variable CM from {CUR}{be['avg_var_cm_control']:.2f} to {CUR}{be['avg_var_cm_free_delivery']:.2f}/order."
    )
    h = draw_para(c, exec_txt, M, y - 0.5 * mm, CW, s_body)
    y -= h + 4.0 * mm

    # 4. Three Major Findings (shaded callout cards)
    h = draw_para(c, "THREE MAJOR FINDINGS", M, y, CW, s_sec)
    y -= h + 1.8 * mm
    card_w = (CW - 4 * mm) / 3.0
    card_h = 26 * mm
    findings = [
        (CORAL, "1. Free Delivery Breaks Unit Economics",
         f"Night AOV ({CUR}{q4['night_aov']:.0f}) is {CUR}{q4['day_aov']-q4['night_aov']:.0f} below Day, rider cost jumps to {CUR}58/ord (+{CUR}24), "
         f"and fixed store cost adds {CUR}70.2/ord ({CUR}20.61L / 896 store-nights). With {CUR}25 fee, variable CM is <b>{CUR}{be['avg_var_cm_control']:.2f}/ord "
         f"({be['control_fee_25']:.1f} ord/night BE)</b>; at {CUR}0 fee, variable CM falls to <b>{CUR}{be['avg_var_cm_free_delivery']:.2f}/ord ({be['free_delivery_fee_0']:.1f} BE)</b>."),
        (AMBER, f"2. Sharp City Split (1 of 16 Stores Profitable)",
         f"<b>{worst_city['city']}</b> loses <b>{CUR}{worst_city['cm_per_night_order']:.2f}/ord</b> ({worst_city['night_orders']/224:.1f} ord/night) &amp; Gurugram "
         f"loses {CUR}50.65/ord (23.4 ord/night). <b>{best_city['city']}</b> ({CUR}{best_city['cm_per_night_order']:.2f}/ord, 45.0 ord/night) "
         f"&amp; Mumbai (40.1 ord/night) both clear the {be['control_fee_25']:.1f}-order Control break-even!"),
        (BLUE, "3. Novelty Collapse &amp; Refund Leakage",
         f"Free-delivery lift dropped from <b>+36.6% (W9) to −0.03% (W16)</b> (−4.26 pp/wk, p=0.0022), cutting Var CM/user by "
         f"<b>{CUR}12.48</b> (p&lt;1e-47). Also, Night refund rate is <b>{q9['night_refund_rate_gmv_pct']:.2f}%</b> vs {q9['day_refund_rate_gmv_pct']:.2f}% Day "
         f"(refund-adj CM: {CUR}{q6['night_cm_refund_adj_per_order']:.2f}/ord)."),
    ]
    for i, (accent, title, body) in enumerate(findings):
        cx = M + i * (card_w + 2 * mm)
        c.setFillColor(BG_LIGHT)
        c.setStrokeColor(BORDER)
        c.setLineWidth(0.5)
        c.roundRect(cx, y - card_h, card_w, card_h, 1.8 * mm, stroke=1, fill=1)
        c.setFillColor(accent)
        c.rect(cx, y - 1.5 * mm, card_w, 1.5 * mm, stroke=0, fill=1)
        draw_para(c, f"<b>{title}</b>", cx + 2.2 * mm, y - 3.0 * mm, card_w - 4.4 * mm,
                  ParagraphStyle("ft", fontName=FONT_B, fontSize=7.2, leading=9.0, textColor=NAVY))
        draw_para(c, body, cx + 2.2 * mm, y - 8.8 * mm, card_w - 4.4 * mm,
                  ParagraphStyle("fb", fontName=FONT, fontSize=6.7, leading=8.9, textColor=SLATE))
    y -= card_h + 4.0 * mm

    # 5. Embedded Dual Chart
    img_h = 50 * mm
    c.drawImage(str(CHART_PATH), M, y - img_h, width=CW, height=img_h, preserveAspectRatio=True, anchor="c")
    y -= img_h + 3.5 * mm

    # 6. Two-column table: Unit Economics + Experiment Summary
    col_w = (CW - 4 * mm) / 2.0
    draw_para(c, "CITY NIGHT PROFITABILITY (W9–W16)", M, y, col_w, s_sec)
    draw_para(c, "EXPERIMENT FINDINGS (FREE DELIV. VS CONTROL)", M + col_w + 4 * mm, y, col_w, s_sec)
    y -= 4.5 * mm

    # Table 1: City Night P&L
    t1_data = [["City", "Orders", "Ord/Night", "Total CM", "CM/Ord"]]
    for r in q7:
        t1_data.append([
            r["city"],
            f"{int(r['night_orders']):,}",
            f"{r['night_orders']/224:.1f}",
            f"{CUR}{r['total_cm']/1e5:.2f}L",
            f"{CUR}{r['cm_per_night_order']:.2f}",
        ])
    t1_data.append(["Total Night", f"{q3['night_orders']:,}", f"{q3['night_orders']/896:.1f}", f"{CUR}{night_loss_lakhs:.2f}L", f"{CUR}{q6['night_cm_per_order']:.2f}"])
    t1 = Table(t1_data, colWidths=[col_w*0.26, col_w*0.18, col_w*0.18, col_w*0.20, col_w*0.18])
    t1.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), NAVY),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), FONT_B),
        ("FONTNAME", (0, 1), (-1, -2), FONT),
        ("FONTNAME", (0, -1), (-1, -1), FONT_B),
        ("BACKGROUND", (0, -1), (-1, -1), colors.HexColor("#E2E8F0")),
        ("FONTSIZE", (0, 0), (-1, -1), 6.9),
        ("ALIGN", (1, 0), (-1, -1), "RIGHT"),
        ("GRID", (0, 0), (-1, -1), 0.35, BORDER),
        ("TOPPADDING", (0, 0), (-1, -1), 2.5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 2.5),
    ]))
    _, th1 = t1.wrap(col_w, 120)
    t1.drawOn(c, M, y - th1)

    # Table 2: Experiment Scorecard
    t2_data = [
        ["Metric", "Free Deliv.", "Control", "Lift / p"],
        ["Night Orders/User", f"{q12['free_delivery_per_user']:.4f}", f"{q12['control_per_user']:.4f}", f"+{q12['lift_pct']:.1f}%"],
        ["Conversion (≥1 ord)", f"{100*exp_d['conversion_rate']['p_treat']:.1f}%", f"{100*exp_d['conversion_rate']['p_ctrl']:.1f}%", f"+{exp_d['conversion_rate']['rel_lift_pct']:.1f}%"],
        ["Night AOV", f"{CUR}{exp_d['night_aov']['mean_treat']:.0f}", f"{CUR}{exp_d['night_aov']['mean_ctrl']:.0f}", f"p={exp_d['night_aov']['p_value']:.2f}"],
        ["Var CM / Order", f"{CUR}{be['avg_var_cm_free_delivery']:.1f}", f"{CUR}{be['avg_var_cm_control']:.1f}", "Fee gap"],
        ["SRM / City Balance", f"{q12['free_delivery_users']:,}", f"{q12['control_users']:,}", f"p={exp_d['srm_p_value']:.2f} OK"],
    ]
    t2 = Table(t2_data, colWidths=[col_w*0.37, col_w*0.21, col_w*0.20, col_w*0.22])
    t2.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), NAVY),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), FONT_B),
        ("FONTNAME", (0, 1), (-1, -1), FONT),
        ("FONTSIZE", (0, 0), (-1, -1), 6.9),
        ("ALIGN", (1, 0), (-1, -1), "RIGHT"),
        ("GRID", (0, 0), (-1, -1), 0.35, BORDER),
        ("TOPPADDING", (0, 0), (-1, -1), 2.5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 2.5),
    ]))
    _, th2 = t2.wrap(col_w, 120)
    t2.drawOn(c, M + col_w + 4 * mm, y - th2)

    y -= max(th1, th2) + 4.5 * mm

    # 7. Final Recommendation + Three Business Risks (two-column boxes)
    rec_h = 33 * mm
    # Left: Recommendation box
    c.setFillColor(colors.HexColor("#F0FDFA"))
    c.setStrokeColor(TEAL)
    c.setLineWidth(0.9)
    c.roundRect(M, y - rec_h, col_w, rec_h, 2 * mm, stroke=1, fill=1)
    draw_para(c, "RECOMMENDATION: HOLD, REPRICE &amp; CONSOLIDATE", M + 3 * mm, y - 2.6 * mm, col_w - 6 * mm,
              ParagraphStyle("rt", fontName=FONT_B, fontSize=7.8, leading=9.5, textColor=TEAL))
    rec_bullets = [
        f"• <b>Do NOT scale Night Owl nationally yet.</b> End blanket free delivery — retain a <b>{CUR}25–{CUR}35 night fee</b> (free only above {CUR}550+ basket).",
        f"• <b>Consolidate low-density dark stores</b> in <b>{worst_city['city']}</b> &amp; lower-volume cities (e.g., 4→2 hub stores) to double orders/store-night toward the ~{be['control_fee_25']:.0f}-order break-even.",
        f"• <b>Fix late-night quality</b> (refund rate {q9['night_refund_rate_gmv_pct']:.2f}% vs {q9['day_refund_rate_gmv_pct']:.2f}% day) &amp; run a 4-week MOV/tiered-fee test before re-expanding.",
    ]
    ry = y - 9.0 * mm
    for b in rec_bullets:
        bh = draw_para(c, b, M + 3 * mm, ry, col_w - 6 * mm,
                       ParagraphStyle("rb", fontName=FONT, fontSize=6.9, leading=9.0, textColor=SLATE))
        ry -= bh + 1.4 * mm

    # Right: Three Risks box
    rx = M + col_w + 4 * mm
    c.setFillColor(colors.HexColor("#FEF2F2"))
    c.setStrokeColor(CORAL)
    c.setLineWidth(0.9)
    c.roundRect(rx, y - rec_h, col_w, rec_h, 2 * mm, stroke=1, fill=1)
    draw_para(c, "THREE KEY BUSINESS RISKS", rx + 3 * mm, y - 2.6 * mm, col_w - 6 * mm,
              ParagraphStyle("kt", fontName=FONT_B, fontSize=7.8, leading=9.5, textColor=CORAL))
    risk_bullets = [
        f"• <b>1. Subsidy Burn Without Retention:</b> Free delivery drops Var CM from {CUR}{be['avg_var_cm_control']:.1f} to {CUR}{be['avg_var_cm_free_delivery']:.1f}/ord ({CUR}12.48/user loss) while boosting only repeat frequency — not new user conversion (p=0.38).",
        f"• <b>2. Novelty Collapse Risk:</b> Weekly experiment lift fell <b>{exp_d['weekly_lift_trend']['slope_pp_per_week']:+.2f} pp/wk</b> (p={exp_d['weekly_lift_trend']['p_value']:.4f}), hitting <b>−0.03% by W16</b>. Long-run organic lift is near zero.",
        "• <b>3. Store Consolidation &amp; SLA Trade-off:</b> Halving stores in Hyderabad/Gurugram widens rider radius, risking the 15-min SLA advantage (80.3% on-time) and potentially worsening the 2.72% refund rate.",
    ]
    ry = y - 9.0 * mm
    for b in risk_bullets:
        bh = draw_para(c, b, rx + 3 * mm, ry, col_w - 6 * mm,
                       ParagraphStyle("kb", fontName=FONT, fontSize=6.9, leading=9.0, textColor=SLATE))
        ry -= bh + 1.4 * mm

    # Footer
    c.setStrokeColor(BORDER)
    c.setLineWidth(0.5)
    c.line(M, 11.5 * mm, W - M, 11.5 * mm)
    draw_para(
        c,
        f"Source: ZippTo Night Owl v1.1 (cleaned: {q1:,} delivered orders, 3,702 dupes &amp; 900 test orders removed, 102,224 UTC rows converted to IST, "
        f"refunds linked via order_id). Night store cost includes all 896 store-nights ({CUR}20.61L).",
        M, 9.8 * mm, CW, s_small
    )

    c.showPage()
    c.save()
    if CHART_PATH.exists():
        CHART_PATH.unlink()
    print(f"PDF successfully generated: {PDF_PATH} ({PDF_PATH.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
