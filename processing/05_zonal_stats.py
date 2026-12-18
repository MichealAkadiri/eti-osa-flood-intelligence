"""Lesson 5: zonal statistics - susceptibility classes inside each ward.

Same as ArcMap Tabulate Area, done in Python.
"""
import geopandas as gpd
import rasterio
from rasterio.mask import mask
import numpy as np

wards = gpd.read_file("Eti_Osa_Wards_UTM.shp")
cell_km2 = 30.75407629 ** 2 / 1_000_000
rows = []

with rasterio.open("flood_susceptibility.tif") as ds:
    for _, ward in wards.iterrows():
        clipped, _ = mask(ds, [ward.geometry], crop=True, nodata=127)
        data = clipped[0]
        land = int(np.sum((data >= 1) & (data <= 5)))
        high = int(np.sum((data == 4) | (data == 5)))
        pct = round(high / land * 100, 1) if land else 0
        rows.append((ward["ward"], round(land * cell_km2, 2), round(high * cell_km2, 2), pct))

for name, land_km2, high_km2, pct in sorted(rows, key=lambda r: -r[3]):
    print(name, "| land", land_km2, "km2 | High+VeryHigh", high_km2, "km2 |", pct, "%")
