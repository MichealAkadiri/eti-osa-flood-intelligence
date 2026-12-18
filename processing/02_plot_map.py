"""Lesson 2: plot the susceptibility raster as a map with matplotlib."""
import rasterio
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap, BoundaryNorm
from matplotlib.patches import Patch

with rasterio.open("flood_susceptibility.tif") as ds:
    data = ds.read(1).astype(float)
    data[data == ds.nodata] = np.nan
    extent = [ds.bounds.left, ds.bounds.right, ds.bounds.bottom, ds.bounds.top]

colours = ["#1a7a1a", "#7ed321", "#f8e71c", "#d98e04", "#e02020"]
labels = ["Very Low", "Low", "Moderate", "High", "Very High"]
cmap = ListedColormap(colours)
norm = BoundaryNorm([0.5, 1.5, 2.5, 3.5, 4.5, 5.5], cmap.N)

fig, ax = plt.subplots(figsize=(12, 5))
ax.imshow(data, cmap=cmap, norm=norm, extent=extent)
ax.set_title("Flood Susceptibility, Eti Osa LGA (Python)")
ax.set_xlabel("Easting (m, UTM Zone 31N)")
ax.set_ylabel("Northing (m)")
ax.legend(handles=[Patch(color=c, label=l) for c, l in zip(colours, labels)],
          loc="lower right", title="Susceptibility")
plt.tight_layout()
plt.savefig("eti_osa_python_map.png", dpi=200)
print("Saved eti_osa_python_map.png")
