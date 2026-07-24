
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import numpy as np
import pandas as pd

# Reuse REGION_COLORS, METRIC_SHORT, TIER_LABELS from upstream scope
# ── Same color palette ─────────────────────────────────────────────────────────
REGION_COLORS = {
    "Europe":        "#3D5A80",
    "Asia":          "#6B8F71",
    "Africa":        "#C9A227",
    "South America": "#B07D62",
    "North America": "#8C6A9E",
}
TIER_LABELS_INT = {1: "High Income (T1)", 2: "Upper-Mid (T2)", 3: "Lower-Mid (T3)", 4: "Low Income (T4)"}
KEY_METRIC_NAMES = ["Happiness", "HDI", "GDP/Cap", "Life Exp", "Democracy", "Press Free"]
KEY_IMP_COLS_FULL = [
    "Happiness_Rank_improvement",
    "Human_Development_Rank_improvement",
    "GDP_Per_Capita_Rank_improvement",
    "Life_Expectancy_Rank_improvement",
    "Democracy_Rank_improvement",
    "Press_Freedom_Rank_improvement",
]
METRIC_COLORS = ["#3D5A80", "#6B8F71", "#C9A227", "#B07D62", "#8C6A9E", "#4C8C8C"]

# ══════════════════════════════════════════════════════════════════════════════
# CHART 5 — Regional Average Improvement (grouped bar)
# ══════════════════════════════════════════════════════════════════════════════
# region_metric_avg is available from upstream; rebuild from composite_df for clarity
region_metric_df = composite_df.groupby("Region")[KEY_IMP_COLS_FULL].mean().reset_index()
region_metric_df.columns = ["Region"] + KEY_METRIC_NAMES

# Sort by composite avg improvement
region_comp_order = region_avg.set_index("Region")["avg_improvement"].to_dict()
region_metric_df["_sort"] = region_metric_df["Region"].map(region_comp_order)
region_metric_df = region_metric_df.sort_values("_sort", ascending=False).drop(columns="_sort")

fig5 = go.Figure()
for j, (metric_name, col_color) in enumerate(zip(KEY_METRIC_NAMES, METRIC_COLORS)):
    fig5.add_trace(go.Bar(
        name=metric_name,
        x=region_metric_df["Region"],
        y=region_metric_df[metric_name],
        marker_color=col_color,
        hovertemplate=f"<b>%{{x}}</b><br>{metric_name}: %{{y:.2f}}<extra></extra>",
    ))

fig5.add_hline(y=0, line_width=1.5, line_color="#555", line_dash="dash")
fig5.update_layout(
    title=dict(
        text="<b>Regional Average Improvement by Key Metric (2000–2026)</b><br>"
             "<sup>Regions sorted by composite avg improvement descending | Positive = rank improved toward #1</sup>",
        x=0.5, xanchor="center", font=dict(size=17)
    ),
    barmode="group",
    xaxis=dict(title="Region", tickfont=dict(size=12)),
    yaxis=dict(title="Average Rank Improvement", gridcolor="#eee", zeroline=True),
    legend=dict(title="Metric", orientation="v", x=1.02, y=1),
    plot_bgcolor="white", paper_bgcolor="white",
    height=520, width=900,
    margin=dict(l=40, r=130, t=100, b=50),
)
fig_regional_grouped = fig5
print("Chart 5 created")

# ══════════════════════════════════════════════════════════════════════════════
# CHART 6 — Economic Tier vs Improvement Scatter
# ══════════════════════════════════════════════════════════════════════════════
scatter_df = composite_df.copy()
scatter_df["Tier_Label"] = scatter_df["Economic_Tier"].map(TIER_LABELS_INT)
scatter_df["n_valid"] = scatter_df["n_valid_metrics"]

np.random.seed(42)
scatter_df["x_jitter"] = scatter_df["Economic_Tier"] + np.random.uniform(-0.25, 0.25, len(scatter_df))

tier_means = scatter_df.groupby("Economic_Tier")["composite_improvement"].mean()

fig6 = go.Figure()
added_reg6 = set()
for _, row in scatter_df.iterrows():
    reg = row["Region"]
    show = reg not in added_reg6
    added_reg6.add(reg)
    fig6.add_trace(go.Scatter(
        x=[row["x_jitter"]],
        y=[row["composite_improvement"]],
        mode="markers",
        marker=dict(
            color=REGION_COLORS.get(reg, "#888"),
            size=max(6, row["n_valid"] * 1.5),
            opacity=0.75,
            line=dict(color="white", width=0.5),
        ),
        name=reg,
        legendgroup=reg,
        showlegend=show,
        hovertemplate=(
            f"<b>{row['Country']}</b><br>"
            f"Region: {reg}<br>"
            f"Tier: {row['Tier_Label']}<br>"
            f"Composite Score: {row['composite_improvement']:.2f}<br>"
            f"Valid Metrics: {int(row['n_valid'])}<extra></extra>"
        ),
    ))

