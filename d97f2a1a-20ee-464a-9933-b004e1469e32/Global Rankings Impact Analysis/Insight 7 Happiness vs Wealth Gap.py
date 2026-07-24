
import pandas as pd
import numpy as np
import plotly.graph_objects as go

# ── Parameters ──────────────────────────────────────────────────────────────
CSV_PATH       = "./global_country_rankings_2000_2026.csv"
MIN_YEARS      = 5        # min non-null years for both metrics
TOP_N          = 15       # number of "above" and "below" countries to show
FIG_WIDTH      = 1000
FIG_HEIGHT     = 750

GDP_COL     = 'GDP_Per_Capita_Rank'
HAP_COL     = 'Happiness_Rank'

REGION_COLORS = {
    'Africa':        '#B07D62',
    'Asia':          '#3D5A80',
    'Europe':        '#6B8F71',
    'North America': '#8C6A9E',
    'South America': '#C9A227',
    'Oceania':       '#4C8C8C',
    'Americas':      '#8C6A9E',
}

# Notable extreme countries for annotation
ANNOTATE_ABOVE = 'Costa Rica'   # positive gap champ
ANNOTATE_BELOW = 'Singapore'    # negative gap champ

# ── Load & clean ─────────────────────────────────────────────────────────────
df = pd.read_csv(CSV_PATH)
df.loc[df['Global_Hunger_Rank'] == 1, 'Global_Hunger_Rank'] = np.nan

# ── Compute avg ranks per country ────────────────────────────────────────────
records = []
for country, grp in df.groupby('Country'):
    gdp_vals = grp[GDP_COL].dropna()
    hap_vals = grp[HAP_COL].dropna()
    if len(gdp_vals) < MIN_YEARS or len(hap_vals) < MIN_YEARS:
        continue
    region = grp['Region'].iloc[0]
    avg_gdp = gdp_vals.mean()
    avg_hap = hap_vals.mean()
    gap = avg_gdp - avg_hap   # positive = happier than rich
    records.append({
        'Country': country,
        'avg_gdp': round(avg_gdp, 1),
        'avg_hap': round(avg_hap, 1),
        'happiness_gap': round(gap, 1),
        'Region': region,
    })

gap_df = pd.DataFrame(records)

# Split above vs below
above = gap_df[gap_df['happiness_gap'] > 0].nlargest(TOP_N, 'happiness_gap').copy()
below = gap_df[gap_df['happiness_gap'] < 0].nsmallest(TOP_N, 'happiness_gap').copy()

# Combine and sort for diverging bar
above['side'] = 'above'
below['side'] = 'below'
plot_df = pd.concat([below.sort_values('happiness_gap'), above.sort_values('happiness_gap')], ignore_index=True)

# Assign colors by region
bar_colors = [REGION_COLORS.get(r, '#888888') for r in plot_df['Region']]

# Make a color per bar: green for above, red for below
bar_colors_gb = ['#2d6a2d' if g > 0 else '#8B0000' for g in plot_df['happiness_gap']]
# But also color by region with transparency overlay
# Final decision: use region color with green/red saturation based on side
# We'll use green shades for above and red/orange shades for below, but differentiated by region opacity
region_ordered = ['Africa','Asia','Europe','North America','South America','Oceania','Americas']

# ── Chart ─────────────────────────────────────────────────────────────────────
fig = go.Figure()

# We'll do one trace per region for legend, but all bars in one layout
added_regions = set()
for _, row in plot_df.iterrows():
    reg = row['Region']
    base_color = REGION_COLORS.get(reg, '#888888')
    # Shade by above/below
    bar_color = base_color
    show_leg  = reg not in added_regions
    added_regions.add(reg)

    gap_val = row['happiness_gap']
    # Build hover text
    hover_txt = (
        f"<b>{row['Country']}</b><br>"
        f"Region: {reg}<br>"
        f"Happiness Gap: {gap_val:+.1f}<br>"
        f"(Avg GDP Rank: {row['avg_gdp']:.0f} | Avg Happiness Rank: {row['avg_hap']:.0f})"
    )

    fig.add_trace(go.Bar(
        x=[gap_val],
        y=[row['Country']],
        orientation='h',
        marker_color=bar_color,
        opacity=0.88,
        name=reg,
        legendgroup=reg,
        showlegend=show_leg,
        hovertext=hover_txt,
        hoverinfo='text',
    ))

