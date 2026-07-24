
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import numpy as np
import pandas as pd

# ── Color palette ──────────────────────────────────────────────────────────────
REGION_COLORS = {
    "Europe":        "#3D5A80",
    "Asia":          "#6B8F71",
    "Africa":        "#C9A227",
    "South America": "#B07D62",
    "North America": "#8C6A9E",
}

TIER_LABELS = {1: "High Income", 2: "Upper-Mid", 3: "Lower-Mid", 4: "Low Income"}

METRIC_SHORT = {
    "Happiness_Rank":                   "Happiness",
    "Global_Hunger_Rank":               "Hunger",
    "Human_Development_Rank":           "HDI",
    "GDP_Per_Capita_Rank":              "GDP/Cap",
    "Life_Expectancy_Rank":             "Life Exp",
    "Corruption_Perception_Rank":       "Corruption",
    "Democracy_Rank":                   "Democracy",
    "Gini_Rank":                        "Gini",
    "Press_Freedom_Rank":               "Press Free",
    "Global_Peace_Rank":                "Peace",
    "Environmental_Performance_Rank":   "Env Perf",
}

# ══════════════════════════════════════════════════════════════════════════════
# CHART 1 — Top 20 Improvers: Horizontal Bar Chart
# ══════════════════════════════════════════════════════════════════════════════
t20 = top20_improved.copy().sort_values("composite_improvement", ascending=True)  # ascending for hbar
bar_colors_1 = [REGION_COLORS.get(r, "#888") for r in t20["Region"]]

fig1 = go.Figure()
added_1 = set()
for i, row in t20.iterrows():
    reg = row["Region"]
    show_leg = reg not in added_1
    added_1.add(reg)
    fig1.add_trace(go.Bar(
        x=[row["composite_improvement"]],
        y=[row["Country"]],
        orientation="h",
        marker_color=REGION_COLORS.get(reg, "#888"),
        name=reg,
        legendgroup=reg,
        showlegend=show_leg,
        text=[f"+{row['composite_improvement']:.1f}  (baseline {int(row['Baseline_Year'])})"],
        textposition="outside",
        textfont=dict(size=11),
        customdata=[[row["Region"], int(row["Baseline_Year"]), int(row["rank_improvement_count"])]],
        hovertemplate=(
            "<b>%{y}</b><br>"
            "Composite Score: %{x:.2f}<br>"
            "Region: %{customdata[0]}<br>"
            "Baseline Year: %{customdata[1]}<br>"
            "Metrics Improved: %{customdata[2]}/11<extra></extra>"
        ),
    ))

fig1.update_layout(
    title=dict(
        text="<b>Top 20 Most Improved Countries (2000–2026)</b><br>"
             "<sup>Composite improvement = avg rank gain across all valid metrics (rank 1 = best)</sup>",
        x=0.5, xanchor="center", font=dict(size=18)
    ),
    xaxis=dict(title="Composite Improvement Score", zeroline=True, zerolinecolor="#888", gridcolor="#eee"),
    yaxis=dict(title="", tickfont=dict(size=12)),
    legend=dict(title="Region", orientation="v", x=1.02, y=1, borderwidth=0),
    plot_bgcolor="white",
    paper_bgcolor="white",
    height=640,
    width=900,
    margin=dict(l=20, r=180, t=100, b=40),
    barmode="overlay",
)
fig1.update_xaxes(range=[0, t20["composite_improvement"].max() * 1.35])
fig_top20_bar = fig1
print("Chart 1 created")

# ══════════════════════════════════════════════════════════════════════════════
# CHART 2 — Dumbbell: Baseline vs 2026 for top 15 on GDP_Per_Capita_Rank
# ══════════════════════════════════════════════════════════════════════════════
GDP_METRIC = "GDP_Per_Capita_Rank"
GDP_IMP_COL = f"{GDP_METRIC}_improvement"

top15_gdp = (
    improvement_df[["Country", "Region", "Baseline_Year", "Latest_Year", GDP_IMP_COL]]
    .dropna(subset=[GDP_IMP_COL])
    .nlargest(15, GDP_IMP_COL)
    .copy()
)

