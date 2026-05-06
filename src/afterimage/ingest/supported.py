"""Supported file types for ingestion."""

from __future__ import annotations

IMAGE_EXTENSIONS = {
    ".jpg", ".jpeg", ".png", ".webp", ".gif", ".tiff", ".tif", ".bmp", ".svg",
}

# Broader support for future milestones
VIDEO_EXTENSIONS = {".mp4", ".mov", ".avi", ".mkv", ".webm"}
DOCUMENT_EXTENSIONS = {".pdf", ".psd"}

ALL_SUPPORTED = IMAGE_EXTENSIONS | VIDEO_EXTENSIONS | DOCUMENT_EXTENSIONS


def is_supported(path_str: str) -> bool:
    """Check if a file extension is supported for ingestion."""
    from pathlib import Path
    return Path(path_str).suffix.lower() in IMAGE_EXTENSIONS


def is_image(path_str: str) -> bool:
    from pathlib import Path
    return Path(path_str).suffix.lower() in IMAGE_EXTENSIONS
