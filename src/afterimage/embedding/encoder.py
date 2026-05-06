"""Encode images and text into embedding vectors."""

from __future__ import annotations

from pathlib import Path

import numpy as np
from PIL import Image

from afterimage.embedding.manager import ModelManager


class EmbeddingEncoder:
    def __init__(self, model_name: str = "ViT-B-16-SigLIP-384"):
        self.model_name = model_name
        self._manager = ModelManager.get()

    def _ensure_model(self) -> None:
        self._manager.ensure_loaded(self.model_name)

    def encode_image(self, image_path: Path) -> np.ndarray:
        """Encode an image file to a normalized embedding vector."""
        self._ensure_model()
        import torch

        img = Image.open(image_path).convert("RGB")
        preprocessed = self._manager.preprocess(img).unsqueeze(0).to(self._manager.device)

        with torch.no_grad():
            embedding = self._manager.model.encode_image(preprocessed)
            embedding = embedding / embedding.norm(dim=-1, keepdim=True)

        return embedding.cpu().numpy().flatten().astype(np.float32)

    def encode_image_pil(self, img: Image.Image) -> np.ndarray:
        """Encode a PIL Image to a normalized embedding vector."""
        self._ensure_model()
        import torch

        img = img.convert("RGB")
        preprocessed = self._manager.preprocess(img).unsqueeze(0).to(self._manager.device)

        with torch.no_grad():
            embedding = self._manager.model.encode_image(preprocessed)
            embedding = embedding / embedding.norm(dim=-1, keepdim=True)

        return embedding.cpu().numpy().flatten().astype(np.float32)

    def encode_text(self, query: str) -> np.ndarray:
        """Encode a text query to a normalized embedding vector."""
        self._ensure_model()
        import torch

        tokens = self._manager.tokenizer([query]).to(self._manager.device)

        with torch.no_grad():
            embedding = self._manager.model.encode_text(tokens)
            embedding = embedding / embedding.norm(dim=-1, keepdim=True)

        return embedding.cpu().numpy().flatten().astype(np.float32)

    def encode_texts(self, queries: list[str]) -> np.ndarray:
        """Encode multiple text queries to normalized embedding vectors."""
        self._ensure_model()
        import torch

        tokens = self._manager.tokenizer(queries).to(self._manager.device)

        with torch.no_grad():
            embeddings = self._manager.model.encode_text(tokens)
            embeddings = embeddings / embeddings.norm(dim=-1, keepdim=True)

        return embeddings.cpu().numpy().astype(np.float32)
