"""
suitability_functions.py

Purpose:
Define suitability scaling functions for the WPBR habitat suitability model.

These functions convert raw environmental values into 0–1 suitability scores.

0 = unsuitable
1 = highly suitable
"""

import numpy as np


def gaussian_suitability(x, center, width):
    """
    Bell-shaped suitability function.

    Highest suitability occurs at the center value.
    Suitability declines as values move away from the center.

    Good for variables with an optimal middle range.
    Example: ideal temperature or moisture condition.
    """

    x = np.asarray(x, dtype=float)

    suitability = np.exp(
        -0.5 * ((x - center) / width) ** 2
    )

    return suitability


def linear_suitability(x, center, width):
    """
    Linear suitability function.

    Suitability is highest near the center and declines linearly
    to 0 as values move away by the width amount.

    Good for simple threshold-like assumptions.
    """

    x = np.asarray(x, dtype=float)

    suitability = 1 - (np.abs(x - center) / width)

    suitability = np.clip(suitability, 0, 1)

    return suitability


def sigmoid_suitability(x, center, width):
    """
    Sigmoid suitability function.

    Suitability gradually increases from low to high around the center.

    Good for variables where suitability increases above a threshold.
    Example: wetter conditions becoming increasingly suitable.
    """

    x = np.asarray(x, dtype=float)

    suitability = 1 / (1 + np.exp(-(x - center) / width))

    return suitability


def inverse_sigmoid_suitability(x, center, width):
    """
    Inverse sigmoid suitability function.

    Suitability gradually decreases from high to low around the center.

    Good for variables where suitability declines above a threshold.
    Example: very hot or very dry conditions becoming unsuitable.
    """

    x = np.asarray(x, dtype=float)

    suitability = 1 / (1 + np.exp((x - center) / width))

    return suitability


def get_suitability_function(shape):
    """
    Return the correct suitability function based on shape name.
    """

    shape = shape.lower().strip()

    function_dict = {
        "gaussian": gaussian_suitability,
        "linear": linear_suitability,
        "sigmoid": sigmoid_suitability,
        "inverse_sigmoid": inverse_sigmoid_suitability
    }

    if shape not in function_dict:
        raise ValueError(
            f"Unknown suitability shape: {shape}. "
            f"Valid options are: {list(function_dict.keys())}"
        )

    return function_dict[shape]


# ==================================================
# SIMPLE TEST
# ==================================================

if __name__ == "__main__":

    print("Testing suitability functions...")

    x = np.linspace(0, 20, 11)

    center = 10
    width = 3

    print("\nInput values:")
    print(x)

    print("\nGaussian suitability:")
    print(np.round(gaussian_suitability(x, center, width), 3))

    print("\nLinear suitability:")
    print(np.round(linear_suitability(x, center, width), 3))

    print("\nSigmoid suitability:")
    print(np.round(sigmoid_suitability(x, center, width), 3))

    print("\nInverse sigmoid suitability:")
    print(np.round(inverse_sigmoid_suitability(x, center, width), 3))

    print("\nTesting function lookup:")
    func = get_suitability_function("gaussian")
    print(np.round(func(x, center, width), 3))

    print("\nSuitability function test complete.")