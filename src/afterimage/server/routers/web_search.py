"""Web search endpoints (v0.4)."""

from __future__ import annotations

from fastapi import APIRouter, Depends
from pydantic import BaseModel

from afterimage.core.library import Library
from afterimage.core.models import ImageRecord, WebResult
from afterimage.server.dependencies import get_library

router = APIRouter(tags=["web-search"])


class WebSearchRequest(BaseModel):
    query: str
    providers: list[str] | None = None  # None = all configured
    limit: int = 50


class WebSearchResponse(BaseModel):
    results: list[WebResult]


class SaveWebImageRequest(BaseModel):
    image_url: str
    source_url: str
    author: str | None = None
    license: str | None = None
    provider: str | None = None


class SaveWebImageResponse(BaseModel):
    image: ImageRecord | None


@router.post("/web-search", response_model=WebSearchResponse)
def web_search(req: WebSearchRequest, lib: Library = Depends(get_library)) -> WebSearchResponse:
    from afterimage.web_search.cache import cache_results, get_cached_results
    from afterimage.web_search.registry import get_registry

    registry = get_registry()

    # Check cache first for each provider
    providers = req.providers or [p["name"] for p in registry.list_all() if p["enabled"]]
    all_results: list[WebResult] = []

    for provider_name in providers:
        cached = get_cached_results(lib.db, req.query, provider_name)
        if cached is not None:
            all_results.extend(cached)
        else:
            provider = registry.get(provider_name)
            if provider and provider.is_configured():
                try:
                    results = provider.search_by_text(req.query, limit=req.limit)
                    all_results.extend(results)
                    cache_results(lib.db, req.query, provider_name, results)
                except Exception:
                    continue

    return WebSearchResponse(results=all_results[: req.limit])


@router.post("/web-search/save", response_model=SaveWebImageResponse)
def save_from_web(
    req: SaveWebImageRequest,
    lib: Library = Depends(get_library),
) -> SaveWebImageResponse:
    from afterimage.web_search.saver import save_web_image

    image = save_web_image(
        lib,
        image_url=req.image_url,
        source_url=req.source_url,
        author=req.author,
        license=req.license,
        provider=req.provider,
    )
    return SaveWebImageResponse(image=image)


@router.get("/web-search/providers")
def list_providers() -> dict:
    from afterimage.web_search.registry import get_registry

    registry = get_registry()
    return {"providers": registry.list_all()}
