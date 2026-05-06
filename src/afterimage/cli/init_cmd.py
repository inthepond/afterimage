"""afterimage init — create a new library."""

from __future__ import annotations

from pathlib import Path

import typer
from rich.console import Console

from afterimage.core.config import (
    AFTERIMAGE_DIR,
    THUMBNAILS_DIR,
    LibraryConfig,
    save_config,
)
from afterimage.core.database import Database
from afterimage.embedding.index import FaissIndex

console = Console()


def init(
    path: Path = typer.Argument(
        ..., help="Directory to initialize as an Afterimage library."
    ),
) -> None:
    """Create a new Afterimage library at the given path."""
    path = path.resolve()
    ai_dir = path / AFTERIMAGE_DIR

    if ai_dir.exists():
        console.print(f"[yellow]Library already exists at {path}[/yellow]")
        raise typer.Exit(1)

    # Create directory structure
    path.mkdir(parents=True, exist_ok=True)
    ai_dir.mkdir()
    (ai_dir / THUMBNAILS_DIR).mkdir()

    # Write default config
    config = LibraryConfig(root_path=path)
    save_config(config)

    # Create empty database with migrations
    db = Database(config.db_path)
    db.migrate()
    db.close()

    # Create empty FAISS index
    index = FaissIndex.create_empty(config.embedding_dim)
    index.save(config.index_path)

    console.print(f"[green]Initialized Afterimage library at {path}[/green]")
    console.print(f"  Database: {config.db_path}")
    console.print(f"  Index: {config.index_path}")
    console.print(f"  Thumbnails: {config.thumbnail_dir}")
    console.print()
    console.print("Next steps:")
    console.print(f"  afterimage add <files_or_folders>")
    console.print(f"  afterimage serve")
