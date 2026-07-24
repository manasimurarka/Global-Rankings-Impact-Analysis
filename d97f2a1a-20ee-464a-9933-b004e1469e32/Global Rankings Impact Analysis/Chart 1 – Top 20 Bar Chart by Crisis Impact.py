import plotly.express as px
import plotly.graph_objects as go

# --- Config ---
REGION_COLORS = {
    "Africa": "#B07D62",
    "Asia": "#3D5A80",
    "Europe": "#8C6A9E",
    "North America": "#4C8C8C",
    "South America": "#C9A227",
    "Oceania": "#6B8F71",
}

# --- Chart 1: Top 20 countries by composite crisis impact score, colored by region ---
top20_sorted = top20.sort_values("crisis_impact_score", ascending=True).copy()

# Map colors manually to avoid plotly groupby issue with custom color_discrete_map
bar_colors = [REGION_COLORS.get(r, "#5A5A5A") for r in top20_sorted["Region"]]

fig1 = go.Figure(go.Bar(
    x=top20_sorted["crisis_impact_score"],
    y=top20_sorted["Country"],
    orientation="h",
    marker_color=bar_colors,
    text=[f"{v:.1f}" for v in top20_sorted["crisis_impact_score"]],
    textposition="outside",
))

# Add a legend manually via invisible scatter traces
added_regions = set()
for region, color in REGION_COLORS.items():
    if region in top20_sorted["Region"].values:
        fig1.add_trace(go.Scatter(
            x=[None], y=[None],
            mode="markers",
            marker=dict(color=color, size=10, symbol="square"),
            name=region,
            showlegend=True,
        ))

fig1.update_layout(
    title=dict(
        text="Top 20 Countries by Composite Crisis Impact Score<br><sup>2008 Financial Crisis — higher score = worse impact</sup>",
        font=dict(size=15, family="Arial"),
        x=0.5,
        xanchor="center",
    ),
    xaxis_title="Composite Crisis Impact Score",
    yaxis_title="",
    legend_title="Region",
    height=620,
    margin=dict(l=200, r=80, t=90, b=60),
    plot_bgcolor="white",
    paper_bgcolor="white",
    font=dict(family="Arial", size=12),
    xaxis=dict(gridcolor="lightgrey"),
)

fig_bar_top20 = fig1
fig1.show()
print("Chart 1 created: Top 20 Bar Chart")
