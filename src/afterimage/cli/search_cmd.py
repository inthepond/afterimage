"""afterimage search — text-to-image search."""

from __future__ import annotations

from pathlib import Path

import typer
from rich.console import Console
from rich.table import Table

from afterimage.core.config import find_library
from afterimage.core.library import Library

console = Console()


def search(
    query: str = typer.Argument(..., help="Text query to search for."),
    limit: int = typer.Option(20, "--limit", "-n", help="Max results."),
    library_path: Path | None = typer.Option(None, "--library", "-l", help="Path to library root."),
) -> None:
    """Search your library by text description."""
    config = find_library(library_path)
    lib = Library(config)

    results = lib.search_text(query, limit=limit)

    if not results:
        console.print("[yellow]No results found.[/yellow]")
        lib.close()
        return

    table = Table(title=f'Search: "{query}"')
    table.add_column("#", style="dim", width=4)
    table.add_column("Score", width=8)
    table.add_column("Path")
    table.add_column("Size", width=12)

    for i, r in enumerate(results, 1):
        size = f"{r.image.width}x{r.image.height}" if r.image.width else "?"
        table.add_row(str(i), f"{r.score:.4f}", r.image.path, size)

    console.print(table)
    lib.close()
