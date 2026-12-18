"""Eti Osa Flood Intelligence Dashboard - Version 2, audience views.

Run from the repository root: python -m streamlit run app/app.py
Data files are read from data/ (flood_score_v2.tif from
processing/09_score_v2.py, buildings_tagged.gpkg, and the two
building summary CSVs). The same filenames beside the app also work,
so the dashboard still runs in a single working folder.

Honesty rules:
- Scenario slider is a simulation, not hydraulic modelling.
- Population is the GHSL GHS-POP 2020 modelled estimate
  (220,442 at score 50+), labelled as an estimate, not census.
- Insurer Value-at-Risk is simulated only, from a value-per-m2 the
  user types in; it is not a real loss estimate.
- Building tiers come from the Version 1 class at each building
  centroid (06_tag_buildings.py); the 0-100 score map is Version 2
  (base AHP 70% + HAND 15% + JRC water 10% + rainfall 5%).
"""
import os

import numpy as np
import pandas as pd
import rasterio
import streamlit as st
import io, json
import geopandas as gpd
import folium
from streamlit_folium import st_folium
from rasterio.warp import transform_bounds
from matplotlib.backends.backend_pdf import PdfPages
import matplotlib.pyplot as plt
import pydeck as pdk

def find_file(*names):
    """Find a data file in the repo layout or a single working folder."""
    here = os.path.dirname(os.path.abspath(__file__))
    roots = [os.getcwd(), here, os.path.dirname(here),
             os.path.join(os.getcwd(), "data"),
             os.path.join(here, "data"),
             os.path.join(os.path.dirname(here), "data")]
    for name in names:
        for root in roots:
            path = os.path.join(root, name)
            if os.path.exists(path):
                return path
    return names[0]


CELL_M = 30.75407629
CELL_KM2 = CELL_M ** 2 / 1_000_000

st.set_page_config(page_title="Eti Osa Flood Intelligence", layout="wide")
st.title("Eti Osa Flood Intelligence Dashboard")
st.caption(
    "Version 2: 0-100 flood score (base AHP 70% + HAND 15% + JRC historical "
    "water 10% + CHIRPS rainfall 5%), building risk tiers, ward exposure. "
    "Scenario results are simulations, not hydraulic modelling."
)

tier = pd.read_csv(find_file("building_tier_summary.csv"))
ward = pd.read_csv(find_file("building_ward_summary.csv"))

score_file = find_file("flood_score_v2.tif", "flood_score_0_100.tif")
if os.path.basename(score_file) != "flood_score_v2.tif":
    st.warning("flood_score_v2.tif not found - showing the earlier "
               "flood_score_0_100.tif. Run 09_score_v2.py first.")
with rasterio.open(score_file) as ds:
    score = ds.read(1)
valid = score[score >= 0]

total_buildings = int(tier["buildings"].sum())
high_severe = int(tier.loc[tier["risk_tier"].isin(["High", "Severe"]),
                           "buildings"].sum())
high_severe_m2 = float(tier.loc[tier["risk_tier"].isin(["High", "Severe"]),
                                "footprint_m2"].sum())
high_area_km2 = float(np.sum(valid >= 50) * CELL_KM2)

c1, c2, c3, c4, c5 = st.columns(5)
c1.metric("Total buildings analysed", f"{total_buildings:,}")
c2.metric("Buildings High/Severe", f"{high_severe:,}")
c3.metric("High-score land (50+)", f"{high_area_km2:.2f} km2")
c4.metric("Mean flood score", f"{valid.mean():.1f} / 100")
c5.metric("Est. vulnerable population (50+)", "220,442", help="GHSL GHS-POP 2020 modelled estimate, 60.8% of 362,693 on scored land; not census.")

st.subheader("Rainfall scenario (simulation)")
increase = st.slider("Rainfall intensity increase %", 0, 50, 0, step=5)
threshold = 75 - increase * 0.5
severe_cells = int(np.sum(valid >= threshold))
st.write(
    f"At +{increase}% rainfall, land scoring {threshold:.0f}+ "
    f"= {severe_cells * CELL_KM2:.2f} km2 "
    f"({severe_cells / len(valid) * 100:.1f}% of scored land). "
    "Simulation only: the slider lowers the severe threshold, "
    "it does not model water flow."
)


# --- Phase 5 UI: interactive map, building scenario, PDF brief ---
st.subheader("Interactive flood risk map")
basemap = st.selectbox("Basemap", ["OpenStreetMap", "Satellite"])
tiles = "OpenStreetMap" if basemap == "OpenStreetMap" else "Esri.WorldImagery"
with rasterio.open(score_file) as ds:
    bounds = transform_bounds(ds.crs, "EPSG:4326", *ds.bounds)
    img = np.where(score >= 0, score, np.nan)
m = folium.Map(location=[(bounds[1]+bounds[3])/2, (bounds[0]+bounds[2])/2],
               zoom_start=11, tiles=tiles)
folium.raster_layers.ImageOverlay(
    image=np.nan_to_num(img), bounds=[[bounds[1], bounds[0]], [bounds[3], bounds[2]]],
    opacity=0.65, name="Flood score 0-100",
    colormap=lambda x: (1, max(0, 1-x/60), 0, 0.65 if x > 0 else 0)).add_to(m)
