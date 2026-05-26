"""
07_create_ribes_buffer_raster.py

Purpose:
Create a binary raster showing areas within a specified dispersal distance
of Ribes observations.

Output:
- 1 = within buffer distance of Ribes
- 0 = outside buffer distance

This raster represents potential alternate-host influence for WPBR suitability.
"""

import os
import arcpy
from arcpy.sa import *

# ==================================================
# USER INPUTS
# ==================================================
# Collaborators:
# Change project_dir, ribes_input, and buffer_distance as needed.
# ==================================================

project_dir = r"C:\Users\pierc\OneDrive\Documents\Classes\5_Spring26\GEOG546_Programming\wpbr_project"

# Use either CSV or shapefile.
# If CSV, it must contain longitude and latitude columns.
ribes_input = os.path.join(
    project_dir,
    "data",
    "Raw",
    "ribes",
    "ribes_observations.csv"
)

x_field = "longitude"
y_field = "latitude"

# Template raster controls CRS, cell size, extent, and snap grid
template_raster = os.path.join(
    project_dir,
    "outputs",
    "dem_clipped.tif"
)

# Study area boundary used to clip final raster
study_area = os.path.join(
    project_dir,
    "data",
    "Raw",
    "study_area",
    "WPBR_StudyArea.shp"
)

# Buffer distance around Ribes observations
# Examples: "1000 Meters", "5 Kilometers"
buffer_distance = "1000 Meters"

output_raster = os.path.join(
    project_dir,
    "outputs",
    "ribes_buffer_binary.tif"
)

scratch_gdb = os.path.join(project_dir, "outputs", "scratch.gdb")

# ==================================================
# SETUP
# ==================================================

print("Starting Ribes buffer raster creation...", flush=True)

arcpy.CheckOutExtension("Spatial")
arcpy.env.overwriteOutput = True

if not arcpy.Exists(scratch_gdb):
    arcpy.management.CreateFileGDB(
        out_folder_path=os.path.dirname(scratch_gdb),
        out_name=os.path.basename(scratch_gdb)
    )

arcpy.env.workspace = scratch_gdb

print("Ribes input:", ribes_input, flush=True)
print("Template raster:", template_raster, flush=True)
print("Study area:", study_area, flush=True)
print("Buffer distance:", buffer_distance, flush=True)
print("Output raster:", output_raster, flush=True)

if not arcpy.Exists(template_raster):
    raise FileNotFoundError(f"Template raster not found: {template_raster}")

if not arcpy.Exists(study_area):
    raise FileNotFoundError(f"Study area shapefile not found: {study_area}")

# Set raster environment from template
arcpy.env.snapRaster = template_raster
arcpy.env.cellSize = template_raster
arcpy.env.extent = template_raster
arcpy.env.mask = study_area

# ==================================================
# FUNCTIONS
# ==================================================

def make_ribes_points(ribes_input, x_field, y_field, template_raster):
    """
    Convert Ribes input to projected point features.

    If input is CSV:
        Create XY points from longitude/latitude.
        Assume WGS84.
        Project to template raster CRS.

    If input is shapefile/feature class:
        Project to template raster CRS.
    """

    template_sr = arcpy.Describe(template_raster).spatialReference

    output_points = os.path.join(scratch_gdb, "ribes_points_projected")

    if arcpy.Exists(output_points):
        arcpy.management.Delete(output_points)

    input_ext = os.path.splitext(ribes_input)[1].lower()

    if input_ext == ".csv":
        print("Creating Ribes points from CSV...", flush=True)

        if not os.path.exists(ribes_input):
            raise FileNotFoundError(f"Ribes CSV not found: {ribes_input}")

        wgs84 = arcpy.SpatialReference(4326)
        xy_layer = "ribes_xy_layer"

        arcpy.management.MakeXYEventLayer(
            table=ribes_input,
            in_x_field=x_field,
            in_y_field=y_field,
            out_layer=xy_layer,
            spatial_reference=wgs84
        )

        temp_points = os.path.join(scratch_gdb, "ribes_points_wgs84")

        if arcpy.Exists(temp_points):
            arcpy.management.Delete(temp_points)

        arcpy.management.CopyFeatures(xy_layer, temp_points)

        print("Projecting Ribes points to template raster CRS...", flush=True)

        arcpy.management.Project(
            in_dataset=temp_points,
            out_dataset=output_points,
            out_coor_system=template_sr
        )

    else:
        print("Projecting Ribes shapefile/feature class...", flush=True)

        if not arcpy.Exists(ribes_input):
            raise FileNotFoundError(f"Ribes feature class not found: {ribes_input}")

        arcpy.management.Project(
            in_dataset=ribes_input,
            out_dataset=output_points,
            out_coor_system=template_sr
        )

    return output_points


def create_binary_buffer_raster(ribes_points, buffer_distance, template_raster, output_raster):
    """
    Buffer Ribes points and convert the buffer polygons to a binary raster.

    Final raster:
    - 1 = within Ribes buffer
    - 0 = outside Ribes buffer
    """

    ribes_buffer = os.path.join(scratch_gdb, "ribes_buffer")
    buffer_raster_temp = os.path.join(scratch_gdb, "ribes_buffer_temp")

    if arcpy.Exists(ribes_buffer):
        arcpy.management.Delete(ribes_buffer)

    if arcpy.Exists(buffer_raster_temp):
        arcpy.management.Delete(buffer_raster_temp)

    print("Buffering Ribes points...", flush=True)

    arcpy.analysis.Buffer(
        in_features=ribes_points,
        out_feature_class=ribes_buffer,
        buffer_distance_or_field=buffer_distance,
        dissolve_option="ALL"
    )

    print("Adding raster value field...", flush=True)

    value_field = "raster_val"

    existing_fields = [f.name for f in arcpy.ListFields(ribes_buffer)]

    if value_field not in existing_fields:
        arcpy.management.AddField(
            in_table=ribes_buffer,
            field_name=value_field,
            field_type="SHORT"
        )

    arcpy.management.CalculateField(
        in_table=ribes_buffer,
        field=value_field,
        expression="1",
        expression_type="PYTHON3"
    )

    print("Converting Ribes buffer polygon to raster...", flush=True)

    arcpy.conversion.PolygonToRaster(
        in_features=ribes_buffer,
        value_field=value_field,
        out_rasterdataset=buffer_raster_temp,
        cell_assignment="MAXIMUM_AREA",
        priority_field="NONE",
        cellsize=template_raster
    )

    print("Converting NoData cells to 0...", flush=True)

    binary_raster = Con(
        IsNull(Raster(buffer_raster_temp)),
        0,
        Raster(buffer_raster_temp)
    )

    binary_raster.save(output_raster)

    return output_raster


# ==================================================
# MAIN SCRIPT
# ==================================================

ribes_points = make_ribes_points(
    ribes_input=ribes_input,
    x_field=x_field,
    y_field=y_field,
    template_raster=template_raster
)

final_raster = create_binary_buffer_raster(
    ribes_points=ribes_points,
    buffer_distance=buffer_distance,
    template_raster=template_raster,
    output_raster=output_raster
)

arcpy.CheckInExtension("Spatial")

print("Ribes buffer raster creation complete.", flush=True)
print(f"Output saved to: {final_raster}", flush=True)