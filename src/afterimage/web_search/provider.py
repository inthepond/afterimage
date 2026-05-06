"""Abstract base class for web search providers."""

from __future__ import annotations

from abc import ABC, abstractmethod

import numpy as np

from afterimage.core.models import WebResult


class WebSearchProvider(ABC):
    """Base class for web image search providers."""

    name: str = ""
    requires_api_key: bool = True

    @abstractmethod
    def is_configured(self) -> bool:
        """Check if the provider has the necessary API keys."""
        ...

    @abstractmethod
    def search_by_text(self, query: str, limit: int = 50) -> list[WebResult]:
        """Search by natural language description."""
        ...

    def search_by_embedding(self, embedding: np.ndarray, limit: int = 50) -> list[WebResult]:
        """Search by CLIP/SigLIP embedding vector. Optional — not all providers support this."""
        return []
