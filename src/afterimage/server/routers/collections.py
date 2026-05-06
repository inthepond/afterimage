"""Collections CRUD endpoints."""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from afterimage.core.library import Library
from afterimage.core.models import Collection, ImageRecord
from afterimage.server.dependencies import get_library

router = APIRouter(tags=["collections"])


class CreateCollectionRequest(BaseModel):
    name: str
    description: str | None = None
    type: str = "manual"
    query_json: str | None = None


class CollectionImagesRequest(BaseModel):
    image_ids: list[int]


class CollectionListResponse(BaseModel):
    collections: list[Collection]


class CollectionDetailResponse(BaseModel):
    collection: Collection
    images: list[ImageRecord]
    total: int


@router.get("/collections", response_model=CollectionListResponse)
def list_collections(lib: Library = Depends(get_library)) -> CollectionListResponse:
    return CollectionListResponse(collections=lib.db.list_collections())


@router.post("/collections", response_model=Collection)
def create_collection(
    req: CreateCollectionRequest, lib: Library = Depends(get_library)
) -> Collection:
    return lib.db.create_collection(req.name, req.description, req.type, req.query_json)


@router.get("/collections/{collection_id}", response_model=CollectionDetailResponse)
def get_collection(
    collection_id: int,
    limit: int = 50,
    offset: int = 0,
    lib: Library = Depends(get_library),
) -> CollectionDetailResponse:
    try:
        col = lib.db.get_collection(collection_id)
    except Exception:
        raise HTTPException(status_code=404, detail="Collection not found")
    images, total = lib.db.get_collection_images(collection_id, limit=limit, offset=offset)
    return CollectionDetailResponse(collection=col, images=images, total=total)


@router.post("/collections/{collection_id}/images")
def add_to_collection(
    collection_id: int,
    req: CollectionImagesRequest,
    lib: Library = Depends(get_library),
) -> dict:
    lib.db.add_images_to_collection(collection_id, req.image_ids)
    return {"ok": True}


@router.delete("/collections/{collection_id}/images")
def remove_from_collection(
    collection_id: int,
    req: CollectionImagesRequest,
    lib: Library = Depends(get_library),
) -> dict:
    lib.db.remove_images_from_collection(collection_id, req.image_ids)
    return {"ok": True}


@router.delete("/collections/{collection_id}")
def delete_collection(collection_id: int, lib: Library = Depends(get_library)) -> dict:
    lib.db.delete_collection(collection_id)
    return {"ok": True}
