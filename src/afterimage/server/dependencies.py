"""FastAPI dependency injection."""

from __future__ import annotations

import os
from functools import lru_cache
from pathlib import Path

from afterimage.core.config import AppConfig, find_library
from afterimage.core.library import Library


@lru_cache
def get_library() -> Library:
    """Get or create the Library singleton."""
    root = os.environ.get("AFTERIMAGE_LIBRARY_ROOT")
    config = find_library(Path(root) if root else None)
    return Library(config)


@lru_cache
def get_app_config() -> AppConfig:
    return AppConfig.from_env()
