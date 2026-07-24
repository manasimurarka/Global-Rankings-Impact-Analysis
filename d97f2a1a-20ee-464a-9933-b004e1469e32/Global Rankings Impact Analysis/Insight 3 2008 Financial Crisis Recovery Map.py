
import pandas as pd
import numpy as np
import plotly.graph_objects as go

# ── Parameters ──────────────────────────────────────────────────────────────
CSV_PATH        = "./global_country_rankings_2000_2026.csv"
BASELINE_YEAR   = 2007
CRISIS_YEARS    = [2008, 2009]
RECOVERY_YEAR   = 2014
IMPACT_THRESH   = 3       # rank worsening > this = "Hit"
IMPROVE_THRESH  = -3      # rank improvement > |this| = "Improved during crisis"
FIG_WIDTH       = 1100
FIG_HEIGHT      = 550
ANNOTATION_TEXT = "2 in 3 severely-hit countries had<br>NOT recovered their GDP rank by 2014"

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
    'Bahrain':'BHR','Oman':'OMN','North Macedonia':'MKD',
    'Papua New Guinea':'PNG','Fiji':'FJI','Timor-Leste':'TLS',
}

STATUS_COLORS = {
    'Improved':                '#2d6a2d',
    'Resilient':               '#90EE90',
    'Hit + Recovered by 2014': '#FF8C00',
    'Hit + Not Recovered':     '#8B0000',
    'Insufficient data':       '#d3d3d3',
}
STATUS_ORDER = [
    'Improved', 'Resilient', 'Hit + Recovered by 2014',
    'Hit + Not Recovered', 'Insufficient data'
]

# ── Load & clean ─────────────────────────────────────────────────────────────
df = pd.read_csv(CSV_PATH)
df.loc[df['Global_Hunger_Rank'] == 1, 'Global_Hunger_Rank'] = np.nan

METRIC = 'GDP_Per_Capita_Rank'

# Pivot to wide
df_wide = df[['Country','Year', METRIC]].copy()
df_wide = df_wide.groupby(['Country','Year'])[METRIC].mean().reset_index()
pivot   = df_wide.pivot(index='Country', columns='Year', values=METRIC)

# ── Classify each country ─────────────────────────────────────────────────────
records = []
for country in pivot.index:
    row_data = pivot.loc[country]
    gdp_2007 = row_data.get(BASELINE_YEAR)
    gdp_2014 = row_data.get(RECOVERY_YEAR)

    # Crisis max rank (worst = highest number)
    crisis_vals = [row_data.get(y) for y in CRISIS_YEARS if pd.notna(row_data.get(y))]

    if pd.isna(gdp_2007) or len(crisis_vals) == 0:
        status = 'Insufficient data'
    else:
        gdp_crisis_max = max(crisis_vals)
        impact = gdp_crisis_max - gdp_2007  # positive = got worse rank

        if impact < IMPROVE_THRESH:
            status = 'Improved'
        elif impact <= IMPACT_THRESH:
            status = 'Resilient'
        else:
            # "Hit"
            if pd.isna(gdp_2014):
                status = 'Hit + Not Recovered'
            else:
                if gdp_2014 <= gdp_2007:
                    status = 'Hit + Recovered by 2014'
                else:
                    status = 'Hit + Not Recovered'

    records.append({
        'Country': country,
        'iso3': ISO3_MAP.get(country),
        'recovery_status': status,
        'gdp_2007': gdp_2007,
        'gdp_crisis': max(crisis_vals) if crisis_vals else np.nan,
        'gdp_2014': gdp_2014,
    })

result_df = pd.DataFrame(records)
result_df['status_num'] = result_df['recovery_status'].apply(lambda x: STATUS_ORDER.index(x))
plot_df = result_df.dropna(subset=['iso3'])

# Count "Hit + Not Recovered"
hit_counts = result_df['recovery_status'].value_counts()
print("Status distribution:", hit_counts.to_dict())

# ── Build chart ───────────────────────────────────────────────────────────────
fig = go.Figure()

for status in STATUS_ORDER:
    sub = plot_df[plot_df['recovery_status'] == status]
    color = STATUS_COLORS[status]
    fig.add_trace(go.Choropleth(
        locations   = sub['iso3'],
        z           = [STATUS_ORDER.index(status)] * len(sub),
        locationmode= 'ISO-3',
        colorscale  = [[0, color], [1, color]],
        zmin=0, zmax=4,
        showscale   = False,
        name        = status,
        text        = sub['Country'] + '<br>Status: ' + sub['recovery_status'],
        hoverinfo   = 'text',
        marker_line_color='white',
        marker_line_width=0.4,
        showlegend  = True,
    ))

# Add a dummy scatter trace for a clean legend (workaround for choropleth legend)
for status in STATUS_ORDER:
    fig.add_trace(go.Scattergeo(
        lon=[None], lat=[None],
        mode='markers',
        marker=dict(size=10, color=STATUS_COLORS[status], symbol='square'),
        name=status,
        showlegend=True,
    ))

fig.update_layout(
    title=dict(
        text="<b>2008 Financial Crisis: Recovery Status by 2014</b>",
        x=0.5, xanchor='center', font=dict(size=17),
    ),
    geo=dict(
        showframe=False,
        showcoastlines=True,
        projection_type='natural earth',
        coastlinecolor='#cccccc',
        landcolor='#f0f0f0',
        showocean=True, oceancolor='#eaf4fb',
        bgcolor='white',
    ),
    annotations=[dict(
        x=0.02, y=0.12,
        xref='paper', yref='paper',
        text=f"<b>{ANNOTATION_TEXT}</b>",
        showarrow=False,
        font=dict(size=11, color='#8B0000'),
        bgcolor='rgba(255,255,255,0.85)',
        bordercolor='#8B0000', borderwidth=1, borderpad=6,
        align='left',
    )],
    legend=dict(
        title='Recovery Status',
        x=1.0, y=0.5,
        font=dict(size=10),
        bgcolor='rgba(255,255,255,0.85)',
        bordercolor='#cccccc', borderwidth=1,
        tracegroupgap=0,
    ),
    width=FIG_WIDTH, height=FIG_HEIGHT,
    paper_bgcolor='white',
    margin=dict(l=0, r=160, t=60, b=0),
)

fig_crisis_map = fig
mapped_count = plot_df['iso3'].notna().sum()
print(f"Insight 3 chart created: {mapped_count} countries mapped")
hit_not_rec = hit_counts.get('Hit + Not Recovered', 0)
hit_rec     = hit_counts.get('Hit + Recovered by 2014', 0)
total_hit   = hit_not_rec + hit_rec
print(f"Hit total: {total_hit} | Not Recovered: {hit_not_rec} | Recovered: {hit_rec}")
