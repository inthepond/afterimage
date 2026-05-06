"""Smart collections — auto-populated from saved search queries."""

from __future__ import annotations

import json

from afterimage.core.database import Database
from afterimage.core.library import Library
from afterimage.core.models import Collection, ImageRecord


def evaluate_smart_collection(
    lib: Library, collection: Collection, limit: int = 100,
) -> list[ImageRecord]:
    """Evaluate a smart collection's query and return matching images."""
    if collection.type != "smart" or not collection.query_json:
        return []

    query_data = json.loads(collection.query_json)
    text_query = query_data.get("query", "")
    color_hexes = query_data.get("colors", [])

    results = []
    if text_query:
        results = lib.search_text(text_query, limit=limit)

    if color_hexes:
        color_results = lib.search_color(color_hexes, limit=limit)
        if results:
            # Intersect
            text_ids = {r.image.id for r in results}
            results = [r for r in color_results if r.image.id in text_ids] or results
        else:
            results = color_results

    return [r.image for r in results[:limit]]
