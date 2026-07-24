import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import random

# ── Parameters ────────────────────────────────────────────────────────────────
RANK_COLS = [
    "Happiness_Rank", "Global_Hunger_Rank", "Human_Development_Rank",
    "GDP_Per_Capita_Rank", "Life_Expectancy_Rank", "Corruption_Perception_Rank",
    "Democracy_Rank", "Gini_Rank", "Press_Freedom_Rank",
    "Global_Peace_Rank", "Environmental_Performance_Rank"
]
IMP_COLS = [f"imp_{c}" for c in RANK_COLS]

METRIC_SHORT = {
    "Happiness_Rank":                "Happiness",
    "Global_Hunger_Rank":            "Hunger",
    "Human_Development_Rank":        "HDI",
    "GDP_Per_Capita_Rank":           "GDP/Cap",
    "Life_Expectancy_Rank":          "Life Exp.",
    "Corruption_Perception_Rank":    "Corruption",
    "Democracy_Rank":                "Democracy",
    "Gini_Rank":                     "Gini",
    "Press_Freedom_Rank":            "Press Free.",
    "Global_Peace_Rank":             "Peace",
    "Environmental_Performance_Rank":"Environment",
}
METRIC_LABELS = [METRIC_SHORT[c] for c in RANK_COLS]

TIER_LABELS = {1: "High Income", 2: "Upper-Middle", 3: "Lower-Middle", 4: "Low Income"}
TIER_COLORS = {
    1: "#3D5A80",   # slate blue
    2: "#6B8F71",   # sage
    3: "#C9A227",   # ochre
    4: "#9E4A4A",   # brick
}

TOP_N_BAR      = 15
BOTTOM_N_BAR   = 5
TOP_N_TRAJ     = 10
CRISIS_YEAR    = 2008
PANDEMIC_YEAR  = 2020
CSV_PATH       = "./global_country_rankings_2000_2026.csv"
REGION_FILTER  = "Africa"
LATEST_YEAR    = 2026
MIN_METRICS    = 3

# ── Reload raw data (needed for trajectory charts) ────────────────────────────
df_raw = pd.read_csv(CSV_PATH)
df_raw.loc[df_raw["Global_Hunger_Rank"] == 1, "Global_Hunger_Rank"] = np.nan
df_africa_raw = df_raw[df_raw["Region"] == REGION_FILTER].copy()

# ── Ensure Tier_Label column on africa_composite ─────────────────────────────
africa_composite["Tier_Label"] = africa_composite["Economic_Tier"].map(TIER_LABELS)

top15 = africa_composite.head(TOP_N_BAR).copy()
bot5  = africa_composite.tail(BOTTOM_N_BAR).sort_values("composite_score").copy()

# ═══════════════════════════════════════════════════════════════════════════════
# CHART 1 – Top 15 Improvers & Bottom 5 Decliners (horizontal bar)
# ═══════════════════════════════════════════════════════════════════════════════
fig1 = make_subplots(
    rows=1, cols=2,
    subplot_titles=["Top 15 Improvers", "Bottom 5 Decliners"],
    horizontal_spacing=0.18
)

added_legend = set()
for i, (_, row) in enumerate(top15.iterrows()):
    t_color = TIER_COLORS[row["Economic_Tier"]]
    tier_lbl = TIER_LABELS[row["Economic_Tier"]]
    show_leg = tier_lbl not in added_legend
    if show_leg:
        added_legend.add(tier_lbl)
    fig1.add_trace(go.Bar(
        x=[row["composite_score"]],
        y=[row["Country"]],
        orientation="h",
        marker_color=t_color,
        text=[f"{row['composite_score']:.2f}"],
        textposition="outside",
        name=tier_lbl,
        legendgroup=tier_lbl,
        showlegend=show_leg,
        hovertemplate=(
            f"<b>{row['Country']}</b><br>"
            f"Tier: {tier_lbl}<br>"
            f"Composite: {row['composite_score']:.2f}<extra></extra>"
        )
    ), row=1, col=1)

for i, (_, row) in enumerate(bot5.iterrows()):
    t_color = TIER_COLORS[row["Economic_Tier"]]
    tier_lbl = TIER_LABELS[row["Economic_Tier"]]
    show_leg = tier_lbl not in added_legend
    if show_leg:
        added_legend.add(tier_lbl)
    fig1.add_trace(go.Bar(
        x=[row["composite_score"]],
        y=[row["Country"]],
        orientation="h",
        marker_color=t_color,
        text=[f"{row['composite_score']:.2f}"],
        textposition="outside",
        name=tier_lbl,
        legendgroup=tier_lbl,
        showlegend=show_leg,
        hovertemplate=(
            f"<b>{row['Country']}</b><br>"
            f"Tier: {tier_lbl}<br>"
            f"Composite: {row['composite_score']:.2f}<extra></extra>"
        )
    ), row=1, col=2)

