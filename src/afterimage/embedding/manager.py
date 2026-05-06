"""Lazy, thread-safe embedding model loader."""

from __future__ import annotations

import threading


class ModelManager:
    """Thread-safe singleton for the embedding model."""

    _instance: ModelManager | None = None
    _lock = threading.Lock()

    def __init__(self) -> None:
        self._model = None
        self._preprocess = None
        self._tokenizer = None
        self._device: str | None = None
        self._model_name: str | None = None

    @classmethod
    def get(cls) -> ModelManager:
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = cls()
        return cls._instance

    @property
    def device(self) -> str:
        if self._device is None:
            raise RuntimeError("Model not loaded yet. Call ensure_loaded() first.")
        return self._device

    @property
    def model(self):
        if self._model is None:
            raise RuntimeError("Model not loaded yet. Call ensure_loaded() first.")
        return self._model

    @property
    def preprocess(self):
        if self._preprocess is None:
            raise RuntimeError("Model not loaded yet. Call ensure_loaded() first.")
        return self._preprocess

    @property
    def tokenizer(self):
        if self._tokenizer is None:
            raise RuntimeError("Model not loaded yet. Call ensure_loaded() first.")
        return self._tokenizer

    def ensure_loaded(self, model_name: str = "ViT-B-16-SigLIP-384") -> None:
        """Load the model if not already loaded. Imports are deferred to avoid slow startup."""
        if self._model is not None and self._model_name == model_name:
            return

        with self._lock:
            if self._model is not None and self._model_name == model_name:
                return

            import open_clip
            import torch

            if torch.cuda.is_available():
                self._device = "cuda"
            elif hasattr(torch.backends, "mps") and torch.backends.mps.is_available():
                self._device = "mps"
            else:
                self._device = "cpu"

            self._model, self._preprocess = open_clip.create_model_from_pretrained(
                f"hf-hub:timm/{model_name}"
            )
            self._tokenizer = open_clip.get_tokenizer(f"hf-hub:timm/{model_name}")
            self._model.eval()
            self._model.to(self._device)
            self._model_name = model_name

    @property
    def is_loaded(self) -> bool:
        return self._model is not None
