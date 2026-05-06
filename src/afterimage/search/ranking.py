"""Score normalization and result merging utilities."""

from __future__ import annotations

from afterimage.core.models import SearchResult


def normalize_scores(results: list[SearchResult]) -> list[SearchResult]:
    """Normalize scores to 0-1 range."""
    if not results:
        return results

    scores = [r.score for r in results]
    min_score = min(scores)
    max_score = max(scores)
    score_range = max_score - min_score

    if score_range == 0:
        return [SearchResult(image=r.image, score=1.0) for r in results]

    return [
        SearchResult(image=r.image, score=(r.score - min_score) / score_range)
        for r in results
    ]


def merge_results(
    *result_lists: list[SearchResult],
    limit: int = 50,
) -> list[SearchResult]:
    """Merge multiple result lists, combining scores for duplicates."""
    merged: dict[int, SearchResult] = {}

    for results in result_lists:
        for r in results:
            if r.image.id in merged:
                existing = merged[r.image.id]
                merged[r.image.id] = SearchResult(
                    image=existing.image,
                    score=max(existing.score, r.score),
                )
            else:
                merged[r.image.id] = r

    sorted_results = sorted(merged.values(), key=lambda r: r.score, reverse=True)
    return sorted_results[:limit]
