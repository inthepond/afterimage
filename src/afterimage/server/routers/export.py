"""Export endpoints."""

from __future__ import annotations

import tempfile
from pathlib import Path

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import FileResponse, HTMLResponse
from pydantic import BaseModel

from afterimage.core.library import Library
from afterimage.server.dependencies import get_library

router = APIRouter(tags=["export"])


class MoodboardRequest(BaseModel):
    collection_id: int
    format: str = "html"  # "html" or "pdf"


@router.post("/export/moodboard", response_model=None)
def export_moodboard(
    req: MoodboardRequest,
    lib: Library = Depends(get_library),
) -> HTMLResponse | FileResponse:
    from afterimage.export.moodboard import export_moodboard_html, export_moodboard_pdf

    try:
        lib.db.get_collection(req.collection_id)
    except Exception:
        raise HTTPException(status_code=404, detail="Collection not found")

    if req.format == "html":
        html = export_moodboard_html(lib, req.collection_id)
        return HTMLResponse(content=html)
    elif req.format == "pdf":
        with tempfile.NamedTemporaryFile(suffix=".pdf", delete=False) as tmp:
            output = Path(tmp.name)
        export_moodboard_pdf(lib, req.collection_id, output)
        return FileResponse(
            str(output),
            media_type="application/pdf",
            filename=f"moodboard_{req.collection_id}.pdf",
        )
    else:
        raise HTTPException(status_code=400, detail=f"Unsupported format: {req.format}")
