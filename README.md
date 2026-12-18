# Eti Osa Flood Susceptibility (Lagos, Nigeria)

AHP-weighted overlay flood-susceptibility analysis for Eti Osa LGA, Lagos,
built in ArcGIS 10.8 (WGS 1984 UTM Zone 31N, ~30.8 m cells).

![Flood susceptibility map](map/flood-susceptibility-map.png)

## Key findings

- **High + Very High susceptibility: 91.56 km² — 53.2% of the land scored.**
- **39,249 of 67,694 mapped buildings (58.0%)** fall in those classes.
- Very Low susceptibility is effectively absent (4 cells), reflecting how low
  and flat the LGA is (mean elevation 3.27 m).
- Cross-check: 70.6% of mapped buildings sit on land below 5 m elevation.
- By ward (GRID3 operational wards), Ajiran/Osapa has the highest share of
  High/Very High land (79.8% of its scored land), followed by Maroko/Okun Alfa
  (72.8%) and Igbo-Efon/Maiyegun (69.3%); Kuramo School/Lekki is lowest (15.3%).
  The 20 wards contain 150.25 km² of the 172.07 km² scored land (87.3%), so
  ward percentages are shares inside each ward, not shares of the LGA.
  Full ward table: [ward_results.csv](ward_results.csv).
- Indicative historical comparison: of 1,359 July 2024 Sentinel-1
  possible-flood cells on scored land, 608 (44.7%) fall in High/Very High.
  That is below the 53.2% of land those classes occupy, so this crude,
  uncalibrated radar comparison does not independently confirm the model;
  it is reported for transparency, not as validation.

| Class | Cells | Area (km²) | Share of land |
|---|---:|---:|---:|
| Very Low (1) | 4 | 0.00 | 0.0% |
| Low (2) | 6,072 | 5.74 | 3.3% |
| Moderate (3) | 79,050 | 74.77 | 43.5% |
| High (4) | 90,855 | 85.93 | 49.9% |
| Very High (5) | 5,948 | 5.63 | 3.3% |
| **Total land scored** | **181,929** | **172.07** | **100%** |

## Method

Eight factors were reclassified to a common 1–5 scale (5 = most susceptible)
and combined by weighted overlay. Weights were derived by Analytical Hierarchy
Process (AHP) pairwise comparison, consistency ratio **0.0089**:

| Factor | Weight |
|---|---:|
| Elevation | 23% |
| Topographic Wetness Index (TWI) | 15% |
| Slope | 15% |
| Land use / land cover | 15% |
| Distance to drainage | 9% |
| Distance to coast / lagoon | 9% |
| Soil clay content | 9% |
| Drainage density | 5% |

Water bodies are masked out of the model. Rainfall was excluded because the
available grid (~5.5 km) is too coarse to vary meaningfully inside one LGA.
Full breaks, parameters and decisions are in [METHOD.md](METHOD.md);
class areas are in [results.csv](results.csv).

## Maps

![Building exposure map](map/building-exposure-map.png)

![Indicative historical flood comparison](map/historical-comparison-map.png)

## Data sources

- Copernicus DEM GLO-30
- Sentinel-2 L2A, 20 Dec 2024 (tile T31NEH) — NDWI water mask, NDVI, supervised LULC
- Sentinel-1 VV, 21 Jun and 3 Jul 2024 — indicative possible-flood comparison only
- iSDAsoil clay content, 0–20 cm (30 m modelled prediction)
- OpenStreetMap buildings via Geofabrik (67,694 mapped buildings)
- GRID3 operational wards (20 wards; not INEC registration areas)
- Eti Osa LGA boundary

## Limitations

- The Copernicus DEM is a surface model (DSM), so buildings and trees can
  raise cells in built-up areas; this affects elevation, slope and TWI.
- Soil clay is a modelled prediction, not a field survey; small gaps were
  filled with a neutral score of 3.
- Land cover is a supervised Maximum Likelihood classification without an
  accuracy assessment yet.
- Building counts cover mapped OpenStreetMap buildings only and may undercount
  the true total. A building counted if any part intersected a High/Very High cell.
- AHP weights are structured expert judgment, not measured flood probabilities.
- Drainage was extracted at a flow-accumulation threshold of 1,000 cells;
  drainage density used a 1,000 m search radius.
- The Sentinel-1 comparison uses raw, uncalibrated change values with no
  speckle filtering or terrain correction, so it is indicative only.

## Interactive map (Streamlit)

The dashboard is `app/app.py` (Version 2, described below). The
Version 1 classified raster is `data/flood_susceptibility.tif`
(classes 1–5, UTM Zone 31N, exported from ArcMap with **Use Renderer
unticked** so the file holds class values, not colours).

Run it locally from the repository root:

```bash
pip install -r requirements.txt
streamlit run app/app.py
```

To publish it, deploy this repository on Streamlit Community Cloud
with `app/app.py` as the entry point.

## Author

Micheal Akadiri — Urban and Regional Planning; GIS, remote sensing and spatial analysis.

## Version 2 — Flood Intelligence Dashboard

Version 2 upgrades the classified map to a continuous **0–100 flood score**
and an audience dashboard (`app/app.py`, Streamlit + Folium + PyDeck).

Score construction, stated openly: base AHP score 70% + HAND
(height above nearest drainage) 15% + JRC historical water occurrence 10% +
CHIRPS mean annual rainfall 5% (smallest weight because the rainfall grid
is coarse, ~5.5 km). HAND here is straight-line nearest drainage, not
flow-path HAND.

Version 2 results:
- Score mean 58.4, max 95.3; Low 0.8%, Moderate 30.4%, High 53.1%, Severe 15.7%
- HAND mean 1.85 m; 50.4% of cells within 1 m of drainage level
- Rainfall 1,628.6–1,848.3 mm/year (CHIRPS 1991–2020 mean annual)
- Buildings by centroid tier: Low 476, Moderate 34,728, High 31,357,
  Severe 766, Unclassified 367 (High+Severe 32,123; centroid method,
  not directly comparable with the Version 1 intersect count 39,249)
- Estimated population (GHSL GHS-POP 2020, modelled, not census):
  362,693 on scored land; 220,442 (60.8%) at score 50+; 27,587 (7.6%) at 75+

Dashboard: KPI cards, rainfall scenario slider updating flooded-building
count (simulation, not hydraulic modelling), interactive heat map with
OpenStreetMap/Satellite basemaps and layer toggle, 3D building footprints
coloured by risk (extrusion is visualisation only; no height data),
Government/Humanitarian/Developers/Insurers views (insurer exposure is
simulated from a user-entered value per m²), PDF/CSV brief downloads.

Processing scripts are in `processing/` (01–10). The dashboard reads
its data from `data/`: `flood_score_v2.tif` (generated by
`processing/09_score_v2.py`), `buildings_tagged.gpkg` (67,694 tagged
buildings, geometry simplified to 1 m for web delivery; tier counts
unchanged), `building_tier_summary.csv` and
`building_ward_summary.csv`.

Critical infrastructure: 91 mapped OSM education/health facilities fall on
scored land (55 education, 36 health); 38 are High/Severe. OSM is
crowd-sourced and incomplete. See data/critical_infrastructure_summary.csv.

Building height/floor area are estimates from GHSL GHS-BUILT-H 2018
(~100 m grid): mean sampled height High 3.43 m, Severe 2.39 m;
estimated floor area High 8.45 million m2, Severe 0.22 million m2.
Candidate safe zones (score <25, HAND >=5 m, elevation >=10 m) total
0.606 km2 and require field/local-authority verification.
