
import pandas as pd
import numpy as np
import plotly.graph_objects as go

# ── Parameters ──────────────────────────────────────────────────────────────
CSV_PATH     = "./global_country_rankings_2000_2026.csv"
BASELINE_YR  = 2000
LATEST_YR    = 2026
MIN_METRICS  = 3
FOCUS_COLS   = [
    "GDP_Per_Capita_Rank",
    "Human_Development_Rank",
    "Happiness_Rank",
    "Life_Expectancy_Rank",
    "Gini_Rank",
]
FIG_WIDTH    = 1100
FIG_HEIGHT   = 600

ISO3_MAP = {
    'Afghanistan':'AFG','Albania':'ALB','Algeria':'DZA','Angola':'AGO',
    'Argentina':'ARG','Armenia':'ARM','Australia':'AUS','Austria':'AUT',
    'Azerbaijan':'AZE','Bangladesh':'BGD','Belarus':'BLR','Belgium':'BEL',
    'Bolivia':'BOL','Bosnia and Herzegovina':'BIH','Botswana':'BWA',
    'Brazil':'BRA','Bulgaria':'BGR','Burkina Faso':'BFA','Cambodia':'KHM',
    'Cameroon':'CMR','Canada':'CAN','Chad':'TCD','Chile':'CHL','China':'CHN',
    'Colombia':'COL','Congo, Rep.':'COG','Costa Rica':'CRI',
    "Côte d'Ivoire":'CIV','Croatia':'HRV','Cuba':'CUB',
    'Czech Republic':'CZE','Denmark':'DNK','Ecuador':'ECU','Egypt':'EGY',
    'El Salvador':'SLV','Estonia':'EST','Ethiopia':'ETH','Finland':'FIN',
    'France':'FRA','Germany':'DEU','Ghana':'GHA','Greece':'GRC',
    'Guatemala':'GTM','Guinea':'GIN','Honduras':'HND','Hungary':'HUN',
    'India':'IND','Indonesia':'IDN','Iran':'IRN','Iraq':'IRQ',
    'Ireland':'IRL','Israel':'ISR','Italy':'ITA','Jamaica':'JAM',
    'Japan':'JPN','Jordan':'JOR','Kazakhstan':'KAZ','Kenya':'KEN',
    'Kosovo':'XKX','Kuwait':'KWT','Kyrgyzstan':'KGZ','Laos':'LAO',
    'Latvia':'LVA','Lebanon':'LBN','Libya':'LBY','Lithuania':'LTU',
    'Luxembourg':'LUX','Madagascar':'MDG','Malawi':'MWI','Malaysia':'MYS',
    'Mali':'MLI','Mexico':'MEX','Moldova':'MDA','Mongolia':'MNG',
    'Morocco':'MAR','Mozambique':'MOZ','Myanmar':'MMR','Namibia':'NAM',
    'Nepal':'NPL','Netherlands':'NLD','New Zealand':'NZL',
    'Nicaragua':'NIC','Niger':'NER','Nigeria':'NGA','North Korea':'PRK',
    'Norway':'NOR','Pakistan':'PAK','Panama':'PAN','Paraguay':'PRY',
    'Peru':'PER','Philippines':'PHL','Poland':'POL','Portugal':'PRT',
    'Qatar':'QAT','Romania':'ROU','Russia':'RUS','Rwanda':'RWA',
    'Saudi Arabia':'SAU','Senegal':'SEN','Serbia':'SRB',
    'Sierra Leone':'SLE','Singapore':'SGP','Slovakia':'SVK',
    'Slovenia':'SVN','Somalia':'SOM','South Africa':'ZAF',
    'South Korea':'KOR','Spain':'ESP','Sri Lanka':'LKA','Sudan':'SDN',
    'Sweden':'SWE','Switzerland':'CHE','Syria':'SYR','Taiwan':'TWN',
    'Tajikistan':'TJK','Tanzania':'TZA','Thailand':'THA','Togo':'TGO',
    'Tunisia':'TUN','Turkey':'TUR','Turkmenistan':'TKM','Uganda':'UGA',
    'Ukraine':'UKR','United Arab Emirates':'ARE','United Kingdom':'GBR',
    'United States':'USA','Uruguay':'URY','Uzbekistan':'UZB',
    'Venezuela':'VEN','Viet Nam':'VNM','Yemen':'YEM','Zambia':'ZMB',
    'Zimbabwe':'ZWE','Bhutan':'BTN','Maldives':'MDV','Mauritius':'MUS',
    'Barbados':'BRB','Trinidad and Tobago':'TTO','Haiti':'HTI',
    'Comoros':'COM','Eritrea':'ERI','Burundi':'BDI','Benin':'BEN',
    'Gambia':'GMB','Guinea-Bissau':'GNB','Lesotho':'LSO','Eswatini':'SWZ',
    'Djibouti':'DJI','Gabon':'GAB','Equatorial Guinea':'GNQ',
    'Congo, Dem. Rep.':'COD','Central African Republic':'CAF',
    'Liberia':'LBR','Cabo Verde':'CPV','Sao Tome and Principe':'STP',
    'Seychelles':'SYC','Malta':'MLT','Cyprus':'CYP','Iceland':'ISL',
    'Montenegro':'MNE','North Macedonia':'MKD','Georgia':'GEO',
    'Bahrain':'BHR','Oman':'OMN','New Caledonia':'NCL','Puerto Rico':'PRI',
    'Palestine':'PSE','Sudan (North)':'SDN','Myanmar (Burma)':'MMR',
    'Timor-Leste':'TLS','Papua New Guinea':'PNG','Fiji':'FJI',
    'Solomon Islands':'SLB','Vanuatu':'VUT','Samoa':'WSM','Tonga':'TON',
    'Kiribati':'KIR','Micronesia':'FSM','Marshall Islands':'MHL',
    'Palau':'PLW','Nauru':'NRU','Tuvalu':'TUV',
    'Venezuela (Bolivarian Republic of)':'VEN','Bolivia (Plurinational State of)':'BOL',
    'Iran (Islamic Republic of)':'IRN','Korea, Republic of':'KOR',
    "Korea, Dem. People's Rep.":'PRK','Syrian Arab Republic':'SYR',
    'Lao PDR':'LAO','Viet Nam':'VNM','Tanzania, United Republic of':'TZA',
    'Congo, Democratic Republic of the':'COD','Côte d\'Ivoire':'CIV',
    'Moldova (Republic of)':'MDA','North Macedonia':'MKD',
}