fig1.update_layout(
    title_text="Most Improved African Countries (2000–2026): Composite Score",
    title_font_size=17,
    height=620,
    showlegend=True,
    plot_bgcolor="white",
    paper_bgcolor="white",
    legend_title_text="Income Tier",
    font=dict(family="Arial, Helvetica, sans-serif"),
    bargap=0.25,
)
fig1.update_xaxes(showgrid=True, gridcolor="#e8e8e8", zeroline=True, zerolinecolor="#aaa")
fig1.update_yaxes(automargin=True)

fig_africa_bar = fig1
fig_africa_bar.show()
print("Chart 1 created")

# ═══════════════════════════════════════════════════════════════════════════════
# CHART 2 – Heatmap: All African Countries × 11 Metrics
# ═══════════════════════════════════════════════════════════════════════════════
heat_countries = africa_composite["Country"].tolist()
z_vals, text_vals = [], []
for _, row in africa_composite.iterrows():
    row_z, row_t = [], []
    for col in RANK_COLS:
        val = row[f"imp_{col}"]
        if pd.notna(val):
            row_z.append(float(val))
            row_t.append(f"{val:.1f}")
        else:
            row_z.append(None)
            row_t.append("")
    z_vals.append(row_z)
    text_vals.append(row_t)

abs_max = max(abs(v) for row in z_vals for v in row if v is not None)

fig2 = go.Figure(go.Heatmap(
    z=z_vals,
    x=METRIC_LABELS,
    y=heat_countries,
    text=text_vals,
    texttemplate="%{text}",
    textfont_size=9,
    colorscale="RdYlGn",
    zmid=0,
    zmin=-abs_max,
    zmax=abs_max,
    colorbar=dict(title="Rank<br>Change", tickfont_size=11),
    hovertemplate="<b>%{y}</b><br>Metric: %{x}<br>Change: %{z:.1f}<extra></extra>",
))
fig2.update_layout(
    title_text="Africa: Rank Change per Metric (2000 → 2026)",
    title_font_size=17,
    height=max(600, len(heat_countries) * 16 + 120),
    xaxis=dict(tickangle=-35, tickfont_size=11),
    yaxis=dict(tickfont_size=10, autorange="reversed"),
    plot_bgcolor="white",
    paper_bgcolor="white",
    font=dict(family="Arial, Helvetica, sans-serif"),
    margin=dict(l=150, r=80, t=70, b=100),
)
fig_africa_heatmap = fig2
fig_africa_heatmap.show()
print("Chart 2 created")

# ═══════════════════════════════════════════════════════════════════════════════
# CHART 3 – Trajectory Lines: Top 10 Improvers
# ═══════════════════════════════════════════════════════════════════════════════
TOP10_COUNTRIES = africa_composite["Country"].head(TOP_N_TRAJ).tolist()
ALL_YEARS = sorted(df_africa_raw["Year"].unique())

LINE_COLORS = ["#3D5A80","#B07D62","#6B8F71","#8C6A9E","#C9A227",
               "#4C8C8C","#9E4A4A","#5A5A5A","#2daf5e","#d97f3a"]

fig3 = go.Figure()

for i, cntry in enumerate(TOP10_COUNTRIES):
    cntry_df = df_africa_raw[df_africa_raw["Country"] == cntry].sort_values("Year")
    years_traj, avg_ranks = [], []
    for yr, yr_grp in cntry_df.groupby("Year"):
        vals = [yr_grp[c].values[0] for c in RANK_COLS if pd.notna(yr_grp[c].values[0])]
        if len(vals) >= MIN_METRICS:
            years_traj.append(yr)
            avg_ranks.append(np.mean(vals))

    if len(years_traj) < 2:
        continue

    fig3.add_trace(go.Scatter(
        x=years_traj, y=avg_ranks,
        mode="lines+markers",
        name=cntry,
        line=dict(color=LINE_COLORS[i % len(LINE_COLORS)], width=2),
        marker=dict(size=5),
        hovertemplate=f"<b>{cntry}</b><br>Year: %{{x}}<br>Avg Rank: %{{y:.1f}}<extra></extra>",
    ))

