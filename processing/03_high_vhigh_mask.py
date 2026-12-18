"""Lesson 3: raster calculator in Python.

Same as ArcMap Con(("Flood_Susc" == 4) | ("Flood_Susc" == 5), 1),
but written to a new GeoTIFF.
"""
import rasterio
import numpy as np

with rasterio.open("flood_susceptibility.tif") as ds:
    data = ds.read(1)
    profile = ds.profile.copy()

mask = np.where((data == 4) | (data == 5), 1, 0).astype("uint8")

profile.update(dtype="uint8", nodata=0)
with rasterio.open("high_vhigh_mask.tif", "w", **profile) as out:
    out.write(mask, 1)

cells = int(np.sum(mask == 1))
print("High + Very High cells:", cells)
print("Area km2:", round(cells * 30.75407629 ** 2 / 1_000_000, 2))
print("Saved high_vhigh_mask.tif")
