"""
04_load_model_parameters.py

Purpose:
Load and expand model parameter options and weighting schemes for the
white pine blister rust suitability model.

This script does not require raster outputs. It only reads CSV configuration
files and generates combinations that will later be used in the model loop.
"""

import os
import pandas as pd
from itertools import product

# ==================================================
# USER INPUTS
# ==================================================
# Collaborators:
# Change project_dir if the repo is stored somewhere else.
# Keep the config files in the config folder.
# ==================================================

project_dir = r"C:\Users\pierc\OneDrive\Documents\Classes\5_Spring26\GEOG546_Programming\wpbr_project"

parameter_csv = os.path.join(project_dir, "config", "model_parameters.csv")
weights_csv = os.path.join(project_dir, "config", "model_weights.csv")

# ==================================================
# HELPER FUNCTIONS
# ==================================================

def parse_number_list(value):
    """
    Convert a semicolon-separated string into a list of floats.

    Example:
    '5;10;15' becomes [5.0, 10.0, 15.0]
    """
    return [float(x.strip()) for x in str(value).split(";")]


def load_parameter_options(parameter_csv):
    """
    Read model parameter options and create all center-width-shape combinations
    for each environmental variable.
    """
    params_df = pd.read_csv(parameter_csv)

    required_cols = {"variable", "centers", "widths", "shape"}
    missing_cols = required_cols - set(params_df.columns)

    if missing_cols:
        raise ValueError(f"Parameter CSV is missing columns: {missing_cols}")

    parameter_options = {}

    for _, row in params_df.iterrows():
        variable = row["variable"]
        centers = parse_number_list(row["centers"])
        widths = parse_number_list(row["widths"])
        shape = str(row["shape"]).strip().lower()

        variable_options = []

        for center, width in product(centers, widths):
            variable_options.append({
                "variable": variable,
                "center": center,
                "width": width,
                "shape": shape
            })

        parameter_options[variable] = variable_options

    return parameter_options


def generate_parameter_combinations(parameter_options):
    """
    Generate every possible combination of parameter settings across variables.
    """
    variables = list(parameter_options.keys())
    options_by_variable = [parameter_options[var] for var in variables]

    all_combos = []

    for combo in product(*options_by_variable):
        combo_dict = {}

        for item in combo:
            variable = item["variable"]
            combo_dict[variable] = {
                "center": item["center"],
                "width": item["width"],
                "shape": item["shape"]
            }

        all_combos.append(combo_dict)

    return all_combos


def load_weight_schemes(weights_csv):
    """
    Read model weight schemes from CSV.
    """
    weights_df = pd.read_csv(weights_csv)

    if "scheme" not in weights_df.columns:
        raise ValueError("Weights CSV must include a 'scheme' column.")

    return weights_df


def check_weight_schemes(weights_df):
    """
    Check whether each weight scheme sums to approximately 1.
    """
    variable_cols = [col for col in weights_df.columns if col != "scheme"]

    weights_df["weight_sum"] = weights_df[variable_cols].sum(axis=1)

    return weights_df


# ==================================================
# MAIN SCRIPT
# ==================================================

print("Loading model parameter configuration...", flush=True)
print("Parameter CSV:", parameter_csv, flush=True)
print("Weights CSV:", weights_csv, flush=True)

if not os.path.exists(parameter_csv):
    raise FileNotFoundError(f"Parameter CSV not found: {parameter_csv}")

if not os.path.exists(weights_csv):
    raise FileNotFoundError(f"Weights CSV not found: {weights_csv}")

parameter_options = load_parameter_options(parameter_csv)
parameter_combinations = generate_parameter_combinations(parameter_options)

weights_df = load_weight_schemes(weights_csv)
weights_df = check_weight_schemes(weights_df)

print("\nParameter options by variable:", flush=True)

for variable, options in parameter_options.items():
    print(f"  {variable}: {len(options)} options", flush=True)

print("\nTotal parameter combinations:", len(parameter_combinations), flush=True)

print("\nWeight schemes:", flush=True)
print(weights_df, flush=True)

print("\nFirst parameter combination example:", flush=True)
print(parameter_combinations[0], flush=True)

print("\nModel parameter loading complete.", flush=True)