"""afterimage serve — start the web UI server."""

from __future__ import annotations

from pathlib import Path

import typer
from rich.console import Console

console = Console()


def serve(
    host: str = typer.Option("127.0.0.1", "--host", "-h", help="Host to bind to."),
    port: int = typer.Option(8000, "--port", "-p", help="Port to bind to."),
    library_path: Path | None = typer.Option(None, "--library", "-l", help="Path to library root."),
    reload: bool = typer.Option(False, "--reload", help="Enable auto-reload for development."),
) -> None:
    """Start the Afterimage web UI server."""
    import uvicorn

    from afterimage.core.config import find_library

    # Validate library exists
    config = find_library(library_path)
    console.print(f"[green]Starting Afterimage server for library at {config.root_path}[/green]")
    console.print(f"[blue]Open http://{host}:{port} in your browser[/blue]")

    # Set library path as env var so the FastAPI app can find it
    import os
    os.environ["AFTERIMAGE_LIBRARY_ROOT"] = str(config.root_path)

    uvicorn.run(
        "afterimage.server.app:create_app",
        factory=True,
        host=host,
        port=port,
        reload=reload,
    )
