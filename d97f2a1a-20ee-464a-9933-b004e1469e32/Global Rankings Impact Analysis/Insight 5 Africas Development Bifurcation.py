
import pandas as pd
import numpy as np
import plotly.graph_objects as go
from plotly.subplots import make_subplots

# ── Parameters ──────────────────────────────────────────────────────────────
CSV_PATH       = "./global_country_rankings_2000_2026.csv"
REGION_FILTER  = 'Africa'
BASELINE_YR    = 2000
LATEST_YR      = 2026
MIN_METRICS    = 3
FIG_WIDTH      = 1200
FIG_HEIGHT     = 650

FOCUS_COLS = [
    'GDP_Per_Capita_Rank',
    'Human_Development_Rank',
    'Happiness_Rank',
    'Life_Expectancy_Rank',
    'Gini_Rank',
]
HDI_COL = 'Human_Development_Rank'

# Thresholds for classification
STRONG_IMP_THRESH   =  5
STRONG_DECL_THRESH  = -5

ISO3_AFRICA = {
    'Algeria':'DZA','Angola':'AGO','Benin':'BEN','Botswana':'BWA',
    'Burkina Faso':'BFA','Burundi':'BDI','Cabo Verde':'CPV',
    'Cameroon':'CMR','Central African Republic':'CAF','Chad':'TCD',
    'Comoros':'COM','Congo, Dem. Rep.':'COD','Congo, Rep.':'COG',
    "Côte d'Ivoire":'CIV','Djibouti':'DJI','Egypt':'EGY',
    'Equatorial Guinea':'GNQ','Eritrea':'ERI','Eswatini':'SWZ',
    'Ethiopia':'ETH','Gabon':'GAB','Gambia':'GMB','Ghana':'GHA',
    'Guinea':'GIN','Guinea-Bissau':'GNB','Kenya':'KEN',
    'Lesotho':'LSO','Liberia':'LBR','Libya':'LBY',
    'Madagascar':'MDG','Malawi':'MWI','Mali':'MLI','Mauritius':'MUS',
    'Morocco':'MAR','Mozambique':'MOZ','Namibia':'NAM','Niger':'NER',
    'Nigeria':'NGA','Rwanda':'RWA','Sao Tome and Principe':'STP',
    'Senegal':'SEN','Seychelles':'SYC','Sierra Leone':'SLE',
    'Somalia':'SOM','South Africa':'ZAF','Sudan':'SDN',
    'Tanzania':'TZA','Togo':'TGO','Tunisia':'TUN','Uganda':'UGA',
    'Zambia':'ZMB','Zimbabwe':'ZWE',
}

# ── Load & clean ─────────────────────────────────────────────────────────────
df_raw = pd.read_csv(CSV_PATH)
df_raw.loc[df_raw['Global_Hunger_Rank'] == 1, 'Global_Hunger_Rank'] = np.nan

df_africa = df_raw[df_raw['Region'] == REGION_FILTER].copy()
print(f"African countries: {df_africa['Country'].nunique()}")

# ── Compute improvement ───────────────────────────────────────────────────────
records = []
for country, grp in df_africa.groupby('Country'):
    grp = grp.sort_values('Year')
    baseline_row = grp[grp['Year'] <= BASELINE_YR].tail(1)
    latest_row   = grp[grp['Year'] == LATEST_YR]
    if baseline_row.empty: baseline_row = grp.head(1)
    if latest_row.empty:   latest_row   = grp.tail(1)

    imps = []
    for col in FOCUS_COLS:
        b = baseline_row[col].values[0]
        l = latest_row[col].values[0]
        if pd.notna(b) and pd.notna(l):
            imps.append(b - l)

    if len(imps) < MIN_METRICS:
        continue

    # HDI improvement
    hdi_b = baseline_row[HDI_COL].values[0]
    hdi_l = latest_row[HDI_COL].values[0]
    hdi_imp = (hdi_b - hdi_l) if (pd.notna(hdi_b) and pd.notna(hdi_l)) else np.nan

    composite = np.mean(imps)
    if composite > STRONG_IMP_THRESH:        cls = 'Strong Improver'
    elif composite > 0:                       cls = 'Moderate Improver'
    elif composite >= STRONG_DECL_THRESH:     cls = 'Moderate Decliner'
    else:                                     cls = 'Strong Decliner'

    records.append({
        'Country': country,
        'iso3': ISO3_AFRICA.get(country),
        'composite': round(composite, 2),
        'hdi_improvement': round(hdi_imp, 2) if pd.notna(hdi_imp) else np.nan,
        'class': cls,
    })

africa_df = pd.DataFrame(records).sort_values('composite', ascending=True)

# Global mean for reference
all_records = []
for country, grp in df_raw.groupby('Country'):
    grp = grp.sort_values('Year')
    baseline_row = grp[grp['Year'] <= BASELINE_YR].tail(1)
    latest_row   = grp[grp['Year'] == LATEST_YR]
    if baseline_row.empty: baseline_row = grp.head(1)
    if latest_row.empty:   latest_row   = grp.tail(1)
    imps = [baseline_row[c].values[0] - latest_row[c].values[0]
            for c in FOCUS_COLS
            if pd.notna(baseline_row[c].values[0]) and pd.notna(latest_row[c].values[0])]
    if len(imps) >= MIN_METRICS:
        all_records.append(np.mean(imps))

