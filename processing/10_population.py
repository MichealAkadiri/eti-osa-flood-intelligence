"""Estimated vulnerable population from GHSL GHS-POP 2020.

Population per ~1 km cell is spread evenly over the flood-score grid
(area-weighted), then summed where score >= 50 and >= 75.
This is a modelled estimate (GHSL 2020), not a census count.
"""
import rasterio
from rasterio.warp import reproject, Resampling
import numpy as np

with rasterio.open("flood_score_v2.tif") as ref:
    score = ref.read(1)
    transform, crs, shape = ref.transform, ref.crs, score.shape
land = score >= 0

with rasterio.open("GHSL_Population_2020_EtiOsa.tif") as src:
    pop_src = src.read(1).astype("float64")
    pop_src[pop_src < 0] = 0
    # people per square metre in source cells (~1 km at this latitude)
    src_cell_m2 = abs(src.transform.a * 111320) * abs(src.transform.e * 110540)
    density = pop_src / src_cell_m2
    dens_grid = np.zeros(shape, dtype="float64")
    reproject(source=density, destination=dens_grid,
              src_transform=src.transform, src_crs=src.crs,
              dst_transform=transform, dst_crs=crs,
              resampling=Resampling.bilinear)

cell_m2 = abs(transform.a * transform.e)
pop_grid = dens_grid * cell_m2
total = pop_grid[land].sum()
high = pop_grid[land & (score >= 50)].sum()
severe = pop_grid[land & (score >= 75)].sum()
print("Estimated population on scored land:", round(float(total)))
print("Estimated population score 50+:", round(float(high)),
      f"({high/total*100:.1f}%)")
print("Estimated population score 75+:", round(float(severe)),
      f"({severe/total*100:.1f}%)")
print("Source: GHSL GHS-POP 2020, modelled estimate, not census.")
