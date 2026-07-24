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
METRIC_SHORT  = ["Happiness", "Life Expectancy", "Human Dev.", "Peace", "Corruption CPI"]
BASELINE_YEAR = 2019

REGION_COLORS = {
    "Africa":        "#B07D62",
    "Asia":          "#3D5A80",
    "Europe":        "#6B8F71",
    "North America": "#8C6A9E",
    "South America": "#C9A227",
    "Oceania":       "#4C8C8C",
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

# ── Regional averages per metric ──────────────────────────────────────────────
region_metric = pivot_all.groupby("Region")[impact_cols].mean()
# Sort regions by composite (worst first)
region_metric["composite"] = region_metric.mean(axis=1)
region_metric = region_metric.sort_values("composite", ascending=False)
regions_sorted = region_metric.index.tolist()

print("Regional average pandemic impact by metric:")
print(region_metric.to_string())

# ── Chart 6: Grouped bar chart ─────────────────────────────────────────────────
fig6 = go.Figure()

for region in regions_sorted:
    values = [region_metric.loc[region, ic] for ic in impact_cols]
    fig6.add_trace(go.Bar(
        name=region,
        x=METRIC_SHORT,
        y=values,
        marker_color=REGION_COLORS.get(region, "#888888"),
        text=[f"{v:.1f}" for v in values],
        textposition="outside",
        cliponaxis=False,
    ))

fig6.add_shape(
    type="line", x0=-0.5, x1=len(METRICS) - 0.5, y0=0, y1=0,
    line=dict(color="black", width=1.2, dash="solid")
)

fig6.update_layout(
    title=dict(
        text="Average Pandemic Impact by Region and Metric<br><sup>Positive = worsening rank; Negative = improvement during pandemic</sup>",
        font=dict(size=16, family="Arial"),
        x=0.5, xanchor="center"
    ),
    xaxis=dict(
        title="",
        tickfont=dict(size=12),
        showgrid=False
    ),
    yaxis=dict(
        title="Average Rank Change (Positive = Worse)",
        showgrid=True, gridcolor="#eeeeee", zeroline=False
    ),
    plot_bgcolor="white",
    paper_bgcolor="white",
    font=dict(family="Arial", size=12),
    legend=dict(
        title="Region", x=1.01, y=1,
        bgcolor="rgba(255,255,255,0.9)",
        bordercolor="#cccccc", borderwidth=1
    ),
    barmode="group",
    margin=dict(l=80, r=150, t=90, b=80),
    height=540,
)
fig_regional_summary = fig6

print("\n✓ Chart 6 (regional summary) created.")
worst_region = region_metric["composite"].idxmax()
print(f"Hardest-hit region: {worst_region} (composite avg impact: {region_metric['composite'].max():.2f})")
