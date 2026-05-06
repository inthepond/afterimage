"""Search endpoints: text, image, color, similar."""

from __future__ import annotations

from fastapi import APIRouter, Depends, File, UploadFile
from pydantic import BaseModel

from afterimage.core.library import Library
from afterimage.core.models import SearchResult
from afterimage.server.dependencies import get_library

router = APIRouter(tags=["search"])


class TextSearchRequest(BaseModel):
    query: str
    limit: int = 50
    offset: int = 0


class SimilarRequest(BaseModel):
    image_id: int
    limit: int = 20


class ColorSearchRequest(BaseModel):
    colors: list[str]  # hex strings
    limit: int = 50


class SearchResponse(BaseModel):
    results: list[SearchResult]
    total: int


@router.post("/search", response_model=SearchResponse)
def text_search(req: TextSearchRequest, lib: Library = Depends(get_library)) -> SearchResponse:
    results = lib.search_text(req.query, limit=req.limit)
    return SearchResponse(results=results[req.offset:], total=len(results))


@router.post("/search/similar", response_model=SearchResponse)
def similar_search(req: SimilarRequest, lib: Library = Depends(get_library)) -> SearchResponse:
    results = lib.get_similar(req.image_id, limit=req.limit)
    return SearchResponse(results=results, total=len(results))


@router.post("/search/image", response_model=SearchResponse)
async def image_search(
    file: UploadFile = File(...),
    limit: int = 50,
    lib: Library = Depends(get_library),
) -> SearchResponse:
    contents = await file.read()
    results = lib.search_image_bytes(contents, limit=limit)
    return SearchResponse(results=results, total=len(results))


@router.post("/search/color", response_model=SearchResponse)
def color_search(req: ColorSearchRequest, lib: Library = Depends(get_library)) -> SearchResponse:
    results = lib.search_color(req.colors, limit=req.limit)
    return SearchResponse(results=results, total=len(results))