# ── Load & clean ─────────────────────────────────────────────────────────────
df_raw = pd.read_csv(CSV_PATH)
df_raw.loc[df_raw['Global_Hunger_Rank'] == 1, 'Global_Hunger_Rank'] = np.nan

# ── Compute composite improvement ────────────────────────────────────────────
records = []
for country, grp in df_raw.groupby('Country'):
    grp = grp.sort_values('Year')
    # Baseline: earliest available year; Latest = LATEST_YR
    baseline_row = grp[grp['Year'] <= BASELINE_YR].sort_values('Year').tail(1)
    latest_row   = grp[grp['Year'] == LATEST_YR]
    if baseline_row.empty or latest_row.empty:
        # use earliest vs latest available
        baseline_row = grp.head(1)
        latest_row   = grp.tail(1)
    baseline_year_used = int(baseline_row['Year'].values[0])
    latest_year_used   = int(latest_row['Year'].values[0])
    improvements = []
    best_metric_name = None
    best_metric_val  = -np.inf
    for col in FOCUS_COLS:
        b = baseline_row[col].values[0]
        l = latest_row[col].values[0]
        if pd.notna(b) and pd.notna(l):
            imp = b - l  # positive = improved (rank number went down)
            improvements.append(imp)
            if imp > best_metric_val:
                best_metric_val  = imp
                best_metric_name = col.replace('_Rank','').replace('_',' ')
    if len(improvements) >= MIN_METRICS:
        composite = np.mean(improvements)
        records.append({
            'Country': country,
            'iso3': ISO3_MAP.get(country),
            'Region': grp['Region'].iloc[0],
            'composite_improvement': round(composite, 2),
            'top_metric': best_metric_name,
            'baseline_year': baseline_year_used,
            'n_metrics': len(improvements),
        })

improvement_df = pd.DataFrame(records)
mapped = improvement_df['iso3'].notna().sum()

# ── Build chart ───────────────────────────────────────────────────────────────
plot_df = improvement_df.dropna(subset=['iso3'])

hover_text = (
    plot_df['Country'] + '<br>'
    + 'Composite Improvement: ' + plot_df['composite_improvement'].round(1).astype(str) + '<br>'
    + 'Top Improved Metric: '   + plot_df['top_metric'].fillna('N/A') + '<br>'
    + 'Baseline Year: '         + plot_df['baseline_year'].astype(str)
)

max_abs = plot_df['composite_improvement'].abs().max()

fig = go.Figure(go.Choropleth(
    locations       = plot_df['iso3'],
    z               = plot_df['composite_improvement'],
    locationmode    = 'ISO-3',
    text            = hover_text,
    hoverinfo       = 'text',
    colorscale      = [
        [0.0, '#d73027'],
        [0.35, '#f46d43'],
        [0.45, '#fee08b'],
        [0.5, '#ffffff'],
        [0.55, '#d9ef8b'],
        [0.65, '#66bd63'],
        [1.0, '#006837'],
    ],
    zmid            = 0,
    zmin            = -max_abs,
    zmax            =  max_abs,
    colorbar=dict(
        title=dict(
            text="Composite Rank Improvement<br>(2000→2026), positive = improved",
            font=dict(size=11)
        ),
        thickness=14,
        len=0.7,
    ),
    marker_line_color='white',
    marker_line_width=0.4,
))

fig.update_layout(
    title=dict(
        text="<b>Global Ranking Mobility: 2000–2026</b>",
        x=0.5, xanchor='center', font=dict(size=18)
    ),
    geo=dict(
        showframe=False,
        showcoastlines=True,
        projection_type='natural earth',
        coastlinecolor='#cccccc',
        landcolor='#f5f5f5',
        showocean=True, oceancolor='#eaf4fb',
        showlakes=False,
        bgcolor='white',
    ),
    width=FIG_WIDTH, height=FIG_HEIGHT,
    paper_bgcolor='white',
    margin=dict(l=0, r=0, t=60, b=0),
)

fig_world_mobility = fig
plt_close = None  # plotly, no plt.close needed

print(f"Insight 1 chart created: {mapped} countries mapped")
print(f"Score range: {plot_df['composite_improvement'].min():.1f} to {plot_df['composite_improvement'].max():.1f}")
print(f"Countries with ≥ {MIN_METRICS} valid metrics: {len(improvement_df)}")
