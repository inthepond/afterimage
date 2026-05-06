"""afterimage collection — manage collections."""

from __future__ import annotations

from pathlib import Path

import typer
from rich.console import Console
from rich.table import Table

from afterimage.core.config import find_library
from afterimage.core.library import Library

console = Console()

collection_app = typer.Typer(no_args_is_help=True)


@collection_app.command("list")
def list_collections(
    library_path: Path | None = typer.Option(None, "--library", "-l"),
) -> None:
    """List all collections."""
    config = find_library(library_path)
    lib = Library(config)

    collections = lib.db.list_collections()
    if not collections:
        console.print("[yellow]No collections yet. Create one with `afterimage collection create`.[/yellow]")
        return

    table = Table(title="Collections")
    table.add_column("ID", width=4)
    table.add_column("Name")
    table.add_column("Type", width=8)
    table.add_column("Images", width=8)

    for c in collections:
        table.add_row(str(c.id), c.name, c.type, str(c.image_count))

    console.print(table)
    lib.close()


@collection_app.command("create")
def create_collection(
    name: str = typer.Argument(..., help="Collection name."),
    description: str = typer.Option(None, "--description", "-d"),
    smart_query: str = typer.Option(None, "--query", "-q", help="For smart collections: search query to auto-populate."),
    library_path: Path | None = typer.Option(None, "--library", "-l"),
) -> None:
    """Create a new collection."""
    config = find_library(library_path)
    lib = Library(config)

    ctype = "smart" if smart_query else "manual"
    import json
    query_json = json.dumps({"query": smart_query}) if smart_query else None

    col = lib.db.create_collection(name, description, ctype, query_json)
    console.print(f"[green]Created collection '{col.name}' (id={col.id}, type={ctype})[/green]")
    lib.close()


@collection_app.command("add")
def add_to_collection(
    collection_id: int = typer.Argument(..., help="Collection ID."),
    image_ids: list[int] = typer.Argument(..., help="Image IDs to add."),
    library_path: Path | None = typer.Option(None, "--library", "-l"),
) -> None:
    """Add images to a collection."""
    config = find_library(library_path)
    lib = Library(config)
    lib.db.add_images_to_collection(collection_id, image_ids)
    console.print(f"[green]Added {len(image_ids)} image(s) to collection {collection_id}.[/green]")
    lib.close()


@collection_app.command("remove")
def remove_from_collection(
    collection_id: int = typer.Argument(..., help="Collection ID."),
    image_ids: list[int] = typer.Argument(..., help="Image IDs to remove."),
    library_path: Path | None = typer.Option(None, "--library", "-l"),
) -> None:
    """Remove images from a collection."""
    config = find_library(library_path)
    lib = Library(config)
    lib.db.remove_images_from_collection(collection_id, image_ids)
    console.print(f"[green]Removed {len(image_ids)} image(s) from collection {collection_id}.[/green]")
    lib.close()


@collection_app.command("delete")
def delete_collection(
    collection_id: int = typer.Argument(..., help="Collection ID to delete."),
    library_path: Path | None = typer.Option(None, "--library", "-l"),
) -> None:
    """Delete a collection (does not delete the images)."""
    config = find_library(library_path)
    lib = Library(config)
    lib.db.delete_collection(collection_id)
    console.print(f"[green]Deleted collection {collection_id}.[/green]")
    lib.close()