# Dashed mean lines per tier
for tier_val, mean_val in tier_means.items():
    fig6.add_shape(
        type="line",
        x0=tier_val - 0.35, x1=tier_val + 0.35,
        y0=mean_val, y1=mean_val,
        line=dict(color="#222", width=2, dash="dash"),
    )
    fig6.add_annotation(
        x=tier_val + 0.38, y=mean_val,
        text=f"μ={mean_val:.1f}",
        showarrow=False, font=dict(size=10, color="#222"),
        xanchor="left",
    )

tier_tick_vals = [1, 2, 3, 4]
tier_tick_text = ["High Income<br>(T1)", "Upper-Mid<br>(T2)", "Lower-Mid<br>(T3)", "Low Income<br>(T4)"]

fig6.update_layout(
    title=dict(
        text="<b>Did Poorer Countries Catch Up? Improvement by Income Tier (2000–2026)</b><br>"
             "<sup>Each dot = one country | Size = # valid metrics | Dashed line = tier mean | Color = Region</sup>",
        x=0.5, xanchor="center", font=dict(size=16)
    ),
    xaxis=dict(
        tickvals=tier_tick_vals,
        ticktext=tier_tick_text,
        title="Economic Tier",
        tickfont=dict(size=12),
        range=[0.4, 4.6],
    ),
    yaxis=dict(title="Composite Improvement Score", gridcolor="#eee", zeroline=True, zerolinecolor="#888"),
    legend=dict(title="Region", x=1.02, y=1),
    plot_bgcolor="white", paper_bgcolor="white",
    height=580, width=900,
    margin=dict(l=60, r=120, t=110, b=50),
)
fig_tier_scatter = fig6
print("Chart 6 created")

# ══════════════════════════════════════════════════════════════════════════════
# CHART 7 — Trajectory Lines for Top 10 Improvers
# ══════════════════════════════════════════════════════════════════════════════
TOP10_COUNTRIES = top20_improved.head(10)["Country"].tolist()
ALL_YEARS = sorted(df["Year"].unique())
CRISIS_YEAR  = 2008
PANDEMIC_YEAR = 2020

LINE_COLORS_7 = [
    "#3D5A80", "#B07D62", "#6B8F71", "#8C6A9E", "#C9A227",
    "#4C8C8C", "#9E4A4A", "#5A5A5A", "#c0392b", "#27ae60"
]

fig7 = go.Figure()
for i, cntry in enumerate(TOP10_COUNTRIES):
    cntry_df = df[df["Country"] == cntry].sort_values("Year")
    years = cntry_df["Year"].tolist()

    # Composite rank per year = mean of valid rank cols
    avg_ranks = []
    for _, yr_row in cntry_df.iterrows():
        vals = [yr_row[c] for c in RANK_COLS if pd.notna(yr_row[c])]
        avg_ranks.append(np.mean(vals) if vals else np.nan)

    col = LINE_COLORS_7[i % len(LINE_COLORS_7)]
    fig7.add_trace(go.Scatter(
        x=years,
        y=avg_ranks,
        mode="lines+markers",
        name=cntry,
        line=dict(color=col, width=2.2),
        marker=dict(size=5, color=col),
        hovertemplate=f"<b>{cntry}</b><br>Year: %{{x}}<br>Avg Rank: %{{y:.1f}}<extra></extra>",
        connectgaps=False,
    ))

# Vertical markers for 2008 and 2020
for yr_mark, yr_label, yr_color in [(CRISIS_YEAR, "2008 Financial Crisis", "#e74c3c"),
                                     (PANDEMIC_YEAR, "COVID-19 Pandemic", "#8c6a9e")]:
    fig7.add_vline(
        x=yr_mark, line_width=1.5, line_dash="dash", line_color=yr_color,
        annotation_text=f"<b>{yr_label}</b>",
        annotation_position="top right",
        annotation_font=dict(size=11, color=yr_color),
    )

fig7.update_layout(
    title=dict(
        text="<b>Trajectory of Top 10 Most Improved Countries (2000–2026)</b><br>"
             "<sup>Y = average rank across all valid metrics | Lower = better (rank 1 = top) | Inverted Y-axis</sup>",
        x=0.5, xanchor="center", font=dict(size=16)
    ),
    xaxis=dict(
        title="Year",
        tickmode="linear", tick0=2000, dtick=4,
        gridcolor="#eee",
    ),
    yaxis=dict(
        title="Average Rank (1 = best)",
        autorange="reversed",
        gridcolor="#eee",
        zeroline=False,
    ),
    legend=dict(title="Country", x=1.02, y=1, tracegroupgap=2),
    plot_bgcolor="white", paper_bgcolor="white",
    height=560, width=980,
    margin=dict(l=60, r=160, t=110, b=60),
)
fig_trajectory = fig7
print("Chart 7 created")
print(f"Top 10: {TOP10_COUNTRIES}")
