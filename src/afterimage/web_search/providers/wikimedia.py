"""Wikimedia Commons web search provider."""

from __future__ import annotations

import httpx

from afterimage.core.models import WebResult
from afterimage.web_search.provider import WebSearchProvider


class WikimediaProvider(WebSearchProvider):
    name = "wikimedia"
    requires_api_key = False

    def is_configured(self) -> bool:
        return True  # No API key needed

    def search_by_text(self, query: str, limit: int = 50) -> list[WebResult]:
        resp = httpx.get(
            "https://commons.wikimedia.org/w/api.php",
            params={
                "action": "query",
                "generator": "search",
                "gsrsearch": f"filetype:bitmap {query}",
                "gsrlimit": min(limit, 50),
                "gsrnamespace": 6,  # File namespace
                "prop": "imageinfo",
                "iiprop": "url|extmetadata|size|mime",
                "iiurlwidth": 400,
                "format": "json",
            },
            headers={"User-Agent": "Afterimage/0.4 (https://github.com/afterimage)"},
            timeout=15,
        )
        resp.raise_for_status()
        data = resp.json()

        pages = data.get("query", {}).get("pages", {})
        results: list[WebResult] = []

        for page in pages.values():
            imageinfo = page.get("imageinfo", [{}])[0]
            extmeta = imageinfo.get("extmetadata", {})

            image_url = imageinfo.get("url", "")
            thumb_url = imageinfo.get("thumburl", image_url)
            desc_url = imageinfo.get("descriptionurl", "")

            artist = extmeta.get("Artist", {}).get("value", "")
            # Strip HTML from artist
            if "<" in artist:
                import re
                artist = re.sub(r"<[^>]+>", "", artist).strip()

            license_name = extmeta.get("LicenseShortName", {}).get("value", "")

            if image_url:
                results.append(WebResult(
                    image_url=image_url,
                    thumbnail_url=thumb_url,
                    source_url=desc_url or image_url,
                    author=artist or None,
                    license=license_name or "Wikimedia Commons",
                    provider="wikimedia",
                    score=0.0,
                ))

        return results
