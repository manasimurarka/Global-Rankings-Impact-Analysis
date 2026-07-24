
import pandas as pd
import numpy as np
import plotly.graph_objects as go

# ── Parameters ──────────────────────────────────────────────────────────────
CSV_PATH          = "./global_country_rankings_2000_2026.csv"
GAP_OVERPERFORM   = 20      # decoupling_gap > this → HDI Overperformer
GAP_UNDERPERFORM  = -20     # decoupling_gap < this → HDI Underperformer
FIG_WIDTH         = 900
FIG_HEIGHT        = 700
TOP_N_LABEL       = 8

OVERPERFORMER_LABELS = [
    'Bhutan','Sri Lanka','Nepal','Bolivia','Nicaragua','Viet Nam',
    'Bangladesh','Ethiopia','Tanzania','Tajikistan'
]
UNDERPERFORMER_LABELS = [
    'Qatar','Kuwait','Saudi Arabia','United Arab Emirates','Bahrain',
    'Singapore','Luxembourg','Equatorial Guinea','Russia','Gabon','Nigeria','Angola'
]

REGION_SYMBOLS = {
    'Africa':   'square',
    'Asia':     'circle',
    'Europe':   'diamond',
    'Americas': 'cross',
    'North America': 'cross',
    'South America': 'cross',
    'Oceania':  'star',
}
REGION_COLORS = {
    'Africa':        '#B07D62',
    'Asia':          '#3D5A80',
    'Europe':        '#6B8F71',
    'Americas':      '#8C6A9E',
    'North America': '#8C6A9E',
    'South America': '#C9A227',
    'Oceania':       '#4C8C8C',
}

# ── Load & clean ─────────────────────────────────────────────────────────────
df = pd.read_csv(CSV_PATH)
df.loc[df['Global_Hunger_Rank'] == 1, 'Global_Hunger_Rank'] = np.nan

# ── Compute averages per country ──────────────────────────────────────────────
agg = df.groupby('Country').agg(
    avg_GDP=('GDP_Per_Capita_Rank', 'mean'),
    avg_HDI=('Human_Development_Rank', 'mean'),
    avg_Hap=('Happiness_Rank', 'mean'),
    Region  =('Region', 'first'),
).reset_index()

agg['decoupling_gap'] = agg['avg_GDP'] - agg['avg_HDI']   # + → HDI overperforms GDP
agg['hap_gap']        = agg['avg_GDP'] - agg['avg_Hap']

def classify(g):
    if g > GAP_OVERPERFORM:   return 'HDI Overperformer'
    if g < GAP_UNDERPERFORM:  return 'HDI Underperformer'
    return 'Aligned'

agg['class'] = agg['decoupling_gap'].apply(classify)

# Sort for top labels
over_sorted  = agg[agg['class'] == 'HDI Overperformer'].nlargest(TOP_N_LABEL, 'decoupling_gap')
under_sorted = agg[agg['class'] == 'HDI Underperformer'].nsmallest(TOP_N_LABEL, 'decoupling_gap')
label_set    = set(over_sorted['Country'].tolist() + under_sorted['Country'].tolist())
# Also label the specific named countries from instructions
label_set.update(OVERPERFORMER_LABELS + UNDERPERFORMER_LABELS)

# ── Chart ─────────────────────────────────────────────────────────────────────
fig = go.Figure()

# Diagonal y=x reference line
max_rank = 217
fig.add_trace(go.Scatter(
    x=[1, max_rank], y=[1, max_rank],
    mode='lines',
    line=dict(color='gray', width=1.2, dash='dot'),
    name='Perfect Alignment (y=x)',
    showlegend=True,
))

# Plot each region group
for region, region_df in agg.groupby('Region'):
    sym     = REGION_SYMBOLS.get(region, 'circle')
    col_rgb = REGION_COLORS.get(region, '#888888')
    fig.add_trace(go.Scatter(
        x=region_df['avg_GDP'],
        y=region_df['avg_HDI'],
        mode='markers',
        name=region,
        marker=dict(
            symbol=sym,
            size=8,
            color=region_df['decoupling_gap'],
            colorscale='RdYlGn',
            cmin=-80, cmax=80,
            colorbar=dict(
                title=dict(text='Decoupling Gap<br>(GDP rank − HDI rank)', font=dict(size=10)),
                thickness=12, len=0.6, x=1.01,
            ),
            line=dict(width=0.4, color='white'),
            showscale=(region == list(agg['Region'].unique())[0]),
        ),
        customdata=np.stack([
            region_df['Country'],
            region_df['decoupling_gap'].round(1),
            region_df['avg_GDP'].round(1),
            region_df['avg_HDI'].round(1),
        ], axis=1),
        hovertemplate=(
            "<b>%{customdata[0]}</b><br>"
            "Avg GDP Rank: %{customdata[2]}<br>"
            "Avg HDI Rank: %{customdata[3]}<br>"
            "Decoupling Gap: %{customdata[1]}<br>"
            "<extra></extra>"
        ),
        showlegend=True,
    ))

# Country labels for notable over/underperformers
label_df = agg[agg['Country'].isin(label_set)]
for _, row in label_df.iterrows():
    color = '#2d6a2d' if row['decoupling_gap'] > 0 else '#8b0000'
    fig.add_annotation(
        x=row['avg_GDP'], y=row['avg_HDI'],
        text=row['Country'],
        showarrow=False,
        font=dict(size=8, color=color),
        xshift=5, yshift=5,
    )

# Annotation text for regions of the chart
fig.add_annotation(
    x=55, y=20,
    text="<b>HDI outperforms wealth</b>",
    showarrow=False,
    font=dict(size=11, color='#2d6a2d'),
    xref='x', yref='y',
    bgcolor='rgba(255,255,255,0.7)',
    borderpad=4,
)
fig.add_annotation(
    x=160, y=180,
    text="<b>Wealth outperforms HDI</b>",
    showarrow=False,
    font=dict(size=11, color='#8b0000'),
    xref='x', yref='y',
    bgcolor='rgba(255,255,255,0.7)',
    borderpad=4,
)

fig.update_xaxes(
    title="Average GDP Per Capita Rank (1=highest)",
    range=[0, 220],
    tickvals=[1, 50, 100, 150, 200],
)
fig.update_yaxes(
    title="Average Human Development Rank (1=highest)",
    range=[0, 220],
    tickvals=[1, 50, 100, 150, 200],
)
fig.update_layout(
    title=dict(
        text="<b>GDP vs Human Development Decoupling (2000–2026 avg)</b>",
        x=0.5, xanchor='center', font=dict(size=16),
    ),
    width=FIG_WIDTH, height=FIG_HEIGHT,
    paper_bgcolor='white',
    plot_bgcolor='white',
    legend=dict(
        title='Region',
        font=dict(size=10),
        itemsizing='constant',
        bgcolor='rgba(255,255,255,0.8)',
        bordercolor='#cccccc', borderwidth=1,
    ),
    xaxis=dict(showgrid=True, gridcolor='#eeeeee'),
    yaxis=dict(showgrid=True, gridcolor='#eeeeee'),
    margin=dict(l=60, r=80, t=70, b=60),
)

fig_gdp_hdi = fig
n_over  = (agg['class'] == 'HDI Overperformer').sum()
n_under = (agg['class'] == 'HDI Underperformer').sum()
print(f"Insight 2 chart created: {len(agg)} countries plotted")
print(f"HDI Overperformers: {n_over} | Underperformers: {n_under} | Aligned: {(agg['class']=='Aligned').sum()}")
