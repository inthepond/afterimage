"""Pydantic models and dataclasses used across the application."""

from __future__ import annotations

from datetime import datetime
from pydantic import BaseModel, Field


class ImageRecord(BaseModel):
    id: int
    path: str
    hash: str
    thumbnail_path: str
    width: int | None = None
    height: int | None = None
    format: str | None = None
    file_size: int | None = None
    source: str = "local"
    source_url: str | None = None
    source_author: str | None = None
    source_license: str | None = None
    source_provider: str | None = None
    faiss_id: int | None = None
    created_at: datetime | None = None
    updated_at: datetime | None = None


class SearchResult(BaseModel):
    image: ImageRecord
    score: float


class PaletteColor(BaseModel):
    hex: str
    r: int
    g: int
    b: int
    l: float  # CIE LAB L*
    a_star: float  # CIE LAB a*
    b_star: float  # CIE LAB b*
    position: int  # 0 = most dominant
    percentage: float | None = None


class Collection(BaseModel):
    id: int
    name: str
    description: str | None = None
    type: str = "manual"  # "manual" or "smart"
    query_json: str | None = None
    image_count: int = 0
    cover_thumbnail: str | None = None
    created_at: datetime | None = None
    updated_at: datetime | None = None


class ReversePromptResult(BaseModel):
    image_id: int
    method: str
    description: str | None = None
    style_tags: list[str] = Field(default_factory=list)
    prompt_suggestion: str | None = None


class WebResult(BaseModel):
    image_url: str
    thumbnail_url: str
    source_url: str
    author: str | None = None
    license: str | None = None
    provider: str
    score: float = 0.0


class LibraryStatus(BaseModel):
    image_count: int
    index_size_mb: float
    model_name: str
    library_root: str
    collections_count: int = 0
    watch_paths_count: int = 0
