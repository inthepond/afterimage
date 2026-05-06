"""afterimage similar — find visually similar images."""

from __future__ import annotations

from pathlib import Path

import typer
from rich.console import Console
from rich.table import Table

from afterimage.core.config import find_library
from afterimage.core.library import Library

console = Console()


def similar(
    image: Path = typer.Argument(..., help="Image to find similar images for."),
    limit: int = typer.Option(20, "--limit", "-n", help="Max results."),
    library_path: Path | None = typer.Option(None, "--library", "-l", help="Path to library root."),
) -> None:
    """Find images visually similar to the given image."""
    config = find_library(library_path)
    lib = Library(config)

    image = image.resolve()
    if not image.is_file():
        console.print(f"[red]File not found: {image}[/red]")
        raise typer.Exit(1)

    console.print(f"[blue]Finding images similar to {image.name}...[/blue]")

    results = lib.search_image(image, limit=limit)

    if not results:
        console.print("[yellow]No similar images found.[/yellow]")
        lib.close()
        return

    table = Table(title=f"Similar to: {image.name}")
    table.add_column("#", style="dim", width=4)
    table.add_column("Score", width=8)
    table.add_column("Path")

    for i, r in enumerate(results, 1):
        table.add_row(str(i), f"{r.score:.4f}", r.image.path)

    console.print(table)
    lib.close()