for yr_mark, yr_label, yr_color in [
    (CRISIS_YEAR, "2008 Crisis", "#888"),
    (PANDEMIC_YEAR, "2020 COVID", "#c0392b"),
]:
    fig3.add_vline(
        x=yr_mark,
        line_dash="dash",
        line_color=yr_color,
        line_width=1.5,
        annotation_text=yr_label,
        annotation_position="top right",
        annotation_font_size=10,
        annotation_font_color=yr_color,
    )

fig3.update_layout(
    title_text="Top 10 African Improvers: Multi-Metric Average Rank Trajectory",
    title_font_size=16,
    xaxis_title="Year",
    yaxis_title="Average Rank (lower = better)",
    yaxis_autorange="reversed",
    height=520,
    plot_bgcolor="white",
    paper_bgcolor="white",
    font=dict(family="Arial, Helvetica, sans-serif"),
    legend=dict(title="Country", font_size=11),
    xaxis=dict(showgrid=True, gridcolor="#e8e8e8"),
    yaxis=dict(showgrid=True, gridcolor="#e8e8e8"),
)
fig_africa_trajectory = fig3
fig_africa_trajectory.show()
print("Chart 3 created")

# ═══════════════════════════════════════════════════════════════════════════════
# CHART 4 – Economic Tier Breakdown (bar + jitter via strip chart)
# ═══════════════════════════════════════════════════════════════════════════════
random.seed(42)
np.random.seed(42)

fig4 = go.Figure()

tier_summary = []
for tier_val in sorted(TIER_LABELS.keys()):
    t_df = africa_composite[africa_composite["Economic_Tier"] == tier_val]
    if len(t_df) == 0:
        continue
    tier_lbl  = TIER_LABELS[tier_val]
    t_color   = TIER_COLORS[tier_val]
    avg_comp  = t_df["composite_score"].mean()
    n_impr    = (t_df["composite_score"] > 0).sum()
    n_decl    = (t_df["composite_score"] <= 0).sum()
    tier_summary.append((tier_lbl, avg_comp, n_impr, n_decl, t_color, tier_val))

# Bars for average
fig4.add_trace(go.Bar(
    x=[t[0] for t in tier_summary],
    y=[t[1] for t in tier_summary],
    marker_color=[t[4] for t in tier_summary],
    marker_opacity=0.5,
    name="Avg Composite",
    text=[f"Avg: {t[1]:.2f}<br>↑{t[2]} / ↓{t[3]}" for t in tier_summary],
    textposition="outside",
    hovertemplate="<b>%{x}</b><br>Avg: %{y:.2f}<extra></extra>",
))

# Individual dots with manual jitter (x-positions are categorical, use numeric positions)
tier_x_positions = {t[0]: idx for idx, t in enumerate(tier_summary)}
for tier_lbl, avg_comp, n_impr, n_decl, t_color, tier_val in tier_summary:
    t_df = africa_composite[africa_composite["Economic_Tier"] == tier_val]
    n = len(t_df)
    # Create jittered x values using numeric positions
    x_center = tier_x_positions[tier_lbl]
    x_jittered = [x_center + np.random.uniform(-0.2, 0.2) for _ in range(n)]

    fig4.add_trace(go.Scatter(
        x=t_df["Tier_Label"].tolist(),
        y=t_df["composite_score"].tolist(),
        mode="markers",
        marker=dict(
            color=t_color,
            size=9,
            opacity=0.85,
            line=dict(color="white", width=0.8),
        ),
        name=tier_lbl,
        showlegend=False,
        text=t_df["Country"].tolist(),
        hovertemplate="<b>%{text}</b><br>Composite: %{y:.2f}<extra></extra>",
    ))

fig4.add_hline(y=0, line_dash="dot", line_color="#aaa", line_width=1)

fig4.update_layout(
    title_text="Africa Improvement by Income Tier (2000–2026)",
    title_font_size=17,
    xaxis_title="Income Tier",
    yaxis_title="Composite Improvement Score",
    height=560,
    plot_bgcolor="white",
    paper_bgcolor="white",
    font=dict(family="Arial, Helvetica, sans-serif"),
    barmode="overlay",
    showlegend=False,
    xaxis=dict(showgrid=False),
    yaxis=dict(showgrid=True, gridcolor="#e8e8e8", zeroline=False),
)
fig_africa_tier = fig4
fig_africa_tier.show()
print("Chart 4 created")

