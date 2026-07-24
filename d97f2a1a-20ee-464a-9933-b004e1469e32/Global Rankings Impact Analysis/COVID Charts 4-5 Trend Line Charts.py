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
TREND_START   = 2017
TREND_END     = 2023
LINE_N        = 10

# Distinct, accessible color palette for 10 lines
LINE_COLORS = [
    "#3D5A80", "#B07D62", "#6B8F71", "#8C6A9E", "#C9A227",
    "#4C8C8C", "#9E4A4A", "#5A5A5A", "#7b9e4f", "#a05195",
]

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
worst_30 = pivot_all.nlargest(30, "composite_impact").reset_index(drop=True)

# Top 10 most impacted countries
top10_worst = worst_30.head(LINE_N)["Country"].tolist()
print(f"Top 10 most impacted: {top10_worst}")

# ── Helper: build trend DataFrame ─────────────────────────────────────────────
years = list(range(TREND_START, TREND_END + 1))

def get_trend_df(metric, countries):
    sub = covid_df[
        (covid_df["Country"].isin(countries)) &
        (covid_df["Year"].between(TREND_START, TREND_END))
    ][["Country", "Year", metric]].copy()
    sub = sub.sort_values(["Country", "Year"])
    return sub

# ── Chart 4: Happiness_Rank trends ────────────────────────────────────────────
METRIC_4 = "Happiness_Rank"
df_h = get_trend_df(METRIC_4, top10_worst)

fig4 = go.Figure()

# Pandemic shading (2020–2021)
fig4.add_shape(
    type="rect", x0=2020, x1=2021,
    y0=0, y1=1, yref="paper",
    fillcolor="rgba(255,100,100,0.12)",
    line=dict(width=0),
    layer="below"
)
# Vertical lines at 2020 and 2021
for vx, label in [(2020, "2020"), (2021, "2021")]:
    fig4.add_shape(
        type="line", x0=vx, x1=vx,
        y0=0, y1=1, yref="paper",
        line=dict(color="rgba(200,60,60,0.6)", width=1.5, dash="dot")
    )
    fig4.add_annotation(
        x=vx, y=0.03, yref="paper",
        text=f"COVID<br>{label}", showarrow=False,
        font=dict(size=9, color="rgba(180,50,50,0.85)"),
        xanchor="center"
    )

# Lines per country
for i, country in enumerate(top10_worst):
    sub = df_h[df_h["Country"] == country]
    if sub.empty:
        continue
    fig4.add_trace(go.Scatter(
        x=sub["Year"], y=sub[METRIC_4],
        mode="lines+markers",
        name=country,
        line=dict(color=LINE_COLORS[i % len(LINE_COLORS)], width=2),
        marker=dict(size=6),
    ))

# Get y range for axis (inverted)
all_h_vals = df_h[METRIC_4].dropna()
y_min = max(1, all_h_vals.min() - 5)
y_max = all_h_vals.max() + 10

fig4.update_layout(
    title=dict(
        text="Happiness Rank Trends 2017–2023 — Top 10 Most-Impacted Countries<br><sup>Lower rank number = better | Y-axis inverted so higher position = better</sup>",
        font=dict(size=16, family="Arial"),
        x=0.5, xanchor="center"
    ),
    xaxis=dict(
        title="Year", tickvals=years,
        showgrid=True, gridcolor="#eeeeee"
    ),
    yaxis=dict(
        title="Happiness Rank (lower = better)",
        autorange="reversed",
        range=[y_max + 5, y_min - 5],
        showgrid=True, gridcolor="#eeeeee"
    ),
    plot_bgcolor="white",
    paper_bgcolor="white",
    font=dict(family="Arial", size=12),
    legend=dict(
        title="Country", x=1.01, y=1,
        bgcolor="rgba(255,255,255,0.9)",
        bordercolor="#cccccc", borderwidth=1
    ),
    margin=dict(l=80, r=160, t=90, b=60),
    height=540,
)
fig_happiness_trend = fig4

# ── Chart 5: Life_Expectancy_Rank trends ──────────────────────────────────────
METRIC_5 = "Life_Expectancy_Rank"
df_le = get_trend_df(METRIC_5, top10_worst)

fig5 = go.Figure()

fig5.add_shape(
    type="rect", x0=2020, x1=2021,
    y0=0, y1=1, yref="paper",
    fillcolor="rgba(255,100,100,0.12)",
    line=dict(width=0),
    layer="below"
)
for vx in [2020, 2021]:
    fig5.add_shape(
        type="line", x0=vx, x1=vx,
        y0=0, y1=1, yref="paper",
        line=dict(color="rgba(200,60,60,0.6)", width=1.5, dash="dot")
    )
    fig5.add_annotation(
        x=vx, y=0.03, yref="paper",
        text=f"COVID<br>{vx}", showarrow=False,
        font=dict(size=9, color="rgba(180,50,50,0.85)"),
        xanchor="center"
    )

for i, country in enumerate(top10_worst):
    sub = df_le[df_le["Country"] == country]
    if sub.empty:
        continue
    fig5.add_trace(go.Scatter(
        x=sub["Year"], y=sub[METRIC_5],
        mode="lines+markers",
        name=country,
        line=dict(color=LINE_COLORS[i % len(LINE_COLORS)], width=2),
        marker=dict(size=6),
    ))

all_le_vals = df_le[METRIC_5].dropna()
y_min5 = max(1, all_le_vals.min() - 5)
y_max5 = all_le_vals.max() + 10

fig5.update_layout(
    title=dict(
        text="Life Expectancy Rank Trends 2017–2023 — Top 10 Most-Impacted Countries<br><sup>Lower rank number = better | Y-axis inverted so higher position = better</sup>",
        font=dict(size=16, family="Arial"),
        x=0.5, xanchor="center"
    ),
    xaxis=dict(
        title="Year", tickvals=years,
        showgrid=True, gridcolor="#eeeeee"
    ),
    yaxis=dict(
        title="Life Expectancy Rank (lower = better)",
        autorange="reversed",
        range=[y_max5 + 5, y_min5 - 5],
        showgrid=True, gridcolor="#eeeeee"
    ),
    plot_bgcolor="white",
    paper_bgcolor="white",
    font=dict(family="Arial", size=12),
    legend=dict(
        title="Country", x=1.01, y=1,
        bgcolor="rgba(255,255,255,0.9)",
        bordercolor="#cccccc", borderwidth=1
    ),
    margin=dict(l=80, r=160, t=90, b=60),
    height=540,
)
fig_lifeexp_trend = fig5

print("✓ Charts 4 & 5 (trend lines) created.")
