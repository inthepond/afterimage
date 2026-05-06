"""Reverse prompt endpoint."""

from __future__ import annotations

from pathlib import Path

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from afterimage.core.library import Library
from afterimage.core.models import ReversePromptResult
from afterimage.server.dependencies import get_library

router = APIRouter(tags=["reverse-prompt"])


class ReversePromptRequest(BaseModel):
    method: str = "clip_interrogator"


@router.post("/images/{image_id}/reverse-prompt", response_model=ReversePromptResult)
def reverse_prompt(
    image_id: int,
    req: ReversePromptRequest,
    lib: Library = Depends(get_library),
) -> ReversePromptResult:
    # Check cache first
    cached = lib.db.get_reverse_prompt(image_id)
    if cached and cached.method == req.method:
        return cached

    try:
        image = lib.db.get_image(image_id)
    except Exception:
        raise HTTPException(status_code=404, detail="Image not found")

    image_path = Path(image.path)
    if not image_path.exists():
        raise HTTPException(status_code=404, detail="Original file not found on disk")

    from afterimage.reverse_prompt.interrogator import generate_reverse_prompt

    result = generate_reverse_prompt(image_path, method=req.method)
    result.image_id = image_id

    # Cache the result
    lib.db.insert_reverse_prompt(
        image_id, result.method, result.description,
        result.style_tags, result.prompt_suggestion,
    )

    return result
