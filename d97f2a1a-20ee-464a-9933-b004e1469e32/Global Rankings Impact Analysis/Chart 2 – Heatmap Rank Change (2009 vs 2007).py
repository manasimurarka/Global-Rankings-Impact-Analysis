import plotly.graph_objects as go
import numpy as np

# --- Config ---
FOCUS_METRICS = [
    "GDP_Per_Capita_Rank",
    "Happiness_Rank",
    "Human_Development_Rank",
    "Corruption_Perception_Rank",
    "Democracy_Rank",
]
METRIC_LABELS = {
    "GDP_Per_Capita_Rank": "GDP Per Capita",
    "Happiness_Rank": "Happiness",
    "Human_Development_Rank": "Human Dev.",
    "Corruption_Perception_Rank": "Corruption Perc.",
    "Democracy_Rank": "Democracy",
}

# Top 20 countries (ordered by impact score, highest first)
top20_countries = top20.sort_values("crisis_impact_score", ascending=False)["Country"].tolist()

# Build the heatmap matrix: rank_2009 - rank_2007 for each metric
heatmap_data = []
for country in top20_countries:
    row_vals = []
    country_data_2007 = df[(df["Country"] == country) & (df["Year"] == 2007)]
    country_data_2009 = df[(df["Country"] == country) & (df["Year"] == 2009)]
    
    for metric in FOCUS_METRICS:
        if country_data_2007.empty or country_data_2009.empty:
            row_vals.append(np.nan)
        else:
            r2007 = country_data_2007[metric].values[0]
            r2009 = country_data_2009[metric].values[0]
            row_vals.append(r2009 - r2007)
    heatmap_data.append(row_vals)

z = np.array(heatmap_data)
x_labels = [METRIC_LABELS[m] for m in FOCUS_METRICS]
y_labels = top20_countries

# Symmetric colorscale centered at 0
abs_max = np.nanmax(np.abs(z))

# Custom diverging colorscale: green (improving) → white → red (worsening)
colorscale = [
    [0.0, "#1a7a4a"],     # strong green = big improvement
    [0.3, "#6dbf8f"],
    [0.5, "#f7f7f7"],     # white = no change
    [0.7, "#e8705a"],
    [1.0, "#9e1a1a"],     # dark red = big worsening
]

text_vals = []
for row in z:
    text_row = []
    for v in row:
        if np.isnan(v):
            text_row.append("N/A")
        elif v > 0:
            text_row.append(f"+{int(v)}")
        else:
            text_row.append(str(int(v)))
    text_vals.append(text_row)

fig2 = go.Figure(go.Heatmap(
    z=z,
    x=x_labels,
    y=y_labels,
    colorscale=colorscale,
    zmid=0,
    zmin=-abs_max,
    zmax=abs_max,
    text=text_vals,
    texttemplate="%{text}",
    colorbar=dict(
        title="Rank Change<br>(+= worse)",
        thickness=15,
        len=0.8,
    ),
))

fig2.update_layout(
    title=dict(
        text="Rank Change After 2008 Crisis (2009 vs 2007 baseline)",
        font=dict(size=15, family="Arial"),
        x=0.5,
        xanchor="center",
    ),
    xaxis=dict(side="bottom", title="", tickfont=dict(size=11)),
    yaxis=dict(
        title="",
        autorange="reversed",
        tickfont=dict(size=11),
    ),
    height=650,
    margin=dict(l=180, r=80, t=70, b=60),
    plot_bgcolor="white",
    paper_bgcolor="white",
    font=dict(family="Arial", size=12),
)

fig_heatmap = fig2
fig2.show()
print("Chart 2 created: Heatmap")
