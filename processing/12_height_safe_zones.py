"""Estimated building height/floor area and candidate safe zones.

Height: GHSL GHS-BUILT-H average gross building height 2018 (~100 m grid),
sampled at building centroids. Floors = height/3 m, minimum 1.
Floor area = footprint x estimated floors. All values are estimates.
Safe-zone candidates: score <25, HAND >=5 m, elevation >=10 m.
Candidates only until field/local-authority verification.
"""
import geopandas as gpd
import numpy as np
import rasterio

b = gpd.read_file("buildings_tagged.gpkg")
ll = gpd.GeoSeries(b.geometry.centroid, crs=b.crs).to_crs("EPSG:4326")
with rasterio.open("GHSL_Building_Height_2018_EtiOsa.tif") as ds:
    h = np.array([v[0] for v in ds.sample(zip(ll.x, ll.y))], dtype=float)
h[(h <= 0) | (h > 200)] = np.nan
b["height_m_est"] = h
b["footprint_m2"] = b.geometry.area
b["floors_est"] = np.maximum(1, np.round(h / 3))
b["floor_area_m2_est"] = b["footprint_m2"] * b["floors_est"]
print(b.groupby("risk_tier")[["height_m_est", "floor_area_m2_est"]].agg(["count", "mean", "sum"]))

def read(f):
    with rasterio.open(f) as ds:
        return ds.read(1), ds.profile
score, prof = read("flood_score_v2.tif")
hand, _ = read("HAND.tif")
dem, _ = read("DEM_UTM.tif")
hgt = min(score.shape[0], hand.shape[0], dem.shape[0])
wid = min(score.shape[1], hand.shape[1], dem.shape[1])
cand = (score[:hgt, :wid] >= 0) & (score[:hgt, :wid] < 25) & \
       (hand[:hgt, :wid] >= 5) & (dem[:hgt, :wid] >= 10)
print("Candidate safe-zone cells:", int(cand.sum()))
