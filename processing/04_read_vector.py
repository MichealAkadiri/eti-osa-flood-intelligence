"""Lesson 4: read vector data (ward polygons) with GeoPandas."""
import geopandas as gpd

wards = gpd.read_file("Eti_Osa_Wards_UTM.shp")

print("Coordinate system:", wards.crs)
print("Number of wards:", len(wards))
print("Columns:", list(wards.columns))

wards["area_km2_calc"] = wards.geometry.area / 1_000_000
print(wards[["ward", "area_km2_calc"]].sort_values("area_km2_calc", ascending=False).to_string(index=False))
print("Total ward area km2:", round(wards["area_km2_calc"].sum(), 2))
