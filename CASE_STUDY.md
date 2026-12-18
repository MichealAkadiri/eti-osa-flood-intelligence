# Eti Osa Flood Intelligence — Case Study

**Author:** Micheal Akadiri — GIS & Geospatial Data Analyst  
**Live dashboard:** https://eti-osa-flood-intelligence.streamlit.app/  
**Repository:** https://github.com/MichealAkadiri/eti-osa-flood-intelligence

## Problem
Eti Osa LGA in Lagos is a low-lying coastal urban area where planners, residents, developers and responders need a clear, evidence-based view of where flood susceptibility and building exposure are highest. This project turns open geospatial data into a public dashboard and downloadable brief for screening-level decisions.

## Data
Copernicus DEM GLO-30; Sentinel-2 land cover; Sentinel-1 July 2024 indicative comparison; CHIRPS mean annual rainfall; JRC Global Surface Water occurrence; iSDAsoil modelled clay; OpenStreetMap buildings and mapped education/health facilities; GRID3 operational wards; GHSL population and building-height estimates.

## Method
Version 1 used AHP weighted overlay of eight factors: elevation 23%, TWI 15%, slope 15%, land cover 15%, distance to drainage 9%, distance to coast/lagoon 9%, soil clay 9%, drainage density 5% (consistency ratio 0.0089). Version 2 integrated that base score (70%) with HAND approximation (15%), JRC historical water (10%) and CHIRPS rainfall (5%) into a continuous 0–100 flood score. Buildings were tagged by centroid into Low, Moderate, High and Severe tiers. The Streamlit dashboard adds a heat map, satellite basemap, layer toggle, rainfall scenario slider, parcel click screening, KPI cards, audience views, 3D buildings, critical infrastructure, estimated height/floor area, candidate safe zones and PDF/CSV downloads.

## Key findings
- Scored land: 172.07 km². High + Very High susceptibility: 91.56 km² (53.2%).
- Version 2 mean flood score: 58.4; high-score land at 50+: 118.41 km².
- Mapped buildings: 67,694. High/Severe by centroid: 32,123. By intersect with High/Very High susceptibility: 39,249 (58.0%).
- Estimated population on scored land: 362,693; estimated 220,442 (60.8%) at score 50+ (GHSL GHS-POP 2020 modelled estimate, not census).
- Mapped education/health facilities on scored land: 91; 38 in High/Severe bands (OpenStreetMap/HOT mapped facilities only).
- Candidate higher-ground safe-zone cells: 0.606 km², requiring field and local-authority verification.

## Limitations
Copernicus DEM is a surface model, not bare-earth terrain. Soil clay and population/height layers are modelled estimates. OpenStreetMap completeness varies. HAND is a straight-line nearest-drainage approximation, not flow-path HAND. Rainfall is coarse-grid mean annual data. Sentinel-1 comparison is indicative only and does not independently confirm the model. Ward statistics cover 87.3% of scored land. Parcel click is screening only; verify floor level and drainage on site.

## Use
Use the dashboard to prioritise wards and sites for field checks, drainage review, development screening and emergency preparedness. Do not use it as a substitute for surveyed flood levels, engineering design or official warnings.
