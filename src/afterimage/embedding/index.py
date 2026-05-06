"""FAISS index wrapper for vector similarity search."""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np


class FaissIndex:
    def __init__(self, dimension: int):
        self.dimension = dimension
        self._index = None
        self._id_map: dict[int, int] = {}  # faiss_internal_id -> db_id
        self._reverse_map: dict[int, int] = {}  # db_id -> faiss_internal_id
        self._next_id: int = 0

    @classmethod
    def load(cls, index_path: Path, dimension: int) -> FaissIndex:
        import faiss

        instance = cls(dimension)
        ids_path = index_path.with_suffix(".ids.json")

        if index_path.exists():
            instance._index = faiss.read_index(str(index_path))
            if ids_path.exists():
                data = json.loads(ids_path.read_text())
                instance._id_map = {int(k): v for k, v in data["id_map"].items()}
                instance._reverse_map = {v: int(k) for k, v in data["id_map"].items()}
                instance._next_id = data.get("next_id", len(instance._id_map))
        else:
            inner = faiss.IndexFlatIP(dimension)
            instance._index = faiss.IndexIDMap(inner)
            instance._next_id = 0

        return instance

    @classmethod
    def create_empty(cls, dimension: int) -> FaissIndex:
        import faiss

        instance = cls(dimension)
        inner = faiss.IndexFlatIP(dimension)
        instance._index = faiss.IndexIDMap(inner)
        return instance

    def add(self, db_id: int, embedding: np.ndarray) -> int:
        """Add an embedding for the given database image ID. Returns the FAISS internal ID."""
        import faiss

        if self._index is None:
            inner = faiss.IndexFlatIP(self.dimension)
            self._index = faiss.IndexIDMap(inner)

        vec = embedding.reshape(1, -1).astype(np.float32)
        # Normalize for cosine similarity via inner product
        faiss.normalize_L2(vec)

        faiss_id = self._next_id
        self._index.add_with_ids(vec, np.array([faiss_id], dtype=np.int64))
        self._id_map[faiss_id] = db_id
        self._reverse_map[db_id] = faiss_id
        self._next_id += 1
        return faiss_id

    def search(self, query_embedding: np.ndarray, k: int = 50) -> list[tuple[int, float]]:
        """Search for similar embeddings. Returns list of (db_id, score)."""
        import faiss

        if self._index is None or self._index.ntotal == 0:
            return []

        vec = query_embedding.reshape(1, -1).astype(np.float32)
        faiss.normalize_L2(vec)

        k = min(k, self._index.ntotal)
        scores, indices = self._index.search(vec, k)

        results: list[tuple[int, float]] = []
        for score, faiss_id in zip(scores[0], indices[0]):
            if faiss_id == -1:
                continue
            db_id = self._id_map.get(int(faiss_id))
            if db_id is not None:
                results.append((db_id, float(score)))

        return results

    def remove(self, db_id: int) -> None:
        """Remove an embedding by database ID."""
        import faiss

        faiss_id = self._reverse_map.get(db_id)
        if faiss_id is not None and self._index is not None:
            self._index.remove_ids(np.array([faiss_id], dtype=np.int64))
            del self._id_map[faiss_id]
            del self._reverse_map[db_id]

    def save(self, index_path: Path) -> None:
        """Save the FAISS index and ID mapping to disk."""
        import faiss

        if self._index is None:
            return

        index_path.parent.mkdir(parents=True, exist_ok=True)
        faiss.write_index(self._index, str(index_path))

        ids_path = index_path.with_suffix(".ids.json")
        data = {
            "id_map": {str(k): v for k, v in self._id_map.items()},
            "next_id": self._next_id,
        }
        ids_path.write_text(json.dumps(data))

    @property
    def total(self) -> int:
        if self._index is None:
            return 0
        return self._index.ntotal

    @property
    def size_bytes(self) -> int:
        """Approximate memory size of the index."""
        return self.total * self.dimension * 4  # float32 = 4 bytes per dimension
