
import plotly.graph_objects as go
from plotly.subplots import make_subplots

# ── Config ───────────────────────────────────────────────────────────────────
BASELINE_YEAR = 2019
METRICS = [
    ("Human_Development_Rank", "Human Development"),
    ("Happiness_Rank",         "Happiness"),
    ("GDP_Per_Capita_Rank",    "GDP Per Capita"),
]
COLOR_SCALE  = "RdYlGn_r"
RANK_MIN     = 1
RANK_MAX     = 217
FIGURE_TITLE = f"Global Rankings — Pre-Crisis Baseline ({BASELINE_YEAR})"
FIGURE_WIDTH  = 1400
FIGURE_HEIGHT = 500
SAVE_PATH    = "./map_2019_comparison.html"

# ── Filter to baseline year ───────────────────────────────────────────────────
df_2019 = df[(df['Year'] == BASELINE_YEAR) & (df['ISO3'].notna())].copy()
print(f"Rows for {BASELINE_YEAR}: {len(df_2019)}")

# ── Build 1×3 subplot with geo maps ──────────────────────────────────────────
fig_combo = make_subplots(
    rows=1,
    cols=3,
    subplot_titles=[label for _, label in METRICS],
    specs=[[{"type": "geo"}, {"type": "geo"}, {"type": "geo"}]],
    horizontal_spacing=0.02,
)

geo_defaults = dict(
    showframe=False,
    showcoastlines=True,
    coastlinecolor="lightgray",
    projection_type="natural earth",
    showland=True,
    landcolor="whitesmoke",
    showocean=True,
    oceancolor="aliceblue",
    showcountries=True,
    countrycolor="lightgray",
)

for col_idx, (metric, label) in enumerate(METRICS, start=1):
    d = df_2019[['Country', 'ISO3', metric]].dropna(subset=[metric])
    d[metric] = d[metric].astype(float)

    # Only first panel gets colorbar; they all share same scale
    show_cb = (col_idx == 3)

    trace = go.Choropleth(
        locations=d['ISO3'],
        z=d[metric],
        text=d['Country'],
        hovertemplate=f"<b>%{{text}}</b><br>{label} Rank: %{{z:.0f}}<extra></extra>",
        colorscale=COLOR_SCALE,
        zmin=RANK_MIN,
        zmax=RANK_MAX,
        showscale=show_cb,
        colorbar=dict(
            title="Rank",
            tickvals=[1, 50, 100, 150, 200, 217],
            ticktext=["1<br>(Best)", "50", "100", "150", "200", "217<br>(Worst)"],
            len=0.8,
            x=1.02,
        ) if show_cb else None,
        marker_line_color='white',
        marker_line_width=0.4,
    )
    fig_combo.add_trace(trace, row=1, col=col_idx)

    # Apply geo settings to each subplot
    geo_key = "geo" if col_idx == 1 else f"geo{col_idx}"
    fig_combo.update_layout(**{geo_key: geo_defaults})

# ── Overall layout ────────────────────────────────────────────────────────────
fig_combo.update_layout(
    title=dict(
        text=FIGURE_TITLE,
        font=dict(size=20, family="Arial"),
        x=0.5,
    ),
    width=FIGURE_WIDTH,
    height=FIGURE_HEIGHT,
    margin=dict(l=10, r=80, t=80, b=10),
    paper_bgcolor="white",
)

# Make subplot titles slightly larger
for ann in fig_combo.layout.annotations:
    ann.font.size = 14
    ann.font.family = "Arial"

fig_combo.write_html(SAVE_PATH)
print(f"Saved → {SAVE_PATH}")
fig_combo
