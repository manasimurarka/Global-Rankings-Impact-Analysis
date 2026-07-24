import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots

# ── Config ─────────────────────────────────────────────────────────────────────
CSV_PATH       = "./global_country_rankings_2000_2026.csv"
METRICS        = [
    "Happiness_Rank",
    "Life_Expectancy_Rank",
    "Human_Development_Rank",
    "Global_Peace_Rank",
    "Corruption_Perception_Rank",
]
BASELINE_YEAR  = 2019
BAR_N          = 20

# ── Reload and recompute ───────────────────────────────────────────────────────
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

worst_30   = pivot_all.nlargest(30, "composite_impact").reset_index(drop=True)
resilient_20 = pivot_all.nsmallest(20, "composite_impact").reset_index(drop=True)

# ── Region color palette ──────────────────────────────────────────────────────
REGION_COLORS = {
    "Africa":        "#B07D62",
    "Asia":          "#3D5A80",
    "Europe":        "#6B8F71",
    "North America": "#8C6A9E",
    "South America": "#C9A227",
    "Oceania":       "#4C8C8C",
}

# ── Chart 1: Top 20 most-worsened ─────────────────────────────────────────────
top20_worst = worst_30.head(BAR_N).sort_values("composite_impact", ascending=True)
top20_worst["color"] = top20_worst["Region"].map(REGION_COLORS)

fig1 = go.Figure()
for region, color in REGION_COLORS.items():
    sub = top20_worst[top20_worst["Region"] == region]
    if len(sub) == 0:
        continue
    fig1.add_trace(go.Bar(
        y=sub["Country"],
        x=sub["composite_impact"],
        orientation="h",
        name=region,
        marker_color=color,
        text=sub["composite_impact"].round(1).astype(str),
        textposition="outside",
        cliponaxis=False,
    ))

fig1.add_shape(type="line", x0=0, x1=0, y0=-0.5, y1=BAR_N-0.5,
               line=dict(color="black", width=1.5, dash="dash"))
fig1.update_layout(
    title=dict(
        text="Countries Most Impacted by COVID-19 Pandemic",
        font=dict(size=18, family="Arial"), x=0.5, xanchor="center"
    ),
    xaxis=dict(
        title="Composite Pandemic Impact Score (Positive = Worsening)",
        showgrid=True, gridcolor="#eeeeee", zeroline=False,
        range=[0, top20_worst["composite_impact"].max() * 1.22]
    ),
    yaxis=dict(title=""),
    plot_bgcolor="white",
    paper_bgcolor="white",
    font=dict(family="Arial", size=12),
    legend=dict(
        title="Region", orientation="v",
        x=1.01, y=1, bgcolor="rgba(255,255,255,0.9)",
        bordercolor="#cccccc", borderwidth=1
    ),
    margin=dict(l=140, r=120, t=70, b=80),
    height=600,
    barmode="overlay"
)
fig_worst_bar = fig1

# ── Chart 2: Top 20 resilient ─────────────────────────────────────────────────
top20_res = resilient_20.sort_values("composite_impact", ascending=False)

fig2 = go.Figure()
for region, color in REGION_COLORS.items():
    sub = top20_res[top20_res["Region"] == region]
    if len(sub) == 0:
        continue
    fig2.add_trace(go.Bar(
        y=sub["Country"],
        x=sub["composite_impact"],
        orientation="h",
        name=region,
        marker_color=color,
        text=sub["composite_impact"].round(1).astype(str),
        textposition="outside",
        cliponaxis=False,
    ))

x_min = top20_res["composite_impact"].min()
x_max = max(top20_res["composite_impact"].max(), 0.5)
fig2.add_shape(type="line", x0=0, x1=0, y0=-0.5, y1=BAR_N-0.5,
               line=dict(color="black", width=1.5, dash="dash"))
fig2.update_layout(
    title=dict(
        text="Most Resilient Countries During COVID-19",
        font=dict(size=18, family="Arial"), x=0.5, xanchor="center"
    ),
    xaxis=dict(
        title="Composite Pandemic Impact Score (Negative = Improvement)",
        showgrid=True, gridcolor="#eeeeee", zeroline=False,
        range=[x_min * 1.3, x_max * 1.3 + 1]
    ),
    yaxis=dict(title=""),
    plot_bgcolor="white",
    paper_bgcolor="white",
    font=dict(family="Arial", size=12),
    legend=dict(
        title="Region", orientation="v",
        x=1.01, y=1, bgcolor="rgba(255,255,255,0.9)",
        bordercolor="#cccccc", borderwidth=1
    ),
    margin=dict(l=140, r=120, t=70, b=80),
    height=600,
    barmode="overlay"
)
fig_resilient_bar = fig2

print("✓ Charts 1 & 2 created.")
print(f"Top 5 worst: {worst_30['Country'].head(5).tolist()}")
print(f"Top 5 resilient: {resilient_20['Country'].head(5).tolist()}")
