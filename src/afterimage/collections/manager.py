"""Collection management operations."""

from __future__ import annotations

from afterimage.core.database import Database
from afterimage.core.models import Collection


def get_or_create_collection(
    db: Database, name: str, description: str | None = None
) -> Collection:
    """Get a collection by name, creating it if it doesn't exist."""
    collections = db.list_collections()
    for c in collections:
        if c.name == name:
            return c
    return db.create_collection(name, description)
