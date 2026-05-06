"""Color-based image search using LAB distance."""

from __future__ import annotations

from afterimage.color.convert import hex_to_rgb, lab_distance, rgb_to_lab
from afterimage.core.database import Database
from afterimage.core.models import SearchResult


def search_by_colors(
    db: Database, hex_colors: list[str], limit: int = 50
) -> list[SearchResult]:
    """Find images whose palettes best match the given colors."""
    # Convert query colors to LAB
    query_labs = []
    for hex_str in hex_colors:
        r, g, b = hex_to_rgb(hex_str)
        query_labs.append(rgb_to_lab(r, g, b))

    # Get all palettes
    all_palettes = db.get_all_palettes()
    if not all_palettes:
        return []

    # Score each image: for each query color, find the closest palette color
    # Final score = average of best matches (lower = better match)
    scored: list[tuple[int, float]] = []

    for image_id, palette_colors in all_palettes.items():
        palette_labs = [(c.l, c.a_star, c.b_star) for c in palette_colors]

        total_dist = 0.0
        for q_lab in query_labs:
            min_dist = min(lab_distance(q_lab, p_lab) for p_lab in palette_labs)
            total_dist += min_dist

        avg_dist = total_dist / len(query_labs)
        # Convert distance to a 0-1 score (lower distance = higher score)
        # CIE76 distances typically range 0-200+
        score = max(0.0, 1.0 - avg_dist / 100.0)
        scored.append((image_id, score))

    # Sort by score descending
    scored.sort(key=lambda x: x[1], reverse=True)

    results: list[SearchResult] = []
    for image_id, score in scored[:limit]:
        if score <= 0:
            break
        try:
            image = db.get_image(image_id)
            results.append(SearchResult(image=image, score=score))
        except Exception:
            continue

    return results
