
import plotly.graph_objects as go

# ── Config ───────────────────────────────────────────────────────────────────
METRIC        = "GDP_Per_Capita_Rank"
MAP_TITLE     = "GDP Per Capita Rank by Country (2000–2026)"
COLOR_SCALE   = "RdYlGn_r"
RANK_MIN      = 1
RANK_MAX      = 217
MAP_HEIGHT    = 600
SAVE_PATH     = "./map_gdp_per_capita.html"

# ── Prepare data ─────────────────────────────────────────────────────────────
df_map = df[df['ISO3'].notna()][['Country', 'Year', 'ISO3', METRIC]].copy()
df_map = df_map.dropna(subset=[METRIC])
df_map[METRIC] = df_map[METRIC].astype(float)
df_map = df_map.sort_values('Year').reset_index(drop=True)

print(f"Rows for map: {len(df_map)}")
print(f"Year range:   {df_map['Year'].min()} – {df_map['Year'].max()}")
print(f"Rank range:   {df_map[METRIC].min():.0f} – {df_map[METRIC].max():.0f}")

years = sorted(df_map['Year'].unique())

# ── Colorbar config ──────────────────────────────────────────────────────────
colorbar = dict(
    title="Rank",
    tickvals=[1, 50, 100, 150, 200, 217],
    ticktext=["1 (Best)", "50", "100", "150", "200", "217 (Worst)"],
)

# ── First frame ──────────────────────────────────────────────────────────────
d0 = df_map[df_map['Year'] == years[0]]

fig_gdp = go.Figure(
    data=go.Choropleth(
        locations=d0['ISO3'],
        z=d0[METRIC],
        text=d0['Country'],
        hovertemplate="<b>%{text}</b><br>GDP/Capita Rank: %{z:.0f}<extra></extra>",
        colorscale=COLOR_SCALE,
        zmin=RANK_MIN,
        zmax=RANK_MAX,
        colorbar=colorbar,
        marker_line_color='white',
        marker_line_width=0.4,
    )
)

# ── Frames ───────────────────────────────────────────────────────────────────
frames = []
for yr in years:
    dy = df_map[df_map['Year'] == yr]
    frames.append(go.Frame(
        data=go.Choropleth(
            locations=dy['ISO3'],
            z=dy[METRIC],
            text=dy['Country'],
            hovertemplate="<b>%{text}</b><br>GDP/Capita Rank: %{z:.0f}<extra></extra>",
            colorscale=COLOR_SCALE,
            zmin=RANK_MIN,
            zmax=RANK_MAX,
            colorbar=colorbar,
            marker_line_color='white',
            marker_line_width=0.4,
        ),
        name=str(yr),
    ))

fig_gdp.frames = frames

# ── Slider steps ─────────────────────────────────────────────────────────────
slider_steps = [
    dict(
        args=[[str(yr)], dict(frame=dict(duration=400, redraw=True), mode="immediate", transition=dict(duration=200))],
        label=str(yr),
        method="animate",
    )
    for yr in years
]

# ── Layout ────────────────────────────────────────────────────────────────────
fig_gdp.update_layout(
    title=dict(text=MAP_TITLE, font=dict(size=18), x=0.5),
    height=MAP_HEIGHT,
    geo=dict(
        showframe=False,
        showcoastlines=True,
        coastlinecolor="lightgray",
        projection_type="natural earth",
        showland=True,
        landcolor="whitesmoke",
        showocean=True,
        oceancolor="aliceblue",
        showcountries=True,
        countrycolor="lightgray",
    ),
    margin=dict(l=0, r=0, t=70, b=80),
    updatemenus=[dict(
        type="buttons",
        showactive=False,
        y=0,
        x=0.5,
        xanchor="center",
        yanchor="top",
        buttons=[
            dict(label="▶ Play",  method="animate",
                 args=[None, dict(frame=dict(duration=400, redraw=True), fromcurrent=True, transition=dict(duration=200))]),
            dict(label="⏸ Pause", method="animate",
                 args=[[None], dict(frame=dict(duration=0, redraw=False), mode="immediate", transition=dict(duration=0))]),
        ]
    )],
    sliders=[dict(
        active=0,
        currentvalue=dict(prefix="Year: ", font=dict(size=13), xanchor="center"),
        pad=dict(b=10, t=10),
        steps=slider_steps,
        x=0.05,
        len=0.9,
    )],
)

fig_gdp.write_html(SAVE_PATH)
print(f"Saved → {SAVE_PATH}")
fig_gdp