# Fetch actual rank values for baseline and latest year
def get_rank(country, year, metric):
    row = df[(df["Country"] == country) & (df["Year"] == year)]
    if len(row) == 0:
        return np.nan
    return row[metric].iloc[0]

top15_gdp["baseline_rank"] = top15_gdp.apply(
    lambda r: get_rank(r["Country"], r["Baseline_Year"], GDP_METRIC), axis=1)
top15_gdp["latest_rank"]   = top15_gdp.apply(
    lambda r: get_rank(r["Country"], r["Latest_Year"], GDP_METRIC), axis=1)
top15_gdp = top15_gdp.dropna(subset=["baseline_rank", "latest_rank"])
top15_gdp = top15_gdp.sort_values("GDP_Per_Capita_Rank_improvement", ascending=True)

fig2 = go.Figure()
for i, (_, row) in enumerate(top15_gdp.iterrows()):
    col = REGION_COLORS.get(row["Region"], "#888")
    y_country = row["Country"]
    b_rank = row["baseline_rank"]
    l_rank = row["latest_rank"]
    b_yr   = int(row["Baseline_Year"])
    l_yr   = int(row["Latest_Year"])
    # Connector line
    fig2.add_trace(go.Scatter(
        x=[b_rank, l_rank], y=[y_country, y_country],
        mode="lines",
        line=dict(color=col, width=2, dash="dot"),
        showlegend=False, hoverinfo="skip",
    ))
    # Baseline dot (open circle)
    fig2.add_trace(go.Scatter(
        x=[b_rank], y=[y_country],
        mode="markers+text",
        marker=dict(color="white", size=12, symbol="circle", line=dict(color=col, width=2.5)),
        text=[f"{int(b_rank)}"], textposition="top center", textfont=dict(size=9),
        name=f"Baseline ({b_yr})" if i == 0 else "",
        showlegend=(i == 0),
        legendgroup="baseline",
        hovertemplate=f"<b>{y_country}</b><br>Baseline {b_yr}: Rank {int(b_rank)}<extra></extra>",
    ))
    # Latest dot (filled)
    fig2.add_trace(go.Scatter(
        x=[l_rank], y=[y_country],
        mode="markers+text",
        marker=dict(color=col, size=12, symbol="circle"),
        text=[f"{int(l_rank)}"], textposition="bottom center", textfont=dict(size=9),
        name=f"Latest ({l_yr})" if i == 0 else "",
        showlegend=(i == 0),
        legendgroup="latest",
        hovertemplate=f"<b>{y_country}</b><br>Latest {l_yr}: Rank {int(l_rank)}<extra></extra>",
    ))

fig2.update_layout(
    title=dict(
        text="<b>Dumbbell Chart: GDP Per Capita Rank — Baseline vs 2026</b><br>"
             "<sup>Top 15 most improved on GDP/capita rank | Circle = baseline, Filled = latest | Lower rank = better</sup>",
        x=0.5, xanchor="center", font=dict(size=17)
    ),
    xaxis=dict(
        title="GDP Per Capita Rank (1 = best)",
        autorange="reversed",
        gridcolor="#eee", zeroline=False,
    ),
    yaxis=dict(title="", tickfont=dict(size=11)),
    plot_bgcolor="white", paper_bgcolor="white",
    height=550, width=850,
    margin=dict(l=20, r=30, t=100, b=40),
    legend=dict(orientation="h", x=0.5, xanchor="center", y=-0.12),
)
fig_dumbbell = fig2
print("Chart 2 created")

# ══════════════════════════════════════════════════════════════════════════════
# CHART 3 — Heatmap: Top 20 countries × 11 metrics
# ══════════════════════════════════════════════════════════════════════════════
IMP_COLS_ORDERED = [f"{c}_improvement" for c in RANK_COLS]
metric_labels = [METRIC_SHORT[c] for c in RANK_COLS]

