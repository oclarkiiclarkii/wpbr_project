"""
06_check_multicollinearity.py

Purpose:
Check multicollinearity among environmental variables extracted at WPBR
presence points.

Input:
- outputs/wpbr_presence_environmental_values.csv

Output:
- outputs/multicollinearity_vif_results.csv

Interpretation:
- VIF near 1: little multicollinearity
- VIF 5–10: moderate concern
- VIF > 10: strong concern; consider removing variable
"""

import os
import pandas as pd
from statsmodels.stats.outliers_influence import variance_inflation_factor

# ==================================================
# USER INPUTS
# ==================================================
# Collaborators:
# Change project_dir only if needed.
# ==================================================

project_dir = r"C:\Users\pierc\OneDrive\Documents\Classes\5_Spring26\GEOG546_Programming\wpbr_project"

input_csv = os.path.join(
    project_dir,
    "outputs",
    "wpbr_presence_environmental_values.csv"
)

output_csv = os.path.join(
    project_dir,
    "outputs",
    "multicollinearity_vif_results.csv"
)

# Fields to ignore if present
ignore_fields = [
    "OBJECTID",
    "FID",
    "Shape",
    "Shape_Length",
    "Shape_Area",
    "observation_id",
    "id",
    "latitude",
    "longitude",
    "x",
    "y"
]

# ==================================================
# FUNCTIONS
# ==================================================

def load_environmental_data(input_csv):
    """Load extracted environmental values from CSV."""
    if not os.path.exists(input_csv):
        raise FileNotFoundError(f"Input CSV not found: {input_csv}")

    df = pd.read_csv(input_csv)
    return df


def select_numeric_predictors(df, ignore_fields):
    """
    Select numeric environmental predictor columns.

    Removes ID fields, coordinate fields, and non-numeric columns.
    """
    keep_df = df.drop(
        columns=[col for col in ignore_fields if col in df.columns],
        errors="ignore"
    )

    numeric_df = keep_df.select_dtypes(include=["number"]).copy()

    # Remove columns that are entirely missing
    numeric_df = numeric_df.dropna(axis=1, how="all")

    # Remove rows with missing values
    numeric_df = numeric_df.dropna(axis=0, how="any")

    return numeric_df


def calculate_vif(numeric_df):
    """Calculate VIF for each numeric predictor."""

    if numeric_df.shape[1] < 2:
        raise ValueError("At least two numeric predictor variables are needed to calculate VIF.")

    vif_results = []

    for i, variable in enumerate(numeric_df.columns):
        vif = variance_inflation_factor(numeric_df.values, i)

        vif_results.append({
            "variable": variable,
            "VIF": vif
        })

    vif_df = pd.DataFrame(vif_results)

    vif_df["concern_level"] = pd.cut(
        vif_df["VIF"],
        bins=[-float("inf"), 5, 10, float("inf")],
        labels=["low", "moderate", "high"]
    )

    vif_df = vif_df.sort_values("VIF", ascending=False)

    return vif_df


# ==================================================
# MAIN SCRIPT
# ==================================================

print("Starting multicollinearity check...", flush=True)
print("Input CSV:", input_csv, flush=True)
print("Output CSV:", output_csv, flush=True)

df = load_environmental_data(input_csv)

print(f"Rows loaded: {len(df)}", flush=True)
print(f"Columns loaded: {list(df.columns)}", flush=True)

numeric_df = select_numeric_predictors(df, ignore_fields)

print("\nPredictor variables used for VIF:", flush=True)
print(list(numeric_df.columns), flush=True)

print(f"\nRows retained after dropping missing values: {len(numeric_df)}", flush=True)

vif_df = calculate_vif(numeric_df)

vif_df.to_csv(output_csv, index=False)

print("\nVIF results:", flush=True)
print(vif_df, flush=True)

print("\nMulticollinearity check complete.", flush=True)
print(f"Results saved to: {output_csv}", flush=True)