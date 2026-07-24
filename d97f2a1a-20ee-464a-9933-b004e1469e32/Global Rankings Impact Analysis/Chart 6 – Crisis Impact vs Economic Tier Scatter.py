import plotly.graph_objects as go
import numpy as np

# --- Config ---
TIER_LABELS = {
    1: "High Income",
    2: "Upper-Middle",
    3: "Lower-Middle",
    4: "Low Income",
}
TIER_COLORS = {
    1: "#3D5A80",
    2: "#6B8F71",
    3: "#C9A227",
    4: "#9E4A4A",
}
OUTLIER_THRESHOLD = 3.0  # Label countries with impact > this

# Build per-tier jittered scatter
fig6 = go.Figure()

for tier in [1, 2, 3, 4]:
    tier_data = impact_df[impact_df["Economic_Tier"] == tier].copy()
    if tier_data.empty:
        continue
    
    # Jitter x slightly for readability
    np.random.seed(42)
    jitter = np.random.uniform(-0.15, 0.15, len(tier_data))
    x_vals = tier + jitter
    
    # Determine which to label
    outlier_mask = tier_data["crisis_impact_score"] >= OUTLIER_THRESHOLD
    
    # Main scatter (all points)
    fig6.add_trace(go.Scatter(
        x=x_vals,
        y=tier_data["crisis_impact_score"],
        mode="markers",
        marker=dict(
            color=TIER_COLORS[tier],
            size=8,
            opacity=0.65,
            line=dict(color="white", width=0.8),
        ),
        name=TIER_LABELS[tier],
        text=tier_data["Country"],
        customdata=np.stack([tier_data["Region"]], axis=-1),
        hovertemplate=(
            "<b>%{text}</b><br>"
            "Tier: " + TIER_LABELS[tier] + "<br>"
            "Region: %{customdata[0]}<br>"
            "Impact Score: %{y:.2f}<extra></extra>"
        ),
    ))
    
    # Add text labels for notable outliers
    if outlier_mask.any():
        outlier_data = tier_data[outlier_mask]
        outlier_jitter = jitter[outlier_mask.values]
        outlier_x = tier + outlier_jitter
        
        for xv, yv, name in zip(outlier_x, outlier_data["crisis_impact_score"], outlier_data["Country"]):
            short_name = name.replace(", Fed. Rep.", "").replace(" (Dutch part)", "")
            fig6.add_annotation(
                x=xv,
                y=yv,
                text=short_name,
                showarrow=True,
                arrowhead=2,
                arrowwidth=1,
                arrowcolor="dimgray",
                font=dict(size=9, color="dimgray"),
                ax=30 if xv < 2.5 else -30,
                ay=-20,
                bgcolor="rgba(255,255,255,0.75)",
            )

# Add mean line per tier
for tier in [1, 2, 3, 4]:
    tier_data = impact_df[impact_df["Economic_Tier"] == tier]
    if not tier_data.empty:
        mean_val = tier_data["crisis_impact_score"].mean()
        fig6.add_shape(
            type="line",
            x0=tier - 0.3, x1=tier + 0.3,
            y0=mean_val, y1=mean_val,
            line=dict(color=TIER_COLORS[tier], width=2.5, dash="dash"),
        )

fig6.update_layout(
    title=dict(
        text="Crisis Impact by Economic Development Level<br>"
             "<sup>Dashed horizontal bars = tier mean; labeled points = notable outliers (score ≥ 3)</sup>",
        font=dict(size=14, family="Arial"),
        x=0.5,
        xanchor="center",
    ),
    xaxis=dict(
        title="Economic Tier",
        tickvals=[1, 2, 3, 4],
        ticktext=["1 – High Income", "2 – Upper-Middle", "3 – Lower-Middle", "4 – Low Income"],
        gridcolor="lightgrey",
        range=[0.5, 4.5],
    ),
    yaxis=dict(
        title="Composite Crisis Impact Score",
        gridcolor="lightgrey",
    ),
    legend=dict(title="Economic Tier", font=dict(size=11)),
    height=580,
    margin=dict(l=60, r=60, t=100, b=80),
    plot_bgcolor="white",
    paper_bgcolor="white",
    font=dict(family="Arial", size=12),
)

fig_scatter_tier = fig6
fig6.show()
print("Chart 6 created: Scatter plot — crisis impact vs economic tier")
