"""Afterimage CLI — main Typer application."""

from __future__ import annotations

import typer

app = typer.Typer(
    name="afterimage",
    help="A visual memory for creatives — search by vibe, not by filename.",
    no_args_is_help=True,
)


# Register subcommands
from afterimage.cli.init_cmd import init  # noqa: E402
from afterimage.cli.add_cmd import add  # noqa: E402
from afterimage.cli.search_cmd import search  # noqa: E402
from afterimage.cli.similar_cmd import similar  # noqa: E402
from afterimage.cli.serve_cmd import serve  # noqa: E402
from afterimage.cli.watch_cmd import watch  # noqa: E402
from afterimage.cli.collection_cmd import collection_app  # noqa: E402

app.command()(init)
app.command()(add)
app.command()(search)
app.command()(similar)
app.command()(serve)
app.command()(watch)
app.add_typer(collection_app, name="collection", help="Manage collections.")


if __name__ == "__main__":
    app()
