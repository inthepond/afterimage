"""Extract dominant color palette from images."""

from __future__ import annotations

from pathlib import Path

from afterimage.color.convert import rgb_to_hex, rgb_to_lab
from afterimage.core.models import PaletteColor


def extract_palette(image_path: Path, color_count: int = 5) -> list[PaletteColor]:
    """Extract dominant colors from an image using colorthief."""
    from colorthief import ColorThief

    try:
        ct = ColorThief(str(image_path))
        palette = ct.get_palette(color_count=color_count, quality=10)
    except Exception:
        return []

    colors: list[PaletteColor] = []
    for i, (r, g, b) in enumerate(palette):
        l, a_star, b_star = rgb_to_lab(r, g, b)
        colors.append(PaletteColor(
            hex=rgb_to_hex(r, g, b),
            r=r, g=g, b=b,
            l=l, a_star=a_star, b_star=b_star,
            position=i,
            percentage=None,
        ))

    return colors
