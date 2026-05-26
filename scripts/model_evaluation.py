"""
model_evaluation.py

Purpose:
Provide model evaluation functions for the WPBR suitability model.

Main function:
- continuous_boyce_index()

The Continuous Boyce Index compares habitat suitability values at known
presence locations against the suitability values available across the full
landscape.
"""

import numpy as np
import pandas as pd


def continuous_boyce_index(hsi_all, hsi_presence, n_bins=10):
    """
    Calculate a simple Continuous Boyce Index.

    Parameters
    ----------
    hsi_all : array-like
        Suitability values across the full study area.
        Example: all non-NoData cells from a suitability raster.

    hsi_presence : array-like
        Suitability values at known WPBR presence points.

    n_bins : int
        Number of suitability bins used to compare expected vs observed use.

    Returns
    -------
    cbi : float
        Spearman correlation between suitability-bin rank and the
        predicted/expected ratio.

        Higher values mean presences are concentrated in higher-suitability areas.
        Values near 0 mean weak relationship.
        Negative values mean presences occur more often in low-suitability areas.

    boyce_table : pandas.DataFrame
        Table showing bin-level calculations.
    """

    hsi_all = np.asarray(hsi_all, dtype=float)
    hsi_presence = np.asarray(hsi_presence, dtype=float)

    # Remove missing values
    hsi_all = hsi_all[~np.isnan(hsi_all)]
    hsi_presence = hsi_presence[~np.isnan(hsi_presence)]

    # Keep values within expected suitability range
    hsi_all = hsi_all[(hsi_all >= 0) & (hsi_all <= 1)]
    hsi_presence = hsi_presence[(hsi_presence >= 0) & (hsi_presence <= 1)]

    if len(hsi_all) == 0:
        raise ValueError("hsi_all has no valid suitability values.")

    if len(hsi_presence) == 0:
        raise ValueError("hsi_presence has no valid suitability values.")

    # Create suitability bins from 0 to 1
    bins = np.linspace(0, 1, n_bins + 1)

    available_counts, _ = np.histogram(hsi_all, bins=bins)
    presence_counts, _ = np.histogram(hsi_presence, bins=bins)

    available_freq = available_counts / available_counts.sum()
    presence_freq = presence_counts / presence_counts.sum()

    # Predicted/expected ratio
    # If a bin has no available area, ratio is undefined
    pe_ratio = np.where(
        available_freq > 0,
        presence_freq / available_freq,
        np.nan
    )

    bin_midpoints = (bins[:-1] + bins[1:]) / 2

    boyce_table = pd.DataFrame({
        "bin_min": bins[:-1],
        "bin_max": bins[1:],
        "bin_midpoint": bin_midpoints,
        "available_count": available_counts,
        "presence_count": presence_counts,
        "available_freq": available_freq,
        "presence_freq": presence_freq,
        "pe_ratio": pe_ratio
    })

    # Remove bins where ratio is undefined
    valid = boyce_table.dropna(subset=["pe_ratio"]).copy()

    if len(valid) < 2:
        cbi = np.nan
    else:
        cbi = valid["bin_midpoint"].corr(
            valid["pe_ratio"],
            method="spearman"
        )

    return cbi, boyce_table


# ==================================================
# SIMPLE TEST
# ==================================================
# This block only runs when you run this file directly.
# It will not run when another script imports the function.

if __name__ == "__main__":

    print("Testing Continuous Boyce Index function...")

    # Fake suitability values across the whole landscape
    hsi_all = np.random.uniform(0, 1, 10000)

    # Fake presence points biased toward higher suitability
    hsi_presence = np.random.beta(5, 2, 100)

    cbi, table = continuous_boyce_index(
        hsi_all=hsi_all,
        hsi_presence=hsi_presence,
        n_bins=10
    )

    print("\nContinuous Boyce Index:", round(cbi, 3))
    print("\nBoyce table:")
    print(table)

    print("\nTest complete.")