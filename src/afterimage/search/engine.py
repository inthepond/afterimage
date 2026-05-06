"""Unified search engine combining text, image, and color search."""

from __future__ import annotations

from afterimage.core.library import Library
from afterimage.core.models import SearchResult


def unified_search(
    lib: Library,
    text_query: str | None = None,
    color_hexes: list[str] | None = None,
    limit: int = 50,
) -> list[SearchResult]:
    """Combine text and color search results with score merging."""
    results_map: dict[int, SearchResult] = {}

    if text_query:
        text_results = lib.search_text(text_query, limit=limit)
        for r in text_results:
            results_map[r.image.id] = r

    if color_hexes:
        color_results = lib.search_color(color_hexes, limit=limit)
        for r in color_results:
            if r.image.id in results_map:
                # Boost score for images matching both text and color
                existing = results_map[r.image.id]
                combined_score = (existing.score + r.score) / 2 * 1.2
                results_map[r.image.id] = SearchResult(
                    image=existing.image, score=min(combined_score, 1.0)
                )
            else:
                results_map[r.image.id] = r

    results = sorted(results_map.values(), key=lambda r: r.score, reverse=True)
    return results[:limit]
