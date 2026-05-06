"""Image CRUD endpoints."""

from __future__ import annotations

from pathlib import Path

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel

from afterimage.core.library import Library
from afterimage.core.models import ImageRecord, PaletteColor
from afterimage.server.dependencies import get_library

router = APIRouter(tags=["images"])


class ImageListResponse(BaseModel):
    images: list[ImageRecord]
    total: int


class ImageDetailResponse(BaseModel):
    image: ImageRecord
    palette: list[PaletteColor]
    collections: list[int]


@router.get("/images", response_model=ImageListResponse)
def list_images(
    limit: int = 50,
    offset: int = 0,
    sort: str = "created_at",
    lib: Library = Depends(get_library),
) -> ImageListResponse:
    images, total = lib.db.list_images(limit=limit, offset=offset, sort=sort)
    return ImageListResponse(images=images, total=total)


@router.get("/images/{image_id}", response_model=ImageDetailResponse)
def get_image(image_id: int, lib: Library = Depends(get_library)) -> ImageDetailResponse:
    try:
        image = lib.db.get_image(image_id)
    except Exception:
        raise HTTPException(status_code=404, detail="Image not found")
    palette = lib.db.get_palette(image_id)
    # Get collection IDs for this image
    collections_rows = lib.db.conn.execute(
        "SELECT collection_id FROM collection_images WHERE image_id = ?", (image_id,)
    ).fetchall()
    collection_ids = [r[0] for r in collections_rows]
    return ImageDetailResponse(image=image, palette=palette, collections=collection_ids)


@router.delete("/images/{image_id}")
def delete_image(image_id: int, lib: Library = Depends(get_library)) -> dict:
    try:
        image = lib.db.get_image(image_id)
    except Exception:
        raise HTTPException(status_code=404, detail="Image not found")

    lib.index.remove(image_id)
    lib.index.save(lib.config.index_path)
    lib.db.delete_image(image_id)

    # Clean up thumbnail
    thumb = lib.config.thumbnail_dir / image.thumbnail_path
    if thumb.exists():
        thumb.unlink()

    return {"ok": True}


@router.get("/images/{image_id}/file")
def serve_image_file(image_id: int, lib: Library = Depends(get_library)) -> FileResponse:
    try:
        image = lib.db.get_image(image_id)
    except Exception:
        raise HTTPException(status_code=404, detail="Image not found")

    file_path = Path(image.path)
    if not file_path.exists():
        raise HTTPException(status_code=404, detail="Original file not found on disk")

    return FileResponse(str(file_path))