folium.LayerControl().add_to(m)
map_data = st_folium(m, width=1100, height=520)
st.subheader("Parcel / site click assessment")
clicked = (map_data or {}).get("last_clicked")
if clicked:
    from rasterio.warp import transform as warp_transform
    lon, lat = clicked["lng"], clicked["lat"]
    x, y = warp_transform("EPSG:4326", "EPSG:32631", [lon], [lat])
    def sample(fname):
        try:
            with rasterio.open(find_file(fname)) as ds:
                return float(next(ds.sample([(x[0], y[0])]))[0])
        except Exception:
            return None
    vals = {"Flood score": sample("flood_score_v2.tif"),
            "Elevation m": sample("DEM_UTM.tif"),
            "HAND m": sample("HAND.tif"),
            "JRC water occurrence %": sample("JRC_Water_Occurrence_UTM.tif"),
            "Rainfall mm/year": sample("Rainfall_MeanAnnual_UTM.tif")}
    st.write(f"Clicked site: {lat:.5f}, {lon:.5f}")
    st.dataframe(pd.DataFrame([vals]), use_container_width=True)
    sc = vals["Flood score"]
    if sc is not None and sc >= 0:
        band = "Severe" if sc >= 75 else "High" if sc >= 50 else "Moderate" if sc >= 25 else "Low"
        st.write(f"Risk band: **{band}**. Verify floor level and drainage on site before deciding.")
else:
    st.info("Click anywhere on the heat map to assess that site.")

st.subheader("Scenario: flooded buildings (simulation)")
try:
    buildings = gpd.read_file(find_file("buildings_tagged.gpkg", "buildings_tagged.geojson"))
    if buildings.crs is None:
        buildings = buildings.set_crs("EPSG:32631")
    cents = buildings.geometry.centroid
    with rasterio.open(score_file) as ds:
        b = buildings.to_crs(ds.crs)
        cents = b.geometry.centroid
        bscore = np.array([v[0] for v in ds.sample(zip(cents.x, cents.y))])
    flooded = int(np.sum(bscore >= threshold))
    st.metric("Buildings at/above severe threshold", f"{flooded:,}",
              help="Simulation: threshold lowers as rainfall slider rises.")
except Exception as e:
    st.info(f"Building scenario needs buildings_tagged.gpkg in data/ ({e}).")

st.subheader("Downloadable brief")
buf = io.BytesIO()
with PdfPages(buf) as pdf:
    fig, ax = plt.subplots(figsize=(8.27, 11.69)); ax.axis("off")
    ax.text(0.05, 0.95, "Eti Osa Flood Intelligence Brief", fontsize=16, weight="bold", va="top")
    lines = [f"Total buildings analysed: {total_buildings:,}",
             f"Buildings High/Severe: {high_severe:,}",
             f"High-score land (50+): {high_area_km2:.2f} km2",
             f"Mean flood score: {valid.mean():.1f} / 100",
             "Method: AHP base 70% + HAND 15% + JRC water 10% + rainfall 5%.",
             "Limitations: DSM elevation, modelled soil, OSM buildings,",
             "coarse rainfall grid, Sentinel-1 indicative only.",
             "Est. vulnerable population (50+): 220,442 (GHSL GHS-POP 2020 modelled estimate, not census)."]
    ax.text(0.05, 0.88, "\n".join(lines), fontsize=11, va="top")
    pdf.savefig(fig); plt.close(fig)
st.download_button("Download PDF brief", buf.getvalue(),
                   "eti_osa_flood_brief.pdf", "application/pdf")
st.caption("Estimated vulnerable population: 220,442 at score 50+ "
           "(GHSL GHS-POP 2020 modelled estimate, not census).")



# --- Phase 5 UI next: 3D buildings coloured by risk ---
st.subheader("3D building footprints by risk")
st.caption("Extrusion height is visualisation only by risk tier; "
           "no building-height data is in this dataset.")
try:
    b3 = gpd.read_file(find_file("buildings_tagged.gpkg", "buildings_tagged.geojson"))
    if b3.crs is None:
        b3 = b3.set_crs("EPSG:32631")
    b3 = b3[b3["risk_tier"].isin(["High", "Severe"])].to_crs("EPSG:4326")
    colours = {"High": [255, 140, 0, 180], "Severe": [220, 0, 0, 200]}
    heights = {"High": 30, "Severe": 60}
    b3["colour"] = b3["risk_tier"].map(colours)
    b3["height"] = b3["risk_tier"].map(heights)
    layer = pdk.Layer("GeoJsonLayer", data=json.loads(b3.to_json()),
                      extruded=True, get_elevation="height",
                      get_fill_color="colour", pickable=True)
    view = pdk.ViewState(latitude=6.45, longitude=3.55, zoom=11, pitch=45)
    st.pydeck_chart(pdk.Deck(layers=[layer], initial_view_state=view,
                             map_style="road"))
except Exception as e:
    st.info(f"3D buildings need buildings_tagged.gpkg in data/ ({e}).")


