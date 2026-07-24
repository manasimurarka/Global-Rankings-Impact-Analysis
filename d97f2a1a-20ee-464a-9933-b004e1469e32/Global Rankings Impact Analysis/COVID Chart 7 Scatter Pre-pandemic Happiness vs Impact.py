import pandas as pd
import numpy as np
import plotly.graph_objects as go

# ── Config ─────────────────────────────────────────────────────────────────────
CSV_PATH      = "./global_country_rankings_2000_2026.csv"
METRICS       = [
    "Happiness_Rank",
    "Life_Expectancy_Rank",
    "Human_Development_Rank",
    "Global_Peace_Rank",
    "Corruption_Perception_Rank",
]
BASELINE_YEAR = 2019

TIER_COLORS = {
    1: "#3D5A80",   # High Income
    2: "#6B8F71",   # Upper-Mid Income
    3: "#C9A227",   # Lower-Mid Income
    4: "#9E4A4A",   # Low Income
}
TIER_LABELS = {
    1: "High Income (T1)",
    2: "Upper-Mid (T2)",
    3: "Lower-Mid (T3)",
    4: "Low Income (T4)",
}

# ── Load and recompute ─────────────────────────────────────────────────────────
covid_df = pd.read_csv(CSV_PATH)
covid_df.loc[covid_df["Global_Hunger_Rank"] == 1, "Global_Hunger_Rank"] = np.nan
for m in METRICS:
    covid_df.loc[covid_df[m] == 0, m] = np.nan

pivot_all = covid_df.pivot_table(
    index=["Country", "Region", "Economic_Tier"],
    columns="Year", values=METRICS
)
pivot_all.columns = [f"{m}_{y}" for m, y in pivot_all.columns]
pivot_all = pivot_all.reset_index()

impact_cols = []
for m in METRICS:
    c19 = f"{m}_{BASELINE_YEAR}"
    c20, c21 = f"{m}_2020", f"{m}_2021"
    col_impact = f"{m}_impact"
    if c20 in pivot_all.columns and c21 in pivot_all.columns:
        worst = pivot_all[[c20, c21]].max(axis=1)
        pivot_all[col_impact] = worst - pivot_all[c19]
    impact_cols.append(col_impact)

pivot_all["composite_impact"] = pivot_all[impact_cols].mean(axis=1)
pivot_all = pivot_all.dropna(subset=["composite_impact"])

# Get 2019 Happiness Rank
pivot_all["Happiness_2019"] = pivot_all.get(f"Happiness_Rank_{BASELINE_YEAR}", np.nan)
scatter_df = pivot_all.dropna(subset=["Happiness_2019"]).copy()
scatter_df["Tier_Label"] = scatter_df["Economic_Tier"].map(TIER_LABELS)

# ── Economic tier impact summary ──────────────────────────────────────────────
tier_stats = scatter_df.groupby("Economic_Tier")["composite_impact"].agg(["mean", "median", "count"])
tier_stats.index = tier_stats.index.map(TIER_LABELS)
print("Composite impact by Economic Tier:")
print(tier_stats.to_string())

# Correlation between 2019 Happiness rank and pandemic impact
corr = scatter_df["Happiness_2019"].corr(scatter_df["composite_impact"])
print(f"\nCorrelation (2019 Happiness Rank vs Pandemic Impact): {corr:.3f}")
print("(Positive correlation = countries with worse pre-pandemic happiness rank (higher number) also had more impact)")

# ── Chart 7: Scatter ──────────────────────────────────────────────────────────
fig7 = go.Figure()

for tier in sorted(TIER_LABELS.keys()):
    sub = scatter_df[scatter_df["Economic_Tier"] == tier]
    if sub.empty:
        continue
    fig7.add_trace(go.Scatter(
        x=sub["Happiness_2019"],
        y=sub["composite_impact"],
        mode="markers",
        name=TIER_LABELS[tier],
        marker=dict(
            color=TIER_COLORS[tier],
            size=9,
            opacity=0.8,
            line=dict(width=0.8, color="white"),
        ),
        text=sub["Country"],
        hovertemplate="<b>%{text}</b><br>2019 Happiness Rank: %{x}<br>Pandemic Impact: %{y:.1f}<extra></extra>",
    ))

# Reference line at y=0
fig7.add_shape(
    type="line", x0=0, x1=220, y0=0, y1=0,
    line=dict(color="black", width=1.2, dash="dash")
)

# Trendline
x_vals = scatter_df["Happiness_2019"].values
y_vals = scatter_df["composite_impact"].values
valid = ~(np.isnan(x_vals) | np.isnan(y_vals))
m_coef, b_coef = np.polyfit(x_vals[valid], y_vals[valid], 1)
x_line = np.linspace(x_vals[valid].min(), x_vals[valid].max(), 100)
y_line = m_coef * x_line + b_coef
fig7.add_trace(go.Scatter(
    x=x_line, y=y_line,
    mode="lines",
    name=f"Trend (r={corr:.2f})",
    line=dict(color="#5A5A5A", width=1.5, dash="dot"),
    showlegend=True,
))

# Annotation: correlation note
fig7.add_annotation(
    x=180, y=12,
    text=f"r = {corr:.2f}",
    showarrow=False,
    font=dict(size=13, color="#5A5A5A"),
    bgcolor="rgba(255,255,255,0.8)",
    bordercolor="#cccccc",
    borderwidth=1,
    borderpad=4
)

fig7.update_layout(
    title=dict(
        text="Pre-Pandemic Happiness Rank (2019) vs. Pandemic Impact<br><sup>Color by Economic Tier — Higher rank number = worse pre-pandemic position</sup>",
        font=dict(size=16, family="Arial"),
        x=0.5, xanchor="center"
    ),
    xaxis=dict(
        title="2019 Happiness Rank (1 = best, 217 = worst)",
        showgrid=True, gridcolor="#eeeeee", zeroline=False,
        range=[0, 220]
    ),
    yaxis=dict(
        title="Composite Pandemic Impact Score (Positive = Worsening)",
        showgrid=True, gridcolor="#eeeeee", zeroline=False
    ),
    plot_bgcolor="white",
    paper_bgcolor="white",
    font=dict(family="Arial", size=12),
    legend=dict(
        title="Economic Tier", x=1.01, y=1,
        bgcolor="rgba(255,255,255,0.9)",
        bordercolor="#cccccc", borderwidth=1
    ),
    margin=dict(l=80, r=160, t=90, b=80),
    height=560,
)
fig_scatter_happiness = fig7

print("\n✓ Chart 7 (scatter) created.")
