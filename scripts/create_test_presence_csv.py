import arcpy
import os
import csv

project_dir = r"C:\Users\pierc\OneDrive\Documents\Classes\5_Spring26\GEOG546_Programming\wpbr_project"

template_raster = os.path.join(project_dir, "outputs", "dem_clipped.tif")

presence_dir = os.path.join(project_dir, "data", "Raw", "presence")
os.makedirs(presence_dir, exist_ok=True)

output_csv = os.path.join(presence_dir, "wpbr_presence.csv")

desc = arcpy.Describe(template_raster)
extent = desc.extent

center_x = (extent.XMin + extent.XMax) / 2
center_y = (extent.YMin + extent.YMax) / 2

sr = desc.spatialReference
wgs84 = arcpy.SpatialReference(4326)

point_geom = arcpy.PointGeometry(arcpy.Point(center_x, center_y), sr)
point_wgs84 = point_geom.projectAs(wgs84)

lon = point_wgs84.centroid.X
lat = point_wgs84.centroid.Y

with open(output_csv, "w", newline="") as f:
    writer = csv.writer(f)
    writer.writerow(["observation_id", "longitude", "latitude"])
    writer.writerow(["test_center", lon, lat])

print(f"Test presence CSV created: {output_csv}")
print(f"Longitude: {lon}")
print(f"Latitude: {lat}")