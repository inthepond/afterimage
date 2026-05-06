"""Walk directories and filter by supported extensions."""

from __future__ import annotations

from pathlib import Path

from afterimage.ingest.supported import IMAGE_EXTENSIONS


def scan_for_images(directory: Path, recursive: bool = True) -> list[Path]:
    """Find all supported image files in a directory."""
    results: list[Path] = []
    if not directory.is_dir():
        return results

    pattern = "**/*" if recursive else "*"
    for p in directory.glob(pattern):
        if p.is_file() and p.suffix.lower() in IMAGE_EXTENSIONS:
            results.append(p)

    results.sort(key=lambda p: p.name)
    return results
