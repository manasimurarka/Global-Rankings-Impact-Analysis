
import pandas as pd
import numpy as np
import plotly.graph_objects as go
from plotly.subplots import make_subplots

# ── Parameters ──────────────────────────────────────────────────────────────
CSV_PATH    = "./global_country_rankings_2000_2026.csv"
START_YR    = 2000
END_YR      = 2026
CRISIS_YR   = 2008
COVID_YR    = 2020
FIG_WIDTH   = 1100
FIG_HEIGHT  = 500

COMPOSITE_COLS = [
    'GDP_Per_Capita_Rank',
    'Human_Development_Rank',
    'Happiness_Rank',
    'Life_Expectancy_Rank',
]

IMPROVERS  = ['Azerbaijan','Armenia','Kazakhstan','Ukraine','Mongolia','Estonia']
DECLINERS  = ['Venezuela','Libya','Japan']

# Distinct color palettes
IMPROVER_COLORS = ['#3D5A80','#B07D62','#6B8F71','#8C6A9E','#C9A227','#4C8C8C']
DECLINER_COLORS = ['#9E4A4A','#5A5A5A','#3D5A80']

# ── Load & clean ─────────────────────────────────────────────────────────────
df = pd.read_csv(CSV_PATH)
df.loc[df['Global_Hunger_Rank'] == 1, 'Global_Hunger_Rank'] = np.nan

ALL_YEARS = list(range(START_YR, END_YR + 1))

def get_trajectory(country_name):
    """Return dict {year: avg_composite_rank} for given country."""
    cdf = df[df['Country'] == country_name].sort_values('Year')
    result = {}
    for yr in ALL_YEARS:
        yr_row = cdf[cdf['Year'] == yr]
        if yr_row.empty:
            result[yr] = np.nan
        else:
            vals = [yr_row[c].values[0] for c in COMPOSITE_COLS if pd.notna(yr_row[c].values[0])]
            result[yr] = np.mean(vals) if vals else np.nan
    return result

# ── Build chart ───────────────────────────────────────────────────────────────
fig = make_subplots(
    rows=1, cols=2,
    subplot_titles=[
        "Post-Soviet & Transition Economies: Composite Rank Trajectory",
        "Notable Decliners: Composite Rank Trajectory"
    ],
    horizontal_spacing=0.1,
)

# LEFT: Improvers
for i, country in enumerate(IMPROVERS):
    traj = get_trajectory(country)
    yvals = [traj[y] for y in ALL_YEARS]
    fig.add_trace(go.Scatter(
        x=ALL_YEARS,
        y=yvals,
        mode='lines+markers',
        name=country,
        line=dict(color=IMPROVER_COLORS[i], width=2),
        marker=dict(size=4),
        legendgroup='improvers',
        legendgrouptitle=dict(text='Improvers') if i == 0 else None,
        hovertemplate=f'<b>{country}</b><br>Year: %{{x}}<br>Composite Rank: %{{y:.1f}}<extra></extra>',
    ), row=1, col=1)

# RIGHT: Decliners
for i, country in enumerate(DECLINERS):
    traj = get_trajectory(country)
    yvals = [traj[y] for y in ALL_YEARS]
    fig.add_trace(go.Scatter(
        x=ALL_YEARS,
        y=yvals,
        mode='lines+markers',
        name=country,
        line=dict(color=DECLINER_COLORS[i], width=2),
        marker=dict(size=4),
        legendgroup='decliners',
        legendgrouptitle=dict(text='Decliners') if i == 0 else None,
        hovertemplate=f'<b>{country}</b><br>Year: %{{x}}<br>Composite Rank: %{{y:.1f}}<extra></extra>',
    ), row=1, col=2)

# Event lines — crisis and COVID
for col_idx, yr_pos, yr_label, label_yanchor in [
    (1, CRISIS_YR, '2008<br>Crisis', 0.95),
    (1, COVID_YR,  'COVID<br>2020', 0.95),
    (2, CRISIS_YR, '2008<br>Crisis', 0.95),
    (2, COVID_YR,  'COVID<br>2020', 0.95),
]:
    fig.add_vline(
        x=yr_pos,
        line_color='#999999', line_dash='dash', line_width=1.2,
        row=1, col=col_idx,
    )
    fig.add_annotation(
        x=yr_pos, y=label_yanchor,
        xref=f'x{col_idx if col_idx > 1 else ""}',
        yref=f'y{col_idx if col_idx > 1 else ""} domain',
        text=yr_label,
        showarrow=False,
        font=dict(size=8, color='#888888'),
        xanchor='left', xshift=3,
    )

# Axis config
for col_idx in [1, 2]:
    fig.update_yaxes(
        title_text="Composite Rank (lower = better)",
        autorange='reversed',
        showgrid=True, gridcolor='#eeeeee',
        row=1, col=col_idx,
    )
    fig.update_xaxes(
        title_text="Year",
        tickvals=list(range(START_YR, END_YR+1, 4)),
        showgrid=False,
        row=1, col=col_idx,
    )

fig.update_layout(
    title=dict(
        text="<b>Post-Soviet Surge & Notable Decliners: Composite Rank 2000–2026</b>",
        x=0.5, xanchor='center', font=dict(size=15),
    ),
    legend=dict(
        font=dict(size=10),
        bgcolor='rgba(255,255,255,0.8)',
        bordercolor='#cccccc', borderwidth=1,
        x=1.01, y=0.95,
    ),
    width=FIG_WIDTH, height=FIG_HEIGHT,
    paper_bgcolor='white',
    plot_bgcolor='white',
    margin=dict(l=60, r=130, t=80, b=60),
)

fig_trajectories = fig
print(f"Insight 6 chart created: {len(IMPROVERS)} improvers + {len(DECLINERS)} decliners plotted")
print(f"Year range: {START_YR}–{END_YR}")