# ═══════════════════════════════════════════════════════════════════════════════
# CHART 5 – Choropleth Map of Africa
# ═══════════════════════════════════════════════════════════════════════════════
ISO3_AFRICA = {
    "Algeria": "DZA", "Angola": "AGO", "Benin": "BEN", "Botswana": "BWA",
    "Burkina Faso": "BFA", "Burundi": "BDI", "Cabo Verde": "CPV",
    "Cameroon": "CMR", "Central African Republic": "CAF", "Chad": "TCD",
    "Comoros": "COM", "Congo, Dem. Rep.": "COD", "Congo, Rep.": "COG",
    "Côte d'Ivoire": "CIV", "Cote d'Ivoire": "CIV", "Djibouti": "DJI",
    "Egypt": "EGY", "Equatorial Guinea": "GNQ", "Eritrea": "ERI",
    "Eswatini": "SWZ", "Swaziland": "SWZ", "Ethiopia": "ETH",
    "Gabon": "GAB", "Gambia": "GMB", "Gambia, The": "GMB",
    "Ghana": "GHA", "Guinea": "GIN", "Guinea-Bissau": "GNB",
    "Kenya": "KEN", "Lesotho": "LSO", "Liberia": "LBR", "Libya": "LBY",
    "Madagascar": "MDG", "Malawi": "MWI", "Mali": "MLI", "Mauritius": "MUS",
    "Morocco": "MAR", "Mozambique": "MOZ", "Namibia": "NAM", "Niger": "NER",
    "Nigeria": "NGA", "Rwanda": "RWA", "Sao Tome and Principe": "STP",
    "Senegal": "SEN", "Seychelles": "SYC", "Sierra Leone": "SLE",
    "Somalia": "SOM", "Somalia, Fed. Rep.": "SOM", "South Africa": "ZAF",
    "Sudan": "SDN", "Tanzania": "TZA", "Togo": "TGO", "Tunisia": "TUN",
    "Uganda": "UGA", "Zambia": "ZMB", "Zimbabwe": "ZWE",
}

unmapped = []
map_df = africa_composite.copy()
map_df["iso3"] = map_df["Country"].map(ISO3_AFRICA)
unmapped = map_df[map_df["iso3"].isna()]["Country"].tolist()
if unmapped:
    print(f"Countries without ISO-3 mapping (will appear grey on map): {unmapped}")
map_df = map_df.dropna(subset=["iso3"])

max_abs = map_df["composite_score"].abs().max()

fig5 = go.Figure(go.Choropleth(
    locations=map_df["iso3"],
    z=map_df["composite_score"],
    locationmode="ISO-3",
    colorscale=[
        [0.0, "#8B0000"], [0.35, "#f46d43"], [0.45, "#fee08b"],
        [0.5, "#ffffff"], [0.55, "#d9ef8b"], [0.65, "#66bd63"], [1.0, "#2d6a2d"],
    ],
    zmid=0,
    zmin=-max_abs,
    zmax=max_abs,
    colorbar=dict(title="Composite<br>Score", thickness=12, len=0.6),
    customdata=np.stack([map_df["Country"], map_df["composite_score"].round(2)], axis=1),
    hovertemplate="<b>%{customdata[0]}</b><br>Composite: %{customdata[1]}<extra></extra>",
    marker_line_color="white",
    marker_line_width=0.4,
))

fig5.update_layout(
    title_text="Africa Most Improved Countries Map (2000–2026)",
    title_font_size=16,
    geo=dict(
        scope="africa",
        showframe=False,
        showcoastlines=True,
        projection_type="mercator",
        coastlinecolor="#cccccc",
        landcolor="#f5f5f5",
        showocean=True, oceancolor="#eaf4fb",
        bgcolor="white",
    ),
    height=680,
    paper_bgcolor="white",
    margin=dict(l=0, r=80, t=60, b=0),
)
fig_africa_map = fig5

print(f"Countries in map: {len(map_df)}")
print("Chart 5 created")

# ── Top 2 improved metrics per country ───────────────────────────────────────
top2_metrics = {}
for _, row in africa_composite.head(10).iterrows():
    metric_vals = {c: row[f"imp_{c}"] for c in RANK_COLS if pd.notna(row[f"imp_{c}"])}
    top2 = sorted(metric_vals.items(), key=lambda x: -x[1])[:2]
    top2_metrics[row["Country"]] = [METRIC_SHORT[m] for m, _ in top2]

print("\nAll 5 Africa charts created successfully.")
