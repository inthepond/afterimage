"""Thumbnail generation using Pillow."""

from __future__ import annotations

from pathlib import Path

from PIL import Image


def generate_thumbnail(
    source: Path, output_dir: Path, file_hash: str, max_size: int = 400
) -> Path:
    """Generate a WebP thumbnail. Returns the output path."""
    subdir = output_dir / file_hash[:2]
    subdir.mkdir(parents=True, exist_ok=True)
    thumb_path = subdir / f"{file_hash}.webp"

    if thumb_path.exists():
        return thumb_path

    img = Image.open(source)
    img.thumbnail((max_size, max_size), Image.LANCZOS)
    if img.mode not in ("RGB", "L"):
        img = img.convert("RGB")
    img.save(thumb_path, "WEBP", quality=80)
    return thumb_path


def get_image_metadata(path: Path) -> dict:
    """Extract basic image metadata."""
    try:
        img = Image.open(path)
        return {
            "width": img.width,
            "height": img.height,
            "format": img.format or path.suffix.lstrip(".").upper(),
            "file_size": path.stat().st_size,
        }
    except Exception:
        return {
            "width": None,
            "height": None,
            "format": path.suffix.lstrip(".").upper(),
            "file_size": path.stat().st_size if path.exists() else None,
        }
