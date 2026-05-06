"""Pixabay web search provider."""

from __future__ import annotations

import os

import httpx

from afterimage.core.models import WebResult
from afterimage.web_search.provider import WebSearchProvider


class PixabayProvider(WebSearchProvider):
    name = "pixabay"
    requires_api_key = True

    def __init__(self) -> None:
        self._api_key = os.environ.get("AFTERIMAGE_PIXABAY_KEY", "")

    def is_configured(self) -> bool:
        return bool(self._api_key)

    def search_by_text(self, query: str, limit: int = 50) -> list[WebResult]:
        if not self.is_configured():
            return []

        per_page = min(limit, 200)  # Pixabay max is 200
        resp = httpx.get(
            "https://pixabay.com/api/",
            params={
                "key": self._api_key,
                "q": query,
                "per_page": per_page,
                "image_type": "all",
                "safesearch": "true",
            },
            timeout=15,
        )
        resp.raise_for_status()
        data = resp.json()

        results: list[WebResult] = []
        for hit in data.get("hits", []):
            results.append(WebResult(
                image_url=hit.get("largeImageURL", hit["webformatURL"]),
                thumbnail_url=hit["previewURL"],
                source_url=hit["pageURL"],
                author=hit.get("user"),
                license="Pixabay License (CC0-like)",
                provider="pixabay",
                score=0.0,
            ))

        return results
