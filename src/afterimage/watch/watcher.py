"""File system watcher for auto-ingestion using watchdog."""

from __future__ import annotations

import time
from pathlib import Path

from watchdog.events import FileSystemEventHandler, FileCreatedEvent, FileMovedEvent
from watchdog.observers import Observer

from afterimage.ingest.supported import is_image


class IngestHandler(FileSystemEventHandler):
    """Handles new image files by ingesting them into the library."""

    def __init__(self, library: "Library"):  # noqa: F821
        self.library = library

    def on_created(self, event: FileCreatedEvent) -> None:
        if event.is_directory:
            return
        if is_image(event.src_path):
            # Small delay to ensure file is fully written
            time.sleep(0.5)
            try:
                self.library.pipeline.ingest_single_and_save(Path(event.src_path))
            except Exception as e:
                print(f"[watch] Failed to ingest {event.src_path}: {e}")

    def on_moved(self, event: FileMovedEvent) -> None:
        if event.is_directory:
            return
        if is_image(event.dest_path):
            time.sleep(0.5)
            try:
                self.library.pipeline.ingest_single_and_save(Path(event.dest_path))
            except Exception as e:
                print(f"[watch] Failed to ingest {event.dest_path}: {e}")


def start_watching(library: "Library") -> None:  # noqa: F821
    """Start watching all registered paths. Blocks until Ctrl+C."""
    watch_paths = library.db.list_watch_paths()
    if not watch_paths:
        return

    handler = IngestHandler(library)
    observer = Observer()

    for wp in watch_paths:
        path = wp["path"]
        recursive = bool(wp.get("recursive", True))
        if Path(path).is_dir():
            observer.schedule(handler, path, recursive=recursive)

    observer.start()
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        observer.stop()
    observer.join()
