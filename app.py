import xarray as xr
import numpy as np
import plotly.graph_objects as go
import pandas as pd
import shapefile
import cartopy.io.shapereader as shpreader

DATA_PATH = r"D:\sdg\data\aligned\NO2_aligned.nc"
VAR_NAME  = "NO2"
TITLE     = "ACTS — Global Tropospheric NO₂ (Monthly)"
print("Loading aligned NO₂ dataset...")
ds = xr.open_dataset(DATA_PATH)

no2   = ds[VAR_NAME].transpose("time", "lat", "lon")
lats  = ds["lat"].values
lons  = ds["lon"].values
times = ds["time"].values

print("✔ Dataset loaded successfully")
print(f"✔ Time range: {len(times)} months")
print(f"✔ Grid size: {len(lats)} x {len(lons)}")

# Robust color scaling
vmin = float(np.nanpercentile(no2.values, 5))
vmax = float(np.nanpercentile(no2.values, 95))
print("Loading world political boundaries...")

shp_path = shpreader.natural_earth(
    resolution="110m",
    category="cultural",
    name="admin_0_countries"
)

sf = shapefile.Reader(shp_path)

border_traces = []
for shape in sf.shapes():
    lon, lat = zip(*shape.points)
    border_traces.append(
        go.Scatter(
            x=lon,
            y=lat,
            mode="lines",
            line=dict(color="white", width=0.6),
            hoverinfo="skip",
            showlegend=False
        )
    )

print("Political boundaries ready")


print("Preparing monthly frames...")

frames = []
for i, t in enumerate(times):
    print(f"   → Processing {i}")

    z = no2.isel(time=i).values
    z = np.where(np.isfinite(z) & (z > 0), z, np.nan)

    frames.append(
        go.Frame(
            name=str(i),
            data=[
                go.Heatmap(
                    z=z,
                    x=lons,
                    y=lats,
                    colorscale="Inferno",
                    zmin=vmin,
                    zmax=vmax
                )
            ]
        )
    )

print("✔ Frames created")


z0 = no2.isel(time=0).values
z0 = np.where(np.isfinite(z0) & (z0 > 0), z0, np.nan)

fig = go.Figure(
    data=[
        go.Heatmap(
            z=z0,
            x=lons,
            y=lats,
            colorscale="Inferno",
            zmin=vmin,
            zmax=vmax,
            colorbar=dict(title="NO₂ (mol/m²)")
        )
    ],
    frames=frames
)

# Add country borders ON TOP
for trace in border_traces:
    fig.add_trace(trace)

steps = [
    dict(
        method="animate",
        args=[[str(i)],
              dict(mode="immediate",
                   frame=dict(duration=0),
                   transition=dict(duration=0))],
        label=pd.to_datetime(times[i]).strftime("%Y-%m")
    )
    for i in range(len(times))
]

fig.update_layout(
    title=TITLE,
    xaxis=dict(
        title="Longitude",
        range=[-180, 180],
        showgrid=False
    ),
    yaxis=dict(
        title="Latitude",
        range=[-90, 90],
        showgrid=False,
        scaleanchor="x",
        scaleratio=1
    ),
    sliders=[dict(
        active=0,
        currentvalue=dict(prefix="Month: "),
        pad=dict(t=40),
        steps=steps
    )],
    updatemenus=[dict(
        type="buttons",
        showactive=False,
        y=1.08,
        x=1.05,
        buttons=[
            dict(
                label="▶ Play",
                method="animate",
                args=[None, dict(frame=dict(duration=400), fromcurrent=True)]
            ),
            dict(
                label="⏸ Pause",
                method="animate",
                args=[[None], dict(frame=dict(duration=0), mode="immediate")]
            )
        ]
    )],
    margin=dict(l=50, r=50, t=90, b=50)
)

fig.show()
