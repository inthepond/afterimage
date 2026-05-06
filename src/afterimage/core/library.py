"""Central Library facade — the main entry point for all operations."""

from __future__ import annotations

from pathlib import Path

from afterimage.core.config import LibraryConfig
from afterimage.core.database import Database
from afterimage.core.models import ImageRecord, SearchResult
from afterimage.embedding.encoder import EmbeddingEncoder
from afterimage.embedding.index import FaissIndex
from afterimage.ingest.pipeline import IngestPipeline


class Library:
    """Central facade for all Afterimage operations. Lazily initializes subsystems."""

    def __init__(self, config: LibraryConfig):
        self.config = config
        self._db: Database | None = None
        self._index: FaissIndex | None = None
        self._encoder: EmbeddingEncoder | None = None
        self._pipeline: IngestPipeline | None = None

    @property
    def db(self) -> Database:
        if self._db is None:
            self._db = Database(self.config.db_path)
            self._db.migrate()
        return self._db

    @property
    def index(self) -> FaissIndex:
        if self._index is None:
            self._index = FaissIndex.load(self.config.index_path, self.config.embedding_dim)
        return self._index

    @property
    def encoder(self) -> EmbeddingEncoder:
        if self._encoder is None:
            self._encoder = EmbeddingEncoder(self.config.model_name)
        return self._encoder

    @property
    def pipeline(self) -> IngestPipeline:
        if self._pipeline is None:
            self._pipeline = IngestPipeline(self)
        return self._pipeline

    def close(self) -> None:
        if self._db:
            self._db.close()

    # --- Ingest ---

    def ingest(self, path: Path, recursive: bool = True, show_progress: bool = True) -> list[ImageRecord]:
        path = Path(path).resolve()
        if path.is_file():
            result = self.pipeline.ingest_single_and_save(path)
            return [result] if result else []
        elif path.is_dir():
            return self.pipeline.ingest_directory(path, recursive=recursive, show_progress=show_progress)
        return []

    # --- Search ---

    def search_text(self, query: str, limit: int = 50) -> list[SearchResult]:
        embedding = self.encoder.encode_text(query)
        results = self.index.search(embedding, k=limit)
        return self._ids_to_results(results)

    def search_image(self, image_path: Path, limit: int = 50) -> list[SearchResult]:
        embedding = self.encoder.encode_image(image_path)
        results = self.index.search(embedding, k=limit)
        return self._ids_to_results(results)

    def search_image_bytes(self, image_bytes: bytes, limit: int = 50) -> list[SearchResult]:
        from io import BytesIO
        from PIL import Image
        img = Image.open(BytesIO(image_bytes))
        embedding = self.encoder.encode_image_pil(img)
        results = self.index.search(embedding, k=limit)
        return self._ids_to_results(results)

    def get_similar(self, image_id: int, limit: int = 20) -> list[SearchResult]:
        image = self.db.get_image(image_id)
        return self.search_image(Path(image.path), limit=limit + 1)[1:]  # exclude self

    def search_color(self, hex_colors: list[str], limit: int = 50) -> list[SearchResult]:
        from afterimage.color.search import search_by_colors
        return search_by_colors(self.db, hex_colors, limit=limit)

    # --- Helpers ---

    def _ids_to_results(self, id_score_pairs: list[tuple[int, float]]) -> list[SearchResult]:
        results: list[SearchResult] = []
        for db_id, score in id_score_pairs:
            try:
                image = self.db.get_image(db_id)
                results.append(SearchResult(image=image, score=score))
            except Exception:
                continue
        return results
