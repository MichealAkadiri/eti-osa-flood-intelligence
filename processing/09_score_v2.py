"""Version 2 score: base AHP score + HAND + JRC water + rainfall.

Weights stated openly: base flood score 70%, HAND 15%,
JRC historical water occurrence 10%, CHIRPS rainfall 5%.
Rainfall is coarse (~5.5 km), so it gets the smallest weight.
"""
import rasterio
from rasterio.warp import reproject, Resampling
import numpy as np

def aligned(filename, shape, transform, crs, nodata):
    with rasterio.open(filename) as src:
        out = np.full(shape, nodata, dtype="float32")
        reproject(source=rasterio.band(src, 1), destination=out,
                  dst_transform=transform, dst_crs=crs,
                  dst_nodata=nodata, resampling=Resampling.bilinear)
    return out

with rasterio.open("flood_score_0_100.tif") as ref:
    base = ref.read(1)
    profile, transform, crs = ref.profile.copy(), ref.transform, ref.crs
    shape = base.shape
land = base >= 0

hand = aligned("HAND.tif", shape, transform, crs, -9999)
hand_norm = 1 - np.clip(hand, 0, 5) / 5          # 0 m = 1, 5 m+ = 0

jrc = aligned("JRC_Water_Occurrence_UTM.tif", shape, transform, crs, 255)
jrc_norm = np.clip(jrc, 0, 100) / 100

rain = aligned("Rainfall_MeanAnnual_UTM.tif", shape, transform, crs, -9999)
rmin, rmax = np.nanmin(rain[rain > 0]), np.nanmax(rain[rain > 0])
rain_norm = np.clip((rain - rmin) / (rmax - rmin), 0, 1)
print("Rainfall range mm/year:", round(float(rmin), 1), "-", round(float(rmax), 1))

score_v2 = (base * 0.70 + hand_norm * 100 * 0.15
            + jrc_norm * 100 * 0.10 + rain_norm * 100 * 0.05)
score_v2[~land] = -9999
profile.update(dtype="float32", nodata=-9999, count=1)
with rasterio.open("flood_score_v2.tif", "w", **profile) as out:
    out.write(score_v2.astype("float32"), 1)

valid = score_v2[land]
print("Score V2 min", round(float(valid.min()), 1),
      "mean", round(float(valid.mean()), 1),
      "max", round(float(valid.max()), 1))
for lo, hi, label in [(0, 25, "Low"), (25, 50, "Moderate"),
                      (50, 75, "High"), (75, 100.01, "Severe")]:
    cells = int(np.sum((valid >= lo) & (valid < hi)))
    print(label, cells, "cells", round(cells / len(valid) * 100, 1), "%")
print("Saved flood_score_v2.tif")
