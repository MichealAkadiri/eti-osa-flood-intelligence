"""Version 2: HAND - height above nearest drainage (approximation).

HAND = DEM elevation minus elevation of the nearest drainage cell.
Nearest is straight-line distance, not flow-path distance; state this
limitation. A flow-path HAND needs pysheds/WhiteboxTools.
"""
import rasterio
import numpy as np
from scipy.ndimage import distance_transform_edt

with rasterio.open("DEM_UTM.tif") as ds:
    dem = ds.read(1).astype("float32")
    profile = ds.profile.copy()
    dem_nodata = ds.nodata
with rasterio.open("Drainage_Raster.tif") as ds:
    drainage = ds.read(1)

# Align drainage to DEM shape if needed (same grid expected)
h = min(dem.shape[0], drainage.shape[0])
w = min(dem.shape[1], drainage.shape[1])
dem, drainage = dem[:h, :w], drainage[:h, :w]

is_drainage = drainage == 1
_, indices = distance_transform_edt(~is_drainage, return_indices=True)
nearest_drain_elev = dem[indices[0], indices[1]]
hand = np.clip(dem - nearest_drain_elev, 0, None).astype("float32")
if dem_nodata is not None:
    hand[dem == dem_nodata] = -9999

profile.update(dtype="float32", nodata=-9999, count=1,
               height=h, width=w)
with rasterio.open("HAND.tif", "w", **profile) as out:
    out.write(hand, 1)

valid = hand[hand >= 0]
print("HAND min", round(float(valid.min()), 2),
      "mean", round(float(valid.mean()), 2),
      "max", round(float(valid.max()), 2), "m")
for lo, hi in [(0, 1), (1, 2), (2, 5), (5, 10), (10, 999)]:
    cells = int(np.sum((valid >= lo) & (valid < hi)))
    print(f"HAND {lo}-{hi} m:", cells, "cells",
          round(cells / len(valid) * 100, 1), "%")
print("Saved HAND.tif")
