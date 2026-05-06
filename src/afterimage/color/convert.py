"""Color conversion utilities: RGB, LAB, hex."""

from __future__ import annotations

import math


def rgb_to_hex(r: int, g: int, b: int) -> str:
    return f"#{r:02x}{g:02x}{b:02x}"


def hex_to_rgb(hex_str: str) -> tuple[int, int, int]:
    hex_str = hex_str.lstrip("#")
    return (int(hex_str[0:2], 16), int(hex_str[2:4], 16), int(hex_str[4:6], 16))


def rgb_to_lab(r: int, g: int, b: int) -> tuple[float, float, float]:
    """Convert RGB (0-255) to CIE LAB via XYZ."""
    # Normalize to 0-1
    r_n, g_n, b_n = r / 255.0, g / 255.0, b / 255.0

    # sRGB to linear
    def linearize(c: float) -> float:
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4

    r_l, g_l, b_l = linearize(r_n), linearize(g_n), linearize(b_n)

    # Linear RGB to XYZ (D65 illuminant)
    x = r_l * 0.4124564 + g_l * 0.3575761 + b_l * 0.1804375
    y = r_l * 0.2126729 + g_l * 0.7151522 + b_l * 0.0721750
    z = r_l * 0.0193339 + g_l * 0.1191920 + b_l * 0.9503041

    # Normalize by D65 reference white
    x /= 0.95047
    y /= 1.00000
    z /= 1.08883

    # XYZ to LAB
    def f(t: float) -> float:
        return t ** (1 / 3) if t > 0.008856 else (7.787 * t) + (16 / 116)

    l = 116 * f(y) - 16
    a = 500 * (f(x) - f(y))
    b_val = 200 * (f(y) - f(z))

    return (l, a, b_val)


def lab_distance(lab1: tuple[float, float, float], lab2: tuple[float, float, float]) -> float:
    """CIE76 color difference (Euclidean distance in LAB space)."""
    return math.sqrt(sum((a - b) ** 2 for a, b in zip(lab1, lab2)))
