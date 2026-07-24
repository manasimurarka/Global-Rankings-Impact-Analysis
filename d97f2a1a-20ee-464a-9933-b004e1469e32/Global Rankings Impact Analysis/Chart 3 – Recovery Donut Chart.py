import plotly.graph_objects as go

# --- Config ---
RECOVERY_COLORS = {
    "Recovered ≤1yr": "#2a9d5c",    # strong green
    "Recovered ≤3yr": "#90c97a",    # light green
    "Recovered ≤5yr": "#e0b84a",    # amber
    "No recovery by 5yr": "#c94040", # red
}

# Category order for display
CATEGORY_ORDER = ["Recovered ≤1yr", "Recovered ≤3yr", "Recovered ≤5yr", "No recovery by 5yr"]

# Counts from top30_with_recovery
cat_series = top30_with_recovery["Recovery_Category"].value_counts()
labels = []
values = []
colors = []
for cat in CATEGORY_ORDER:
    labels.append(cat)
    values.append(cat_series.get(cat, 0))
    colors.append(RECOVERY_COLORS[cat])

fig3 = go.Figure(go.Pie(
    labels=labels,
    values=values,
    hole=0.45,
    marker=dict(colors=colors, line=dict(color="white", width=2)),
    textinfo="label+value+percent",
    textfont=dict(size=13),
    pull=[0.04, 0, 0, 0.04],
    hovertemplate="<b>%{label}</b><br>Countries: %{value}<br>Share: %{percent}<extra></extra>",
))

fig3.update_layout(
    title=dict(
        text="Recovery Categories Across Top-30 Most-Impacted Countries<br>"
             "<sup>Based on GDP Per Capita Rank recovery to 2007 baseline</sup>",
        font=dict(size=15, family="Arial"),
        x=0.5,
        xanchor="center",
    ),
    showlegend=True,
    legend=dict(
        orientation="v",
        x=1.05,
        y=0.5,
        font=dict(size=12),
    ),
    height=500,
    margin=dict(l=40, r=160, t=90, b=40),
    paper_bgcolor="white",
    font=dict(family="Arial"),
    annotations=[dict(
        text="Top 30<br>Countries",
        x=0.5, y=0.5,
        font=dict(size=14, family="Arial", color="dimgray"),
        showarrow=False,
    )],
)

fig_recovery_donut = fig3
fig3.show()
print("Chart 3 created: Recovery donut chart")
