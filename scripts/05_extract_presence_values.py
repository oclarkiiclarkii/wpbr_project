"""
05_extract_presence_values.py

Purpose:
Extract environmental raster values at WPBR presence points.

Inputs:
- WPBR presence points as a CSV or shapefile
- Environmental rasters such as tmin, precip, northness, twi

Output:
- CSV table with one row per presence point and one column per raster variable
"""

import os
import arcpy
import pandas as pd

# ==================================================
# USER INPUTS
# ==================================================
# Collaborators:
# Change paths and raster names as needed.
# ==================================================

project_dir = r"C:\Users\pierc\OneDrive\Documents\Classes\5_Spring26\GEOG546_Programming\wpbr_project"

# Use either a CSV or shapefile.
# If using CSV, it must contain longitude and latitude columns.
presence_input = os.path.join(
    project_dir,
    "data",
    "Raw",
    "presence",
    "wpbr_presence.csv"
)

x_field = "longitude"
y_field = "latitude"

# Template raster defines projection, cell size, extent, and snap grid
template_raster = os.path.join(
    project_dir,
    "outputs",
    "dem_clipped.tif"
)

# Environmental rasters to extract
raster_dict = {
    "northness": os.path.join(project_dir, "outputs", "northness.tif"),
    "twi": os.path.join(project_dir, "outputs", "twi.tif"),
    "slope_degrees": os.path.join(project_dir, "outputs", "slope_degrees.tif"),
    "flow_accumulation": os.path.join(project_dir, "outputs", "flow_accumulation.tif")
}

output_csv = os.path.join(
    project_dir,
    "outputs",
    "wpbr_presence_environmental_values.csv"
)

scratch_gdb = os.path.join(project_dir, "outputs", "scratch.gdb")

# ==================================================
# SETUP
# ==================================================

arcpy.env.overwriteOutput = True

if not arcpy.Exists(scratch_gdb):
    arcpy.management.CreateFileGDB(
        out_folder_path=os.path.dirname(scratch_gdb),
        out_name=os.path.basename(scratch_gdb)
    )

arcpy.env.workspace = scratch_gdb

print("Starting presence-value extraction...", flush=True)
print("Presence input:", presence_input, flush=True)
print("Template raster:", template_raster, flush=True)
print("Output CSV:", output_csv, flush=True)

if not arcpy.Exists(template_raster):
    raise FileNotFoundError(f"Template raster not found: {template_raster}")

for name, raster_path in raster_dict.items():
    if not arcpy.Exists(raster_path):
        raise FileNotFoundError(f"Raster for {name} not found: {raster_path}")

# ==================================================
# FUNCTIONS
# ==================================================

def make_presence_points(presence_input, x_field, y_field, template_raster):
    """
    Convert presence input to a projected point feature class.

    If input is CSV:
        Create XY event layer using longitude/latitude.
        Assume coordinates are WGS84.
        Project to template raster spatial reference.

    If input is shapefile/feature class:
        Project to template raster spatial reference.
    """

    template_sr = arcpy.Describe(template_raster).spatialReference
    output_points = os.path.join(scratch_gdb, "presence_points_projected")

    if arcpy.Exists(output_points):
        arcpy.management.Delete(output_points)

    input_ext = os.path.splitext(presence_input)[1].lower()

    if input_ext == ".csv":
        print("Creating points from CSV...", flush=True)

        if not os.path.exists(presence_input):
            raise FileNotFoundError(f"Presence CSV not found: {presence_input}")

        wgs84 = arcpy.SpatialReference(4326)
        xy_layer = "presence_xy_layer"

        arcpy.management.MakeXYEventLayer(
            table=presence_input,
            in_x_field=x_field,
            in_y_field=y_field,
            out_layer=xy_layer,
            spatial_reference=wgs84
        )

        temp_points = os.path.join(scratch_gdb, "presence_points_wgs84")

        if arcpy.Exists(temp_points):
            arcpy.management.Delete(temp_points)

        arcpy.management.CopyFeatures(xy_layer, temp_points)

        print("Projecting presence points to template raster CRS...", flush=True)

        arcpy.management.Project(
            in_dataset=temp_points,
            out_dataset=output_points,
            out_coor_system=template_sr
        )

    else:
        print("Projecting shapefile/feature class presence points...", flush=True)

        if not arcpy.Exists(presence_input):
            raise FileNotFoundError(f"Presence feature class not found: {presence_input}")

        arcpy.management.Project(
            in_dataset=presence_input,
            out_dataset=output_points,
            out_coor_system=template_sr
        )

    return output_points


def extract_raster_values_to_points(points_fc, raster_dict):
    """
    Extract values from each raster to the presence points.

    Adds one field per raster variable to the point feature class.
    """

    current_points = points_fc

    for variable_name, raster_path in raster_dict.items():
        print(f"Extracting {variable_name}...", flush=True)

        temp_output = os.path.join(scratch_gdb, f"extract_{variable_name}")

        if arcpy.Exists(temp_output):
            arcpy.management.Delete(temp_output)

        arcpy.sa.ExtractValuesToPoints(
            in_point_features=current_points,
            in_raster=raster_path,
            out_point_features=temp_output,
            interpolate_values="NONE",
            add_attributes="VALUE_ONLY"
        )

        value_field = "RASTERVALU"

        # Rename RASTERVALU to the variable name
        existing_fields = [f.name for f in arcpy.ListFields(temp_output)]

        if variable_name in existing_fields:
            arcpy.management.DeleteField(temp_output, variable_name)

        arcpy.management.AlterField(
            in_table=temp_output,
            field=value_field,
            new_field_name=variable_name,
            new_field_alias=variable_name
        )

        current_points = temp_output

    return current_points


def feature_class_to_dataframe(feature_class):
    """
    Convert final extracted point feature class to a pandas dataframe.
    """

    fields = [
        f.name for f in arcpy.ListFields(feature_class)
        if f.type not in ["Geometry", "OID"]
    ]

    rows = []

    with arcpy.da.SearchCursor(feature_class, fields) as cursor:
        for row in cursor:
            rows.append(row)

    df = pd.DataFrame(rows, columns=fields)

    return df


# ==================================================
# MAIN SCRIPT
# ==================================================

presence_points = make_presence_points(
    presence_input=presence_input,
    x_field=x_field,
    y_field=y_field,
    template_raster=template_raster
)

extracted_points = extract_raster_values_to_points(
    points_fc=presence_points,
    raster_dict=raster_dict
)

extracted_df = feature_class_to_dataframe(extracted_points)

extracted_df.to_csv(output_csv, index=False)

print("Presence-value extraction complete.", flush=True)
print(f"Rows exported: {len(extracted_df)}", flush=True)
print(f"Output saved to: {output_csv}", flush=True)