heat_countries = top20_improved.sort_values("composite_improvement", ascending=False)["Country"].tolist()
z_vals   = []
text_vals = []
for cntry in heat_countries:
    row = improvement_df[improvement_df["Country"] == cntry].iloc[0]
    row_z, row_t = [], []
    for col in IMP_COLS_ORDERED:
        val = row[col]
        if pd.isna(val):
            row_z.append(None)
            row_t.append("N/A")
        else:
            row_z.append(val)
            row_t.append(f"{val:+.0f}")
    z_vals.append(row_z)
    text_vals.append(row_t)

# diverging colorscale: red=decline, white=neutral, green=improve
abs_max = max(abs(v) for row in z_vals for v in row if v is not None)
cscale = [
    [0.0,  "#c0392b"],
    [0.35, "#f5b7b1"],
    [0.5,  "#f9f9f9"],
    [0.65, "#a9dfbf"],
    [1.0,  "#1e8449"],
]

fig3 = go.Figure(go.Heatmap(
    z=z_vals,
    x=metric_labels,
    y=heat_countries,
    text=text_vals,
    texttemplate="%{text}",
    textfont=dict(size=11),
    colorscale=cscale,
    zmid=0,
    zmin=-abs_max,
    zmax=abs_max,
    colorbar=dict(
        title=dict(text="Rank Improvement<br>(positive = better)", side="right"),
        tickfont=dict(size=11),
    ),
    hoverongaps=False,
    hovertemplate="<b>%{y}</b> — %{x}<br>Improvement: %{z:.1f}<extra></extra>",
))
fig3.update_layout(
    title=dict(
        text="<b>Improvement Heatmap: Top 20 Countries × All 11 Metrics</b><br>"
             "<sup>Green = improved (rank got better), Red = declined | Numbers = rank change</sup>",
        x=0.5, xanchor="center", font=dict(size=17)
    ),
    xaxis=dict(tickangle=-30, tickfont=dict(size=12)),
    yaxis=dict(tickfont=dict(size=11), autorange="reversed"),
    plot_bgcolor="white", paper_bgcolor="white",
    height=600, width=1000,
    margin=dict(l=20, r=30, t=100, b=80),
)
fig_heatmap_improved = fig3
print("Chart 3 created")

# ══════════════════════════════════════════════════════════════════════════════
# CHART 4 — Top 10 Decliners: Horizontal Bar Chart
# ══════════════════════════════════════════════════════════════════════════════
RED_SHADES = ["#c0392b", "#e74c3c", "#e57373", "#ef9a9a", "#ffcdd2",
              "#b71c1c", "#d32f2f", "#f44336", "#ef5350", "#e53935"]

t10d = top10_declined.copy().sort_values("composite_improvement", ascending=False)

fig4 = go.Figure()
for i, (_, row) in enumerate(t10d.iterrows()):
    fig4.add_trace(go.Bar(
        x=[row["composite_improvement"]],
        y=[row["Country"]],
        orientation="h",
        marker_color=RED_SHADES[i % len(RED_SHADES)],
        name=row["Country"],
        showlegend=False,
        text=[f"{row['composite_improvement']:.1f}  ({row['Region']})"],
        textposition="outside",
        textfont=dict(size=11),
        customdata=[[row["Region"], int(row["Baseline_Year"]), int(row["rank_improvement_count"])]],
        hovertemplate=(
            "<b>%{y}</b><br>"
            "Composite Score: %{x:.2f}<br>"
            "Region: %{customdata[0]}<br>"
            "Baseline Year: %{customdata[1]}<br>"
            "Metrics Improved: %{customdata[2]}/11<extra></extra>"
        ),
    ))

fig4.update_layout(
    title=dict(
        text="<b>Top 10 Most Declined Countries (2000–2026)</b><br>"
             "<sup>Composite improvement score — negative = rankings worsened over study period</sup>",
        x=0.5, xanchor="center", font=dict(size=18)
    ),
    xaxis=dict(title="Composite Improvement Score (negative = declined)", gridcolor="#eee"),
    yaxis=dict(title="", tickfont=dict(size=12)),
    plot_bgcolor="white", paper_bgcolor="white",
    height=460, width=860,
    margin=dict(l=20, r=200, t=100, b=40),
)
fig4.update_xaxes(range=[t10d["composite_improvement"].min() * 1.4, 2])
fig_decliners_bar = fig4
print("Chart 4 created")
