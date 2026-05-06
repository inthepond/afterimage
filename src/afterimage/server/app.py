"""FastAPI application factory."""

from __future__ import annotations

from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from afterimage.server.dependencies import get_library


def create_app() -> FastAPI:
    app = FastAPI(title="Afterimage", version="0.4.0", description="Visual memory for creatives")

    app.add_middleware(
        CORSMiddleware,
        allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # Register routers
    from afterimage.server.routers import (
        search,
        images,
        ingest,
        collections,
        library,
        web_search,
        reverse_prompt,
        export,
    )

    app.include_router(search.router, prefix="/api")
    app.include_router(images.router, prefix="/api")
    app.include_router(ingest.router, prefix="/api")
    app.include_router(collections.router, prefix="/api")
    app.include_router(library.router, prefix="/api")
    app.include_router(web_search.router, prefix="/api")
    app.include_router(reverse_prompt.router, prefix="/api")
    app.include_router(export.router, prefix="/api")

    @app.on_event("startup")
    async def mount_static() -> None:
        lib = get_library()
        thumb_dir = lib.config.thumbnail_dir
        if thumb_dir.exists():
            app.mount(
                "/thumbnails",
                StaticFiles(directory=str(thumb_dir)),
                name="thumbnails",
            )

        # Serve built frontend (production)
        frontend_dist = Path(__file__).parent.parent.parent.parent / "frontend" / "dist"
        if frontend_dist.exists():
            app.mount("/", StaticFiles(directory=str(frontend_dist), html=True), name="frontend")

    return app
