"""Version 2 Phase 3: continuous Flood Susceptibility Score 0-100.

Each reclassified factor (1-5) is normalised to 0-1 as (class-1)/4,
then combined with the Version 1 AHP weights. Water/NoData stays NoData.
"""
import rasterio
from rasterio.warp import reproject, Resampling
import numpy as np

FACTORS = {
    "Elevation_R.tif": 23,
    "TWI_R.tif": 15,
    "Slope_R.tif": 15,
    "LULC_R.tif": 15,
    "Dist_Drain_R2.tif": 9,
    "Dist_Coast_R.tif": 9,
    "soil_clay_rf.tif": 9,
    "Drain_Dens_R.tif": 5,
}

with rasterio.open("Flood_Susceptibility.tif") as ref:
    profile = ref.profile.copy()
    ref_transform, ref_crs = ref.transform, ref.crs
    shape = (ref.height, ref.width)
    land = ref.read(1)
    land_mask = (land >= 1) & (land <= 5)

score = np.zeros(shape, dtype="float32")
for filename, weight in FACTORS.items():
    with rasterio.open(filename) as src:
        aligned = np.full(shape, 127, dtype="int16")
        reproject(source=rasterio.band(src, 1), destination=aligned,
                  dst_transform=ref_transform, dst_crs=ref_crs,
                  dst_nodata=127, resampling=Resampling.nearest)
    normalised = np.clip((aligned.astype("float32") - 1) / 4, 0, 1)
    score += normalised * weight
    print(filename, "weight", weight, "done")

score[~land_mask] = -9999
profile.update(dtype="float32", nodata=-9999, count=1)
with rasterio.open("flood_score_0_100.tif", "w", **profile) as out:
    out.write(score, 1)

valid = score[land_mask]
print("Score min", round(float(valid.min()), 1),
      "mean", round(float(valid.mean()), 1),
      "max", round(float(valid.max()), 1))
for lo, hi, label in [(0, 25, "Low"), (25, 50, "Moderate"),
                      (50, 75, "High"), (75, 100.01, "Severe")]:
    cells = int(np.sum((valid >= lo) & (valid < hi)))
    print(label, cells, "cells", round(cells / len(valid) * 100, 1), "%")
print("Saved flood_score_0_100.tif")
