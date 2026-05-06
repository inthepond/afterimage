"""Library status endpoints."""

from __future__ import annotations

from fastapi import APIRouter, Depends

from afterimage.core.library import Library
from afterimage.core.models import LibraryStatus
from afterimage.server.dependencies import get_library

router = APIRouter(tags=["library"])


@router.get("/library/status")
def library_status(lib: Library = Depends(get_library)) -> LibraryStatus:
    images, total = lib.db.list_images(limit=0, offset=0)
    collections = lib.db.list_collections()
    watch_paths = lib.db.list_watch_paths()

    return LibraryStatus(
        image_count=total,
        index_size_mb=lib.index.size_bytes / (1024 * 1024),
        model_name=lib.config.model_name,
        library_root=str(lib.config.root_path),
        collections_count=len(collections),
        watch_paths_count=len(watch_paths),
    )
