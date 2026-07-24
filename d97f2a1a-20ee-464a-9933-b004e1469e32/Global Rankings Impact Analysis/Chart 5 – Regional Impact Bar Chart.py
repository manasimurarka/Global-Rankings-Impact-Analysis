import plotly.graph_objects as go
import numpy as np

# --- Config ---
REGION_COLORS = {
    "Africa": "#B07D62",
    "Asia": "#3D5A80",
    "Europe": "#8C6A9E",
    "North America": "#4C8C8C",
    "South America": "#C9A227",
    "Oceania": "#6B8F71",
}

# Average composite impact by region — all countries
region_avg = (
    impact_df.groupby("Region")["crisis_impact_score"]
    .agg(["mean", "count", "std"])
    .reset_index()
)
region_avg.columns = ["Region", "avg_impact", "n_countries", "std_impact"]
region_avg["se"] = region_avg["std_impact"] / np.sqrt(region_avg["n_countries"])
region_avg = region_avg.sort_values("avg_impact", ascending=True)

bar_colors = [REGION_COLORS.get(r, "#5A5A5A") for r in region_avg["Region"]]

fig5 = go.Figure()

fig5.add_trace(go.Bar(
    x=region_avg["avg_impact"],
    y=region_avg["Region"],
    orientation="h",
    marker_color=bar_colors,
    marker_line=dict(color="white", width=0.5),
    error_x=dict(
        type="data",
        array=region_avg["se"],
        visible=True,
        color="dimgray",
        thickness=2,
    ),
    text=[
        f"{v:.2f} (n={n})"
        for v, n in zip(region_avg["avg_impact"], region_avg["n_countries"])
    ],
    textposition="outside",
    hovertemplate=(
        "<b>%{y}</b><br>"
        "Avg Impact: %{x:.2f}<br>"
        "<extra></extra>"
    ),
))

fig5.update_layout(
    title=dict(
        text="Average Composite Crisis Impact Score by Region<br>"
             "<sup>Which region was hit hardest by the 2008 Financial Crisis? (error bars = ±1 SE)</sup>",
        font=dict(size=14, family="Arial"),
        x=0.5,
        xanchor="center",
    ),
    xaxis=dict(
        title="Avg Composite Crisis Impact Score",
        gridcolor="lightgrey",
        range=[0, region_avg["avg_impact"].max() * 1.35],
    ),
    yaxis_title="",
    height=450,
    margin=dict(l=120, r=80, t=100, b=60),
    plot_bgcolor="white",
    paper_bgcolor="white",
    font=dict(family="Arial", size=12),
)

fig_region_bar = fig5
fig5.show()
print("Chart 5 created: Regional impact bar chart")
print("\nRegion ranking (all countries):")
print(region_avg.sort_values("avg_impact", ascending=False)[["Region", "avg_impact", "n_countries"]].to_string())
