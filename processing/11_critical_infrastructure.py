"""Tag OSM education/health facilities with flood score.

Source: HOT OSM Nigeria education and health facilities via HDX.
OSM is crowd-sourced and incomplete; counts are mapped facilities only.
"""
import geopandas as gpd
import pandas as pd
import rasterio
import numpy as np

frames = []
for path, category in [("education_facilities.geojson", "Education"),
                       ("health_facilities.geojson", "Health")]:
    g = gpd.read_file(path).cx[3.38:3.67, 6.39:6.53].copy()
    g["category"] = category
    frames.append(g)
g = gpd.GeoDataFrame(pd.concat(frames, ignore_index=True), crs="EPSG:4326")
u = g.to_crs("EPSG:32631")
centres = u.geometry.centroid
with rasterio.open("flood_score_v2.tif") as ds:
    g["flood_score"] = [v[0] for v in ds.sample(zip(centres.x, centres.y))]
g = g[g["flood_score"] >= 0]
g["risk_band"] = pd.cut(g["flood_score"], [-1, 25, 50, 75, 101],
                        labels=["Low", "Moderate", "High", "Severe"])
out = g[["category", "name", "flood_score", "risk_band", "geometry"]]
out.to_file("critical_infrastructure.geojson", driver="GeoJSON")
print(out.groupby(["category", "risk_band"], observed=True).size())
