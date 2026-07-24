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
METRIC_LABELS = [
    "Happiness",
    "Life Expectancy",
    "Human Development",
    "Global Peace",
    "Corruption Perception",
]
BASELINE_YEAR = 2019
BAR_N         = 20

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

# ── Build heatmap matrix: 2020 rank change vs 2019 ────────────────────────────
top20 = worst_30.head(BAR_N)
countries = top20["Country"].tolist()

heat_matrix = np.zeros((len(countries), len(METRICS)))
text_matrix  = []

for i, (_, row) in enumerate(top20.iterrows()):
    row_texts = []
    for j, m in enumerate(METRICS):
        c19 = f"{m}_{BASELINE_YEAR}"
        c20 = f"{m}_2020"
        val_2019 = row.get(c19, np.nan)
        val_2020 = row.get(c20, np.nan)
        if pd.isna(val_2019) or pd.isna(val_2020):
            heat_matrix[i, j] = np.nan
            row_texts.append("N/A")
        else:
            change = val_2020 - val_2019
            heat_matrix[i, j] = change
            row_texts.append(f"{int(change):+d}")
    text_matrix.append(row_texts)

# ── Build diverging colorscale ─────────────────────────────────────────────────
custom_cscale = [
    [0.0,  "#2d7d46"],
    [0.3,  "#74c476"],
    [0.45, "#e8f5e9"],
    [0.5,  "#f5f5f5"],
    [0.55, "#ffcdd2"],
    [0.7,  "#ef5350"],
    [1.0,  "#8b0000"],
]

abs_max = np.nanmax(np.abs(heat_matrix))

fig3 = go.Figure(data=go.Heatmap(
    z=heat_matrix,
    x=METRIC_LABELS,
    y=countries,
    text=text_matrix,
    texttemplate="%{text}",
    colorscale=custom_cscale,
    zmid=0,
    zmin=-abs_max,
    zmax=abs_max,
    colorbar=dict(
        title=dict(text="Rank Change<br>(2020 vs 2019)", font=dict(size=11)),
        len=0.8,
        thickness=14
    ),
    hoverongaps=False,
    xgap=2,
    ygap=1,
))

fig3.update_layout(
    title=dict(
        text="Rank Changes During COVID-19 Pandemic (2020 vs 2019)<br><sup>Red = worsening (rank number increased) | Green = improvement</sup>",
        font=dict(size=17, family="Arial"),
        x=0.5, xanchor="center"
    ),
    xaxis=dict(title="", tickfont=dict(size=12), side="bottom"),
    yaxis=dict(title="", autorange="reversed", tickfont=dict(size=11)),
    plot_bgcolor="white",
    paper_bgcolor="white",
    font=dict(family="Arial", size=12),
    margin=dict(l=150, r=100, t=90, b=60),
    height=640,
    width=820,
)
fig_heatmap = fig3

print("✓ Chart 3 (heatmap) created.")
print(f"Heat matrix shape: {heat_matrix.shape}")
print(f"Value range: {np.nanmin(heat_matrix):.1f} to {np.nanmax(heat_matrix):.1f}")
