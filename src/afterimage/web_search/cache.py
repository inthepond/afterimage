"""Web search result caching."""

from __future__ import annotations

import hashlib
import json

from afterimage.core.database import Database
from afterimage.core.models import WebResult


def make_query_hash(query: str, provider: str) -> str:
    return hashlib.sha256(f"{provider}:{query}".encode()).hexdigest()


def get_cached_results(db: Database, query: str, provider: str) -> list[WebResult] | None:
    query_hash = make_query_hash(query, provider)
    cached = db.get_cached_web_results(query_hash, provider)
    if cached is None:
        return None
    return [WebResult(**r) for r in json.loads(cached)]


def cache_results(
    db: Database, query: str, provider: str, results: list[WebResult], ttl_hours: int = 24
) -> None:
    query_hash = make_query_hash(query, provider)
    results_json = json.dumps([r.model_dump() for r in results])
    db.cache_web_results(query_hash, provider, results_json, ttl_hours)
