"""Lesson 1: read the Eti Osa flood susceptibility raster with Python.

Put flood_susceptibility.tif in the same folder as this script, then run it.
It should reproduce the ArcMap results exactly.
"""
import rasterio
import numpy as np

with rasterio.open("flood_susceptibility.tif") as ds:
    print("Coordinate system:", ds.crs)
    print("Width x Height:", ds.width, "x", ds.height)
    print("Cell size (m):", ds.res)
    print("NoData value:", ds.nodata)
    data = ds.read(1)

labels = {1: "Very Low", 2: "Low", 3: "Moderate", 4: "High", 5: "Very High"}
cell_km2 = 30.75407629 ** 2 / 1_000_000

total = 0
for value, label in labels.items():
    count = int(np.sum(data == value))
    total += count
    print(label, count, "cells =", round(count * cell_km2, 2), "km2")

print("Total land scored:", total, "cells =", round(total * cell_km2, 2), "km2")
