"""Import from Pinterest export."""

from __future__ import annotations

import csv
import json
from io import StringIO
from pathlib import Path

import httpx

from afterimage.core.library import Library


def import_pinterest_export(lib: Library, export_file: Path) -> int:
    """Import images from a Pinterest export (CSV or JSON).

    Pinterest exports can contain image URLs that we download and ingest.
    """
    content = export_file.read_text()
    urls: list[str] = []

    if export_file.suffix == ".json":
        data = json.loads(content)
        if isinstance(data, list):
            for item in data:
                url = item.get("image_url") or item.get("url") or item.get("src")
                if url:
                    urls.append(url)
    elif export_file.suffix == ".csv":
        reader = csv.DictReader(StringIO(content))
        for row in reader:
            url = row.get("image_url") or row.get("url") or row.get("src")
            if url:
                urls.append(url)

    count = 0
    for url in urls:
        try:
            from afterimage.web_search.saver import save_web_image
            result = save_web_image(
                lib,
                image_url=url,
                source_url=url,
                author=None,
                license=None,
                provider="pinterest_import",
            )
            if result:
                count += 1
        except Exception:
            continue

    return count
