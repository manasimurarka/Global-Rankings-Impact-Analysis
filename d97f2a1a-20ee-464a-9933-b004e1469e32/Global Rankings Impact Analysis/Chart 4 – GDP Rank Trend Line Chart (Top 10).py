import plotly.graph_objects as go

# --- Config ---
GDP_METRIC = "GDP_Per_Capita_Rank"
LINE_YEARS = list(range(2005, 2016))  # 2005–2015
CRISIS_LINE_YEAR = 2008

# Color palette for 10 lines (muted, distinguishable)
LINE_COLORS = [
    "#3D5A80", "#B07D62", "#6B8F71", "#8C6A9E", "#C9A227",
    "#4C8C8C", "#9E4A4A", "#5A5A5A", "#5B7FA6", "#D4856A",
]

# Build line data
df_line = df[(df["Year"].isin(LINE_YEARS)) & (df["Country"].isin(top10_countries))].copy()

fig4 = go.Figure()

for i, country in enumerate(top10_countries):
    c_data = df_line[df_line["Country"] == country].sort_values("Year")
    color = LINE_COLORS[i % len(LINE_COLORS)]
    
    # Shorten long country names for legend
    short_name = country.replace(", Fed. Rep.", "").replace(" (Dutch part)", "")
    
    fig4.add_trace(go.Scatter(
        x=c_data["Year"],
        y=c_data[GDP_METRIC],
        name=short_name,
        mode="lines+markers",
        line=dict(color=color, width=2.5),
        marker=dict(size=6, color=color),
        hovertemplate=f"<b>{short_name}</b><br>Year: %{{x}}<br>GDP Rank: %{{y}}<extra></extra>",
    ))

# Add vertical dashed line at 2008
fig4.add_vline(
    x=CRISIS_LINE_YEAR,
    line_width=2,
    line_dash="dash",
    line_color="#9E4A4A",
    annotation_text="2008 Crisis",
    annotation_position="top right",
    annotation=dict(
        text="2008 Crisis",
        font=dict(size=12, color="#9E4A4A", family="Arial"),
        showarrow=False,
        yanchor="bottom",
    ),
)

# Invert Y-axis: rank 1 (best) at top, rank 217 (worst) at bottom
fig4.update_yaxes(autorange="reversed")

fig4.update_layout(
    title=dict(
        text="GDP Per Capita Rank Trends: Top 10 Most-Impacted Countries (2005–2015)<br>"
             "<sup>Y-axis inverted: rank 1 (best) at top — upward trend = improvement</sup>",
        font=dict(size=14, family="Arial"),
        x=0.5,
        xanchor="center",
    ),
    xaxis=dict(
        title="Year",
        tickmode="linear",
        tick0=2005,
        dtick=1,
        gridcolor="lightgrey",
    ),
    yaxis=dict(
        title="GDP Per Capita Rank (1=best, 217=worst)",
        gridcolor="lightgrey",
    ),
    legend=dict(
        title="Country",
        orientation="v",
        x=1.02,
        y=0.98,
        font=dict(size=11),
    ),
    height=560,
    margin=dict(l=60, r=160, t=100, b=60),
    plot_bgcolor="white",
    paper_bgcolor="white",
    font=dict(family="Arial", size=12),
)

fig_line_gdp = fig4
fig4.show()
print("Chart 4 created: GDP rank trend line chart")
