# Method — Eti Osa flood susceptibility

## Reference grid

- CRS: WGS 1984 UTM Zone 31N (EPSG:32631)
- Cell size: 30.75407629 m; snap raster and extent from the projected DEM;
  mask = Eti Osa boundary. One cell ≈ 0.000946 km².

## Factor preparation

- **Elevation / slope:** Copernicus DEM GLO-30 clipped and projected;
  slope in degrees (mean 1.07°, max 15.82°; mean elevation 3.27 m, max 22.67 m).
- **Hydrology:** Fill → D8 Flow Direction → Flow Accumulation.
  Drainage extracted with `Con("FlowAcc_Flow1" > 1000, 1)` (88 segments).
- **TWI:** `Ln(((FlowAcc + 1) * 30.75407629) / Con(Slope > 0, Tan(Slope * 0.01745329252), 0.001))`.
  Flat cells use the 0.001 tangent floor, so TWI is inflated on near-flat lagoon/coast edges.
- **Distance to drainage:** Euclidean Distance from the drainage network (0–2,459 m).
- **Drainage density:** Line Density, 1,000 m search radius, km/km² (0–2.40).
- **Distance to coast/lagoon:** NDWI from Sentinel-2 B03/B08 → water mask (NDWI > 0)
  → polygons → keep water bodies ≥ 10,000 m² (14 bodies) → Euclidean Distance (0–7,779 m).
- **LULC:** Sentinel-2 B02/B03/B04/B08 composite, supervised Maximum Likelihood.
  Built-up 70.3%, Vegetation 14.3%, Water 13.4%, Wetland/Bareland 2.0% of the LGA.
  No accuracy assessment yet.
- **Soil clay:** iSDAsoil clay 0–20 cm subset, reprojected bilinearly onto the
  DEM grid (18–45% inside the LGA, mean 28.4%). Modelled prediction, not a field survey.
- **Rainfall excluded:** CHIRPS grid (~5.5 km) too coarse inside one 201.73 km² LGA;
  a 1991–2020 mean-annual layer (1,629–1,848 mm/yr) was prepared and kept but not weighted.

## Reclassification (5 = most susceptible)

| Factor | 5 | 4 | 3 | 2 | 1 |
|---|---|---|---|---|---|
| Elevation (m) | <2 | 2–5 | 5–10 | 10–15 | >15 |
| Slope (°) | <1 | 1–2 | 2–4 | 4–7 | >7 |
| TWI | >14 | 11–14 | 9–11 | 7–9 | <7 |
| LULC | Built-up | Wetland/Bareland | — | Vegetation | — (Water = NoData) |
| Distance to drainage (m) | <100 | 100–300 | 300–600 | 600–1,000 | >1,000 |
| Distance to coast/lagoon (m) | <250 | 250–750 | 750–1,500 | 1,500–3,000 | >3,000 |
| Soil clay (%) | >35 | 30–35 | 25–30 | 20–25 | <20 |
| Drainage density (km/km²) | >1.5 | 1.0–1.5 | 0.5–1.0 | 0.25–0.5 | <0.25 |

Soil NoData gaps on land were filled with a neutral score of 3
(`Con(IsNull("Soil_Clay_R"), 3, "Soil_Clay_R")`); water stays masked by the LULC NoData.
Raw flow accumulation was not weighted separately, as it already sits inside TWI and drainage.

## AHP weights

Pairwise comparisons (Saaty scale) form four tiers: Elevation alone at the top;
TWI = Slope = LULC; Distance to drainage = Distance to coast/lagoon = Soil clay;
Drainage density last. Calculated weights: Elevation 22.94%; TWI/Slope/LULC 15.36% each;
the three proximity/soil factors 8.73% each; Drainage density 4.82%.
λmax = 8.0877, consistency ratio = **0.0089** (limit 0.10).
Whole-percent weights used in Weighted Overlay: **23 / 15 / 15 / 15 / 9 / 9 / 9 / 5**.

## Buildings at risk

High (4) and Very High (5) cells were polygonised and intersected with
67,694 OpenStreetMap building footprints (projected to UTM Zone 31N):
**39,249 buildings (58.0%)** intersect High/Very High land.
OpenStreetMap coverage may be incomplete, so this is a share of mapped buildings.

## Ward statistics

Tabulate Area (zone = GRID3 operational ward, 20 wards; class raster =
Flood_Susc) gives class areas per ward, in [ward_results.csv](ward_results.csv),
ranked by the share of each ward's scored land in High/Very High.
Ajiran/Osapa ranks first (11.14 of 13.97 km², 79.8%), then Maroko/Okun Alfa
(72.8%) and Igbo-Efon/Maiyegun (69.3%); Kuramo School/Lekki is last (15.3%).
Coverage caveat: the ward polygons contain 150.25 km² of the 172.07 km² of
scored land (87.3%), so ward areas do not sum to the LGA totals above
(ward High/Very High sums to 74.0 km² of the LGA's 91.56 km²). Percentages are
therefore shares of scored land inside each ward, not shares of the LGA.
These are GRID3 operational wards, not INEC registration areas.

## Indicative historical comparison (Sentinel-1, July 2024)

A raw Sentinel-1 VV change layer (21 Jun vs 3 Jul 2024, threshold on
uncalibrated DN values, no speckle filtering or terrain correction) was
projected onto the susceptibility grid. Of 1,359 possible-flood cells on
scored land (1.29 km²), 608 cells (0.58 km², **44.7%**) fall in the High and
Very High classes — below the 53.2% share those classes occupy of the land.
This indicative comparison therefore does **not** independently confirm the
model; urban SAR backscatter, speckle and the crude threshold limit its
value. It is reported for transparency, not as validation.
