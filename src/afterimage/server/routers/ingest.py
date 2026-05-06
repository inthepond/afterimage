"""Ingest endpoints: upload files, ingest folders."""

from __future__ import annotations

import tempfile
import uuid
from pathlib import Path
from threading import Thread

from fastapi import APIRouter, Depends, File, UploadFile
from pydantic import BaseModel

from afterimage.core.library import Library
from afterimage.core.models import ImageRecord
from afterimage.server.dependencies import get_library

router = APIRouter(tags=["ingest"])

# Simple in-memory job tracker
_jobs: dict[str, dict] = {}


class IngestFolderRequest(BaseModel):
    path: str
    recursive: bool = True


class IngestResponse(BaseModel):
    ingested: list[ImageRecord]


class JobResponse(BaseModel):
    job_id: str


class JobStatus(BaseModel):
    total: int
    processed: int
    errors: int
    done: bool


@router.post("/ingest/upload", response_model=IngestResponse)
async def upload_files(
    files: list[UploadFile] = File(...),
    lib: Library = Depends(get_library),
) -> IngestResponse:
    ingested: list[ImageRecord] = []

    for upload in files:
        # Save to temp file
        suffix = Path(upload.filename or "image.jpg").suffix
        with tempfile.NamedTemporaryFile(suffix=suffix, delete=False) as tmp:
            content = await upload.read()
            tmp.write(content)
            tmp_path = Path(tmp.name)

        result = lib.pipeline.ingest_single_and_save(tmp_path)
        if result:
            ingested.append(result)

        # Clean up temp file
        tmp_path.unlink(missing_ok=True)

    return IngestResponse(ingested=ingested)


@router.post("/ingest/folder", response_model=JobResponse)
def ingest_folder(
    req: IngestFolderRequest,
    lib: Library = Depends(get_library),
) -> JobResponse:
    folder = Path(req.path).resolve()
    if not folder.is_dir():
        from fastapi import HTTPException
        raise HTTPException(status_code=400, detail=f"Not a directory: {req.path}")

    job_id = str(uuid.uuid4())
    _jobs[job_id] = {"total": 0, "processed": 0, "errors": 0, "done": False}

    def run_ingest():
        from afterimage.ingest.scanner import scan_for_images
        files = scan_for_images(folder, recursive=req.recursive)
        _jobs[job_id]["total"] = len(files)

        for f in files:
            try:
                lib.pipeline.ingest_file(f)
                _jobs[job_id]["processed"] += 1
            except Exception:
                _jobs[job_id]["errors"] += 1

        lib.index.save(lib.config.index_path)
        _jobs[job_id]["done"] = True

    Thread(target=run_ingest, daemon=True).start()
    return JobResponse(job_id=job_id)


@router.get("/ingest/status/{job_id}", response_model=JobStatus)
def ingest_status(job_id: str) -> JobStatus:
    job = _jobs.get(job_id)
    if job is None:
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail="Job not found")
    return JobStatus(**job)
