"""Import from Eagle app library."""

from __future__ import annotations

import json
from pathlib import Path

from afterimage.core.library import Library


def import_eagle_library(lib: Library, eagle_library_path: Path) -> int:
    """Import images from an Eagle library folder.

    Eagle stores images in:
        <library>.library/images/<id>/
    Each folder has a metadata.json and the image file.
    """
    images_dir = eagle_library_path / "images"
    if not images_dir.is_dir():
        raise ValueError(f"Not a valid Eagle library: {eagle_library_path}")

    count = 0
    for item_dir in images_dir.iterdir():
        if not item_dir.is_dir():
            continue

        meta_file = item_dir / "metadata.json"
        if not meta_file.exists():
            continue

        meta = json.loads(meta_file.read_text())
        ext = meta.get("ext", "")
        name = meta.get("name", "image")

        # Find the actual image file
        image_file = item_dir / f"{name}.{ext}"
        if not image_file.exists():
            # Try to find any image file in the directory
            from afterimage.ingest.supported import IMAGE_EXTENSIONS
            for f in item_dir.iterdir():
                if f.suffix.lower() in IMAGE_EXTENSIONS:
                    image_file = f
                    break
            else:
                continue

        result = lib.pipeline.ingest_file(image_file)
        if result:
            count += 1

    lib.index.save(lib.config.index_path)
    return count
