"""Unsplash web search provider."""

from __future__ import annotations

import os

import httpx

from afterimage.core.models import WebResult
from afterimage.web_search.provider import WebSearchProvider


class UnsplashProvider(WebSearchProvider):
    name = "unsplash"
    requires_api_key = True

    def __init__(self) -> None:
        self._access_key = os.environ.get("AFTERIMAGE_UNSPLASH_ACCESS_KEY", "")

    def is_configured(self) -> bool:
        return bool(self._access_key)

    def search_by_text(self, query: str, limit: int = 50) -> list[WebResult]:
        if not self.is_configured():
            return []

        per_page = min(limit, 30)  # Unsplash max is 30 per page
        resp = httpx.get(
            "https://api.unsplash.com/search/photos",
            params={"query": query, "per_page": per_page, "orientation": "squarish"},
            headers={"Authorization": f"Client-ID {self._access_key}"},
            timeout=15,
        )
        resp.raise_for_status()
        data = resp.json()

        results: list[WebResult] = []
        for photo in data.get("results", []):
            results.append(WebResult(
                image_url=photo["urls"]["regular"],
                thumbnail_url=photo["urls"]["small"],
                source_url=photo["links"]["html"],
                author=photo["user"]["name"],
                license="Unsplash License",
                provider="unsplash",
                score=0.0,
            ))

        return results