# Zero reference line
fig.add_vline(x=0, line_color='black', line_width=1.5)

# Region separator line between below and above
# Add subtle annotation dividers
fig.add_hrect(
    y0=TOP_N - 0.5, y1=TOP_N + 0.5,
    fillcolor='rgba(200,200,200,0.3)',
    line_width=0,
)

# Annotations for extremes
# Find Costa Rica and Singapore
for ann_country, note_text, xanchor, xshift in [
    (ANNOTATE_ABOVE,
     f"<b>{ANNOTATE_ABOVE}</b>: Happiness rank<br>≈24 places better than GDP",
     'left', 8),
    (ANNOTATE_BELOW,
     f"<b>{ANNOTATE_BELOW}</b>: GDP rank far<br>exceeds Happiness rank",
     'right', -8),
]:
    match = plot_df[plot_df['Country'] == ann_country]
    if not match.empty:
        gap_v = match.iloc[0]['happiness_gap']
        y_pos = match.index[0]
        fig.add_annotation(
            x=gap_v, y=y_pos,
            text=note_text,
            showarrow=True,
            arrowhead=2, arrowsize=1, arrowwidth=1.2,
            arrowcolor='#555555',
            ax=80 * (1 if gap_v > 0 else -1), ay=-30,
            font=dict(size=9, color='#333333'),
            bgcolor='rgba(255,255,255,0.85)',
            bordercolor='#cccccc', borderwidth=1, borderpad=4,
            xanchor=xanchor,
        )

# Section labels
fig.add_annotation(
    x=85, y=TOP_N + TOP_N // 2,
    text="← Happier than<br>GDP predicts",
    showarrow=False, font=dict(size=10, color='#2d6a2d'),
    bgcolor='rgba(255,255,255,0.7)', borderpad=4,
    xref='x', yref='y',
)
fig.add_annotation(
    x=-85, y=TOP_N // 2,
    text="Wealthier but<br>less happy →",
    showarrow=False, font=dict(size=10, color='#8B0000'),
    bgcolor='rgba(255,255,255,0.7)', borderpad=4,
    xref='x', yref='y',
)

fig.update_layout(
    title=dict(
        text=(
            "<b>Happiness vs Wealth: Who Punches Above & Below Their Weight?</b><br>"
            "<sup>Positive gap = country is happier than its GDP rank predicts | "
            "Negative = wealthier but less happy</sup>"
        ),
        x=0.5, xanchor='center', font=dict(size=14),
    ),
    xaxis=dict(
        title="Happiness Gap (Avg GDP Rank − Avg Happiness Rank)",
        showgrid=True, gridcolor='#eeeeee',
        zeroline=False,
    ),
    yaxis=dict(
        title="",
        tickfont=dict(size=10),
        autorange=True,
    ),
    legend=dict(
        title='Region',
        font=dict(size=10),
        bgcolor='rgba(255,255,255,0.85)',
        bordercolor='#cccccc', borderwidth=1,
        x=1.01, y=0.99,
    ),
    barmode='overlay',
    width=FIG_WIDTH, height=FIG_HEIGHT,
    paper_bgcolor='white',
    plot_bgcolor='white',
    margin=dict(l=150, r=160, t=90, b=60),
)

fig_happiness_wealth = fig
print(f"Insight 7 chart created: {len(gap_df)} countries with ≥{MIN_YEARS} years of data")
print(f"Top 'above' (happier than rich): {above.iloc[-1]['Country']} (+{above.iloc[-1]['happiness_gap']:.1f})")
print(f"Top 'below' (richer than happy): {below.iloc[0]['Country']} ({below.iloc[0]['happiness_gap']:.1f})")
