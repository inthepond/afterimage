"""Custom exception hierarchy."""

from __future__ import annotations


class AfterimageError(Exception):
    """Base exception for all Afterimage errors."""


class LibraryNotFoundError(AfterimageError):
    """No .afterimage/ directory found."""

    def __init__(self, path: str | None = None):
        msg = "No Afterimage library found"
        if path:
            msg += f" at or above {path}"
        msg += ". Run `afterimage init <path>` to create one."
        super().__init__(msg)


class ImageNotFoundError(AfterimageError):
    """Image not found in the database."""

    def __init__(self, identifier: int | str):
        super().__init__(f"Image not found: {identifier}")


class DuplicateImageError(AfterimageError):
    """Image already exists in the library."""

    def __init__(self, path: str, existing_id: int):
        self.existing_id = existing_id
        super().__init__(f"Image already in library (id={existing_id}): {path}")


class UnsupportedFileError(AfterimageError):
    """File type is not supported for ingestion."""

    def __init__(self, path: str):
        super().__init__(f"Unsupported file type: {path}")


class ModelLoadError(AfterimageError):
    """Failed to load the embedding model."""


class ProviderError(AfterimageError):
    """Error from a web search provider."""

    def __init__(self, provider: str, message: str):
        self.provider = provider
        super().__init__(f"[{provider}] {message}")
