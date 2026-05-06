"""Ingest pipeline: hash, thumbnail, embed, palette, store."""

from __future__ import annotations

import hashlib
from pathlib import Path

from rich.progress import track

from afterimage.core.models import ImageRecord
from afterimage.ingest.scanner import scan_for_images
from afterimage.ingest.supported import is_image
from afterimage.ingest.thumbnail import generate_thumbnail, get_image_metadata


def compute_sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(8192), b""):
            h.update(chunk)
    return h.hexdigest()


class IngestPipeline:
    def __init__(self, library: "Library"):  # noqa: F821
        self.library = library

    def ingest_file(self, path: Path, extract_colors: bool = True) -> ImageRecord | None:
        """Ingest a single file. Returns None if duplicate or unsupported."""
        path = path.resolve()
        if not path.is_file() or not is_image(str(path)):
            return None

        # 1. Dedup
        file_hash = compute_sha256(path)
        if self.library.db.image_exists_by_hash(file_hash):
            return None

        # 2. Thumbnail
        thumb_path = generate_thumbnail(
            path, self.library.config.thumbnail_dir, file_hash,
            self.library.config.thumbnail_max_size,
        )

        # 3. Embedding
        embedding = self.library.encoder.encode_image(path)

        # 4. Metadata
        meta = get_image_metadata(path)

        # 5. Store in DB
        record = self.library.db.insert_image(
            path=str(path),
            hash=file_hash,
            thumbnail_path=str(thumb_path.relative_to(self.library.config.thumbnail_dir)),
            width=meta["width"],
            height=meta["height"],
            format=meta["format"],
            file_size=meta["file_size"],
        )

        # 6. Add to FAISS index
        faiss_id = self.library.index.add(record.id, embedding)
        self.library.db.update_faiss_id(record.id, faiss_id)

        # 7. Extract colors (v0.2)
        if extract_colors:
            try:
                from afterimage.color.extractor import extract_palette
                colors = extract_palette(path)
                if colors:
                    self.library.db.insert_palette(record.id, colors)
            except Exception:
                pass  # Color extraction is non-critical

        return record

    def ingest_directory(
        self, dir_path: Path, recursive: bool = True, show_progress: bool = True,
    ) -> list[ImageRecord]:
        """Ingest all supported images in a directory."""
        files = scan_for_images(dir_path, recursive=recursive)
        if not files:
            return []

        results: list[ImageRecord] = []
        iterator = track(files, description="Ingesting...") if show_progress else files

        for f in iterator:
            result = self.ingest_file(f)
            if result:
                results.append(result)

        # Batch save FAISS index once at the end
        self.library.index.save(self.library.config.index_path)
        return results

    def ingest_single_and_save(self, path: Path) -> ImageRecord | None:
        """Ingest a single file and immediately save the index."""
        result = self.ingest_file(path)
        if result:
            self.library.index.save(self.library.config.index_path)
        return result
