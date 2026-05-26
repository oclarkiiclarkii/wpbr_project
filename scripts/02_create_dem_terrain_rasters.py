"""
02_create_dem_terrain_rasters.py

Purpose:
Generate terrain-derived raster layers for the WPBR habitat suitability model.

Outputs:
- Clipped DEM
- Slope, in degrees
- Slope, in radians
- Aspect, in degrees
- Northness
- Filled DEM
- Flow direction
- Flow accumulation
- Topographic Wetness Index, TWI
"""

import arcpy
from arcpy.sa import *
import os
import math

# ==================================================
# USER INPUTS
# ==================================================
# Collaborators:
# Change ONLY this section for your computer/data.
# ==================================================

project_dir = r"C:\Users\pierc\OneDrive\Documents\Classes\5_Spring26\GEOG546_Programming\wpbr_project"

dem_path = os.path.join(
    project_dir,
    "data",
    "Raw",
    "dem",
    "cdem.tif"
)

study_area = os.path.join(
    project_dir,
    "data",
    "Raw",
    "study_area",
    "WPBR_StudyArea.shp"
)

output_dir = os.path.join(project_dir, "outputs")

# ==================================================
# OUTPUT FILE PATHS
# ==================================================

os.makedirs(output_dir, exist_ok=True)

dem_clip = os.path.join(output_dir, "dem_clipped.tif")
slope_deg = os.path.join(output_dir, "slope_degrees.tif")
slope_rad = os.path.join(output_dir, "slope_radians.tif")
aspect_deg = os.path.join(output_dir, "aspect_degrees.tif")
northness = os.path.join(output_dir, "northness.tif")
filled_dem = os.path.join(output_dir, "dem_filled.tif")
flow_dir = os.path.join(output_dir, "flow_direction.tif")
flow_acc = os.path.join(output_dir, "flow_accumulation.tif")
twi = os.path.join(output_dir, "twi.tif")

# ==================================================
# SETUP
# ==================================================

print("Starting DEM terrain raster processing...", flush=True)

arcpy.CheckOutExtension("Spatial")
arcpy.env.overwriteOutput = True

print("DEM path:", dem_path, flush=True)
print("Study area path:", study_area, flush=True)
print("DEM exists?", arcpy.Exists(dem_path), flush=True)
print("Study area exists?", arcpy.Exists(study_area), flush=True)
print("Outputs will be saved to:", output_dir, flush=True)

if not arcpy.Exists(dem_path):
    raise FileNotFoundError(f"DEM not found: {dem_path}")

if not arcpy.Exists(study_area):
    raise FileNotFoundError(f"Study area shapefile not found: {study_area}")

# ==================================================
# CLIP DEM
# ==================================================

print("Clipping DEM to study area...", flush=True)

arcpy.management.Clip(
    in_raster=dem_path,
    rectangle="#",
    out_raster=dem_clip,
    in_template_dataset=study_area,
    nodata_value="#",
    clipping_geometry="ClippingGeometry",
    maintain_clipping_extent="MAINTAIN_EXTENT"
)

print("DEM clipping complete.", flush=True)

# Use clipped DEM as processing template
arcpy.env.workspace = output_dir
arcpy.env.snapRaster = dem_clip
arcpy.env.cellSize = dem_clip
arcpy.env.extent = dem_clip
arcpy.env.mask = study_area

# ==================================================
# SLOPE
# ==================================================

print("Calculating slope in degrees...", flush=True)

slope_deg_raster = Slope(
    in_raster=dem_clip,
    output_measurement="DEGREE"
)
slope_deg_raster.save(slope_deg)

print("Slope in degrees complete.", flush=True)

print("Converting slope to radians...", flush=True)

slope_rad_raster = Raster(slope_deg) * math.pi / 180
slope_rad_raster.save(slope_rad)

print("Slope in radians complete.", flush=True)

# ==================================================
# ASPECT AND NORTHNESS
# ==================================================

print("Calculating aspect...", flush=True)

aspect_deg_raster = Aspect(dem_clip)
aspect_deg_raster.save(aspect_deg)

print("Aspect complete.", flush=True)

print("Calculating northness...", flush=True)

aspect_rad = Raster(aspect_deg) * math.pi / 180

northness_raster = Con(
    Raster(aspect_deg) == -1,
    0,
    Cos(aspect_rad)
)
northness_raster.save(northness)

print("Northness complete.", flush=True)

# ==================================================
# FLOW ACCUMULATION
# ==================================================

print("Filling DEM sinks...", flush=True)

filled_dem_raster = Fill(dem_clip)
filled_dem_raster.save(filled_dem)

print("Filled DEM complete.", flush=True)

print("Calculating flow direction...", flush=True)

flow_dir_raster = FlowDirection(
    in_surface_raster=filled_dem,
    flow_direction_type="D8"
)
flow_dir_raster.save(flow_dir)

print("Flow direction complete.", flush=True)

print("Calculating flow accumulation...", flush=True)

flow_acc_raster = FlowAccumulation(flow_dir)
flow_acc_raster.save(flow_acc)

print("Flow accumulation complete.", flush=True)

# ==================================================
# TWI
# ==================================================

print("Calculating TWI...", flush=True)

min_slope_rad = 0.001

safe_slope = Con(
    Raster(slope_rad) < min_slope_rad,
    min_slope_rad,
    Raster(slope_rad)
)

twi_raster = Ln(
    (Raster(flow_acc) + 1) / Tan(safe_slope)
)
twi_raster.save(twi)

print("TWI complete.", flush=True)

# ==================================================
# FINISH
# ==================================================

arcpy.CheckInExtension("Spatial")

print("DEM terrain raster processing complete.", flush=True)
print(f"Outputs saved to: {output_dir}", flush=True)