global_mean  = np.mean(all_records)
africa_mean  = africa_df['composite'].mean()
print(f"Africa mean composite: {africa_mean:.2f} | Global mean: {global_mean:.2f}")

# ── Color map ────────────────────────────────────────────────────────────────
CLASS_COLORS = {
    'Strong Improver':   '#2d6a2d',
    'Moderate Improver': '#90EE90',
    'Moderate Decliner': '#FFA07A',
    'Strong Decliner':   '#8B0000',
}

# ── Build chart ───────────────────────────────────────────────────────────────
fig = make_subplots(
    rows=1, cols=2,
    column_widths=[0.45, 0.55],
    subplot_titles=[
        "Africa: Composite Rank Improvement 2000–2026",
        "Africa Ranking Mobility Map"
    ],
    specs=[[{'type': 'xy'}, {'type': 'choropleth'}]],
    horizontal_spacing=0.04,
)

# LEFT: horizontal bar chart
bar_colors = [CLASS_COLORS[c] for c in africa_df['class']]
fig.add_trace(go.Bar(
    x=africa_df['composite'],
    y=africa_df['Country'],
    orientation='h',
    marker_color=bar_colors,
    text=africa_df['composite'].apply(lambda v: f"{v:+.1f}"),
    textposition='outside',
    textfont=dict(size=8),
    customdata=np.stack([africa_df['Country'], africa_df['composite'], africa_df['class']], axis=1),
    hovertemplate='<b>%{customdata[0]}</b><br>Composite: %{customdata[1]}<br>%{customdata[2]}<extra></extra>',
    showlegend=False,
), row=1, col=1)

# Add vertical line at x=0
fig.add_vline(x=0, line_color='gray', line_width=1.5, line_dash='solid', row=1, col=1)

# RIGHT: Africa choropleth
# Color by composite improvement
plot_map = africa_df.dropna(subset=['iso3'])
max_abs_africa = plot_map['composite'].abs().max()

fig.add_trace(go.Choropleth(
    locations       = plot_map['iso3'],
    z               = plot_map['composite'],
    locationmode    = 'ISO-3',
    colorscale      = [
        [0.0, '#8B0000'], [0.35, '#f46d43'], [0.45, '#fee08b'],
        [0.5, '#ffffff'], [0.55, '#d9ef8b'], [0.65, '#66bd63'], [1.0, '#2d6a2d'],
    ],
    zmid=0,
    zmin=-max_abs_africa,
    zmax= max_abs_africa,
    colorbar=dict(
        title=dict(text='Composite<br>Improvement', font=dict(size=10)),
        thickness=12, len=0.5, x=1.01,
    ),
    customdata=np.stack([
        plot_map['Country'],
        plot_map['composite'].round(1),
        plot_map['hdi_improvement'].fillna(0).round(1),
    ], axis=1),
    hovertemplate=(
        '<b>%{customdata[0]}</b><br>'
        'Composite: %{customdata[1]}<br>'
        'HDI Improvement: %{customdata[2]}<extra></extra>'
    ),
    marker_line_color='white',
    marker_line_width=0.4,
    showlegend=False,
), row=1, col=2)

# Legend traces (dummy) for bar chart classes
for cls, col in CLASS_COLORS.items():
    fig.add_trace(go.Bar(
        x=[None], y=[None],
        marker_color=col,
        name=cls,
        showlegend=True,
        orientation='h',
    ))

fig.update_layout(
    title=dict(
        text="<b>Africa's Development Bifurcation: 2000–2026</b>",
        x=0.5, xanchor='center', font=dict(size=16),
    ),
    geo2=dict(
        scope='africa',
        showframe=False,
        showcoastlines=True,
        projection_type='mercator',
        coastlinecolor='#cccccc',
        landcolor='#f5f5f5',
        showocean=True, oceancolor='#eaf4fb',
        bgcolor='white',
    ),
    geo=dict(
        scope='africa',
        showframe=False,
        showcoastlines=True,
        projection_type='mercator',
        coastlinecolor='#cccccc',
        landcolor='#f5f5f5',
        showocean=True, oceancolor='#eaf4fb',
        bgcolor='white',
    ),
    legend=dict(
        title='Classification', x=0.02, y=0.98,
        font=dict(size=9), bgcolor='rgba(255,255,255,0.8)',
        bordercolor='#cccccc', borderwidth=1,
        tracegroupgap=0,
    ),
    width=FIG_WIDTH, height=FIG_HEIGHT,
    paper_bgcolor='white',
    plot_bgcolor='white',
    margin=dict(l=120, r=80, t=80, b=20),
)
fig.update_yaxes(tickfont=dict(size=9), row=1, col=1)
fig.update_xaxes(
    title_text='Composite Rank Improvement (positive = better)',
    row=1, col=1, showgrid=True, gridcolor='#eeeeee',
)

fig_africa = fig
print(f"Insight 5 chart created: {len(africa_df)} African countries analyzed, {len(plot_map)} mapped")
