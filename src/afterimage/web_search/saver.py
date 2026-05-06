"""Save web images to the local library."""

from __future__ import annotations

import tempfile
from pathlib import Path

import httpx

from afterimage.core.library import Library
from afterimage.core.models import ImageRecord


def save_web_image(
    lib: Library,
    image_url: str,
    source_url: str,
    author: str | None = None,
    license: str | None = None,
    provider: str | None = None,
) -> ImageRecord | None:
    """Download a web image and ingest it into the library."""
    # Download image
    resp = httpx.get(image_url, timeout=30, follow_redirects=True)
    resp.raise_for_status()

    # Determine file extension from content type
    content_type = resp.headers.get("content-type", "")
    ext = ".jpg"  # default
    if "png" in content_type:
        ext = ".png"
    elif "webp" in content_type:
        ext = ".webp"
    elif "gif" in content_type:
        ext = ".gif"

    # Save to temp file
    with tempfile.NamedTemporaryFile(suffix=ext, delete=False) as tmp:
        tmp.write(resp.content)
        tmp_path = Path(tmp.name)

    # Ingest the file
    result = lib.pipeline.ingest_single_and_save(tmp_path)

    if result:
        # Update with web source metadata
        lib.db.conn.execute(
            """UPDATE images SET source = 'web', source_url = ?, source_author = ?,
               source_license = ?, source_provider = ? WHERE id = ?""",
            (source_url, author, license, provider, result.id),
        )
        lib.db.conn.commit()
        result = lib.db.get_image(result.id)

    # Clean up temp file
    tmp_path.unlink(missing_ok=True)

    return result