# Ward table: total, High+Severe buildings, share, footprint
pivot = ward.pivot_table(index="ward", columns="risk_tier",
                         values="buildings", aggfunc="sum",
                         fill_value=0)
for col in ["Low", "Moderate", "High", "Severe", "Unclassified"]:
    if col not in pivot.columns:
        pivot[col] = 0
pivot["total"] = pivot[["Low", "Moderate", "High", "Severe",
                        "Unclassified"]].sum(axis=1)
pivot["high_severe"] = pivot["High"] + pivot["Severe"]
pivot["high_severe_share_pct"] = (
    pivot["high_severe"] / pivot["total"] * 100).round(1)
footprint = ward[ward["risk_tier"].isin(["High", "Severe"])] \
    .groupby("ward")["footprint_m2"].sum()
pivot["high_severe_footprint_m2"] = footprint.reindex(pivot.index).fillna(0)
ward_table = pivot.reset_index().sort_values(
    "high_severe_share_pct", ascending=False)

gov, hum, dev, ins = st.tabs([
    "Government & Planners", "Humanitarian", "Developers", "Insurers"])

with gov:
    st.subheader("Flood exposure by operational ward (GRID3)")
    st.write("Ranked by share of mapped buildings in High/Severe tiers. "
             "Use for drainage-planning priority; critical infrastructure "
             "(roads, schools, clinics) is not in this dataset yet. "
             "Ward rows cover buildings inside the 20 GRID3 operational "
             "wards, so ward totals are below the LGA building total.")
    st.dataframe(ward_table, use_container_width=True)
    st.download_button("Download ward exposure CSV",
                       ward_table.to_csv(index=False),
                       "eti_osa_ward_exposure.csv")

with hum:
    st.subheader("Population & shelter impact")
    st.write(f"**{high_severe:,} mapped buildings** "
             f"({high_severe_m2:,.0f} m2 footprint) are in High/Severe "
             "tiers. Estimated vulnerable population at score 50+ is "
             "**220,442** (GHSL GHS-POP 2020 modelled estimate, "
             "60.8% of 362,693 on scored land; not census).")
    st.write("Wards with the lowest High/Severe share - candidate "
             "higher-ground areas to verify on the ground before any "
             "shelter use, not declared safe zones:")
    st.dataframe(ward_table.tail(5).sort_values("high_severe_share_pct"),
                 use_container_width=True)

with dev:
    st.subheader("Site assessment guidance")
    st.write("Read the 0-100 score for a site, then verify elevation, "
             "drainage distance and floor level before deciding:")
    st.markdown(
        "- **0-25 Low:** standard drainage checks still apply.\n"
        "- **25-50 Moderate:** confirm finished floor level above "
        "local drainage.\n"
        "- **50-75 High:** flood-resilient design, raised floor, "
        "no basement storage of valuables.\n"
        "- **75-100 Severe:** specialist flood assessment before "
        "building; expect recurring water."
    )
    st.write("Parcel-level click assessment (elevation + drainage "
             "distance per plot) is the next build step.")

with ins:
    st.subheader("Portfolio loss exposure (simulated)")
    st.write(f"High/Severe footprint: **{high_severe_m2:,.0f} m2** "
             f"across {high_severe:,} mapped buildings.")
    value_per_m2 = st.number_input(
        "Assumed value per m2 (your input, any currency)",
        min_value=0.0, value=0.0, step=1000.0)
    if value_per_m2 > 0:
        st.write(f"Simulated exposed value = footprint x your rate = "
                 f"**{high_severe_m2 * value_per_m2:,.0f}**. "
                 "Simulated only - not a real Value-at-Risk or loss "
                 "estimate, and it assumes every High/Severe building "
                 "is fully exposed.")
    else:
        st.write("Enter a value per m2 to see a simulated exposure "
                 "figure. No default rate is assumed.")


st.subheader("Critical infrastructure exposure")
try:
    infra = pd.read_csv(find_file("critical_infrastructure_summary.csv"))
    st.write("Mapped OpenStreetMap education and health facilities by flood "
             "risk band. OSM is crowd-sourced and incomplete, so counts are "
             "mapped facilities only, not a full register.")
    st.dataframe(infra, use_container_width=True)
except Exception as e:
    st.info(f"Critical infrastructure summary not available ({e}).")


st.subheader("Building height and floor area (estimated)")
try:
    hs = pd.read_csv(find_file("building_height_floorarea_summary.csv"))
    st.write("GHSL 2018 average building height sampled at centroids; "
             "floors = height/3 m. Estimates only, not surveyed heights.")
    st.dataframe(hs, use_container_width=True)
except Exception as e:
    st.info(f"Height summary not available ({e}).")
st.subheader("Candidate safe zones")
st.write("Candidate higher-ground cells (score <25, HAND >=5 m, elevation "
         ">=10 m) total 0.606 km2. Candidates only until field and "
         "local-authority verification; not declared safe zones.")

st.subheader("Buildings by risk tier")
st.dataframe(tier, use_container_width=True)
st.download_button("Download tier summary CSV",
                   tier.to_csv(index=False),
                   "eti_osa_tier_summary.csv")
