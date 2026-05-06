"""afterimage watch — watch folders for new files."""

from __future__ import annotations

from pathlib import Path

import typer
from rich.console import Console

from afterimage.core.config import find_library
from afterimage.core.library import Library

console = Console()


def watch(
    path: Path = typer.Argument(None, help="Folder to watch. If omitted, watches all registered paths."),
    library_path: Path | None = typer.Option(None, "--library", "-l", help="Path to library root."),
) -> None:
    """Watch a folder for new images and auto-ingest them."""
    config = find_library(library_path)
    lib = Library(config)

    if path:
        path = path.resolve()
        if not path.is_dir():
            console.print(f"[red]Not a directory: {path}[/red]")
            raise typer.Exit(1)
        lib.db.add_watch_path(str(path))
        console.print(f"[green]Added watch path: {path}[/green]")

    from afterimage.watch.watcher import start_watching

    watch_paths = lib.db.list_watch_paths()
    if not watch_paths:
        console.print("[yellow]No watch paths configured. Pass a folder path to add one.[/yellow]")
        raise typer.Exit(1)

    console.print("[blue]Watching for new images... (Ctrl+C to stop)[/blue]")
    for wp in watch_paths:
        console.print(f"  {wp['path']}")

    start_watching(lib)
