"""
Eti Osa Version 2 - Phase 4, step 1
Tag every mapped building Low / Moderate / High / Severe.

Put these files in ONE folder, then run:  python 06_tag_buildings.py
  - Eti_Buildings_UTM.shp  (+ .shx .dbf .prj)
  - Flood_Susceptibility.tif
  - Eti_Osa_Wards_UTM.shp  (+ .shx .dbf .prj)   [optional, for ward summary]

Tier rule (from Version 1 classes, stated openly):
  class 1-2 = Low | class 3 = Moderate | class 4 = High | class 5 = Severe
Each building is sampled at its centroid. Buildings whose centroid falls
on water / NoData are reported as Unclassified, never guessed.

Outputs:
  buildings_tagged.geojson      every building with tier + footprint area
  building_tier_summary.csv     count + footprint m2 per tier
  building_ward_summary.csv     count + footprint m2 per ward and tier
"""
import geopandas as gpd
import rasterio

TIER = {1: "Low", 2: "Low", 3: "Moderate", 4: "High", 5: "Severe"}
ORDER = ["Low", "Moderate", "High", "Severe", "Unclassified"]

buildings = gpd.read_file("Eti_Buildings_UTM.shp")
print(f"Buildings read: {len(buildings):,}  CRS: {buildings.crs}")

with rasterio.open("Flood_Susceptibility.tif") as src:
    if buildings.crs != src.crs:
        buildings = buildings.to_crs(src.crs)
    centroids = buildings.geometry.centroid
    coords = list(zip(centroids.x, centroids.y))
    classes = [int(v[0]) for v in src.sample(coords)]

buildings["susc_class"] = classes
buildings["risk_tier"] = [TIER.get(c, "Unclassified") for c in classes]
buildings["footprint_m2"] = buildings.geometry.area.round(1)

summary = (buildings.groupby("risk_tier")
           .agg(buildings=("risk_tier", "size"),
                footprint_m2=("footprint_m2", "sum"))
           .reindex([t for t in ORDER if t in set(buildings["risk_tier"])])
           .reset_index())
summary["share_pct"] = (100 * summary["buildings"] / len(buildings)).round(1)
print(summary.to_string(index=False))
summary.to_csv("building_tier_summary.csv", index=False)

try:
    wards = gpd.read_file("Eti_Osa_Wards_UTM.shp").to_crs(buildings.crs)
    name_col = next(c for c in wards.columns if c.lower() not in ("geometry",))
    joined = gpd.sjoin(buildings, wards[[name_col, "geometry"]],
                       how="left", predicate="within")
    ward_summary = (joined.groupby([name_col, "risk_tier"])
                    .agg(buildings=("risk_tier", "size"),
                         footprint_m2=("footprint_m2", "sum"))
                    .reset_index())
    ward_summary.to_csv("building_ward_summary.csv", index=False)
    print(f"Ward summary saved ({ward_summary[name_col].nunique()} wards).")
except Exception as e:
    print(f"Ward summary skipped: {e}")

buildings.to_file("buildings_tagged.geojson", driver="GeoJSON")
print("Saved: buildings_tagged.geojson, building_tier_summary.csv")
print("Check: High + Severe should be close to 39,249 (Version 1 count).")
