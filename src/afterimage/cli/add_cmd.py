"""afterimage add — ingest files or folders."""

from __future__ import annotations

from pathlib import Path

import typer
from rich.console import Console

from afterimage.core.config import find_library
from afterimage.core.library import Library

console = Console()


def add(
    path: Path = typer.Argument(..., help="File or folder to ingest."),
    recursive: bool = typer.Option(True, "--recursive/--no-recursive", "-r/-R", help="Recurse into subdirectories."),
    library_path: Path | None = typer.Option(None, "--library", "-l", help="Path to library root."),
) -> None:
    """Add images to your Afterimage library."""
    config = find_library(library_path)
    lib = Library(config)

    path = path.resolve()
    if not path.exists():
        console.print(f"[red]Path not found: {path}[/red]")
        raise typer.Exit(1)

    console.print(f"[blue]Ingesting from {path}...[/blue]")

    results = lib.ingest(path, recursive=recursive)

    if results:
        console.print(f"[green]Added {len(results)} image(s) to library.[/green]")
    else:
        console.print("[yellow]No new images to add (all duplicates or unsupported).[/yellow]")

    lib.close()
