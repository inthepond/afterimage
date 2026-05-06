"""SQLite database management with schema migrations."""

from __future__ import annotations

import json
import sqlite3
from datetime import datetime
from pathlib import Path

from afterimage.core.models import Collection, ImageRecord, PaletteColor, ReversePromptResult

SCHEMA_VERSION = 4  # v0.1=1, v0.2=2, v0.3=3, v0.4=4

MIGRATIONS: dict[int, list[str]] = {
    1: [
        # v0.1: images + schema_version
        """CREATE TABLE IF NOT EXISTS images (
            id              INTEGER PRIMARY KEY AUTOINCREMENT,
            path            TEXT NOT NULL,
            hash            TEXT NOT NULL UNIQUE,
            thumbnail_path  TEXT NOT NULL,
            width           INTEGER,
            height          INTEGER,
            format          TEXT,
            file_size       INTEGER,
            source          TEXT NOT NULL DEFAULT 'local',
            source_url      TEXT,
            source_author   TEXT,
            source_license  TEXT,
            source_provider TEXT,
            faiss_id        INTEGER,
            created_at      TEXT NOT NULL DEFAULT (datetime('now')),
            updated_at      TEXT NOT NULL DEFAULT (datetime('now'))
        )""",
        "CREATE INDEX IF NOT EXISTS idx_images_hash ON images(hash)",
        "CREATE INDEX IF NOT EXISTS idx_images_path ON images(path)",
        "CREATE INDEX IF NOT EXISTS idx_images_source ON images(source)",
        """CREATE TABLE IF NOT EXISTS schema_version (
            version    INTEGER NOT NULL,
            applied_at TEXT NOT NULL DEFAULT (datetime('now'))
        )""",
    ],
    2: [
        # v0.2: palettes, collections, watch_paths
        """CREATE TABLE IF NOT EXISTS palettes (
            id         INTEGER PRIMARY KEY AUTOINCREMENT,
            image_id   INTEGER NOT NULL REFERENCES images(id) ON DELETE CASCADE,
            position   INTEGER NOT NULL,
            hex        TEXT NOT NULL,
            r          INTEGER NOT NULL,
            g          INTEGER NOT NULL,
            b          INTEGER NOT NULL,
            l          REAL NOT NULL,
            a_star     REAL NOT NULL,
            b_star     REAL NOT NULL,
            percentage REAL
        )""",
        "CREATE INDEX IF NOT EXISTS idx_palettes_image ON palettes(image_id)",
        "CREATE INDEX IF NOT EXISTS idx_palettes_hex ON palettes(hex)",
        """CREATE TABLE IF NOT EXISTS collections (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            name        TEXT NOT NULL,
            description TEXT,
            type        TEXT NOT NULL DEFAULT 'manual',
            query_json  TEXT,
            created_at  TEXT NOT NULL DEFAULT (datetime('now')),
            updated_at  TEXT NOT NULL DEFAULT (datetime('now'))
        )""",
        """CREATE TABLE IF NOT EXISTS collection_images (
            collection_id INTEGER NOT NULL REFERENCES collections(id) ON DELETE CASCADE,
            image_id      INTEGER NOT NULL REFERENCES images(id) ON DELETE CASCADE,
            position      INTEGER,
            added_at      TEXT NOT NULL DEFAULT (datetime('now')),
            PRIMARY KEY (collection_id, image_id)
        )""",
        """CREATE TABLE IF NOT EXISTS watch_paths (
            id           INTEGER PRIMARY KEY AUTOINCREMENT,
            path         TEXT NOT NULL UNIQUE,
            recursive    INTEGER NOT NULL DEFAULT 1,
            active       INTEGER NOT NULL DEFAULT 1,
            last_scanned TEXT,
            created_at   TEXT NOT NULL DEFAULT (datetime('now'))
        )""",
    ],
    3: [
        # v0.3: reverse_prompts
        """CREATE TABLE IF NOT EXISTS reverse_prompts (
            id                INTEGER PRIMARY KEY AUTOINCREMENT,
            image_id          INTEGER NOT NULL REFERENCES images(id) ON DELETE CASCADE,
            method            TEXT NOT NULL,
            description       TEXT,
            style_tags        TEXT,
            prompt_suggestion TEXT,
            created_at        TEXT NOT NULL DEFAULT (datetime('now'))
        )""",
        "CREATE INDEX IF NOT EXISTS idx_reverse_prompts_image ON reverse_prompts(image_id)",
    ],
    4: [
        # v0.4: web_search_cache
        """CREATE TABLE IF NOT EXISTS web_search_cache (
            id           INTEGER PRIMARY KEY AUTOINCREMENT,
            query_hash   TEXT NOT NULL,
            provider     TEXT NOT NULL,
            results_json TEXT NOT NULL,
            created_at   TEXT NOT NULL DEFAULT (datetime('now')),
            expires_at   TEXT NOT NULL
        )""",
        "CREATE INDEX IF NOT EXISTS idx_web_cache_query ON web_search_cache(query_hash, provider)",
    ],
}


class Database:
    def __init__(self, db_path: Path):
        self.db_path = db_path
        self._conn: sqlite3.Connection | None = None

    @property
    def conn(self) -> sqlite3.Connection:
        if self._conn is None:
            self._conn = sqlite3.connect(str(self.db_path), check_same_thread=False)
            self._conn.execute("PRAGMA journal_mode=WAL")
            self._conn.execute("PRAGMA foreign_keys=ON")
            self._conn.row_factory = sqlite3.Row
        return self._conn

    def close(self) -> None:
        if self._conn:
            self._conn.close()
            self._conn = None

    def migrate(self) -> None:
        """Apply pending schema migrations."""
        cur = self.conn.cursor()
        # Check if schema_version table exists
        cur.execute(
            "SELECT name FROM sqlite_master WHERE type='table' AND name='schema_version'"
        )
        if cur.fetchone() is None:
            current = 0
        else:
            cur.execute("SELECT MAX(version) FROM schema_version")
            row = cur.fetchone()
            current = row[0] if row[0] is not None else 0

        for version in range(current + 1, SCHEMA_VERSION + 1):
            if version in MIGRATIONS:
                for sql in MIGRATIONS[version]:
                    cur.execute(sql)
                cur.execute("INSERT INTO schema_version (version) VALUES (?)", (version,))
        self.conn.commit()

    # --- Image CRUD ---

    def insert_image(
        self,
        path: str,
        hash: str,
        thumbnail_path: str,
        width: int | None = None,
        height: int | None = None,
        format: str | None = None,
        file_size: int | None = None,
        source: str = "local",
        source_url: str | None = None,
        source_author: str | None = None,
        source_license: str | None = None,
        source_provider: str | None = None,
        faiss_id: int | None = None,
    ) -> ImageRecord:
        cur = self.conn.execute(
            """INSERT INTO images
               (path, hash, thumbnail_path, width, height, format, file_size,
                source, source_url, source_author, source_license, source_provider, faiss_id)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (
                path, hash, thumbnail_path, width, height, format, file_size,
                source, source_url, source_author, source_license, source_provider, faiss_id,
            ),
        )
        self.conn.commit()
        return self.get_image(cur.lastrowid)  # type: ignore[arg-type]

    def get_image(self, image_id: int) -> ImageRecord:
        row = self.conn.execute("SELECT * FROM images WHERE id = ?", (image_id,)).fetchone()
        if row is None:
            from afterimage.core.exceptions import ImageNotFoundError
            raise ImageNotFoundError(image_id)
        return self._row_to_image(row)

    def get_image_by_hash(self, hash: str) -> ImageRecord | None:
        row = self.conn.execute("SELECT * FROM images WHERE hash = ?", (hash,)).fetchone()
        return self._row_to_image(row) if row else None

    def image_exists_by_hash(self, hash: str) -> bool:
        row = self.conn.execute("SELECT 1 FROM images WHERE hash = ?", (hash,)).fetchone()
        return row is not None

    def list_images(
        self, limit: int = 50, offset: int = 0, sort: str = "created_at"
    ) -> tuple[list[ImageRecord], int]:
        allowed_sorts = {"created_at", "path", "file_size", "id"}
        if sort not in allowed_sorts:
            sort = "created_at"
        total = self.conn.execute("SELECT COUNT(*) FROM images").fetchone()[0]
        rows = self.conn.execute(
            f"SELECT * FROM images ORDER BY {sort} DESC LIMIT ? OFFSET ?",
            (limit, offset),
        ).fetchall()
        return [self._row_to_image(r) for r in rows], total

    def delete_image(self, image_id: int) -> None:
        self.conn.execute("DELETE FROM images WHERE id = ?", (image_id,))
        self.conn.commit()

    def update_faiss_id(self, image_id: int, faiss_id: int) -> None:
        self.conn.execute(
            "UPDATE images SET faiss_id = ? WHERE id = ?", (faiss_id, image_id)
        )
        self.conn.commit()

    def get_all_image_ids(self) -> list[int]:
        rows = self.conn.execute("SELECT id FROM images ORDER BY id").fetchall()
        return [r[0] for r in rows]

    # --- Palette ---

    def insert_palette(self, image_id: int, colors: list[PaletteColor]) -> None:
        self.conn.executemany(
            """INSERT INTO palettes (image_id, position, hex, r, g, b, l, a_star, b_star, percentage)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            [
                (image_id, c.position, c.hex, c.r, c.g, c.b, c.l, c.a_star, c.b_star, c.percentage)
                for c in colors
            ],
        )
        self.conn.commit()

    def get_palette(self, image_id: int) -> list[PaletteColor]:
        rows = self.conn.execute(
            "SELECT * FROM palettes WHERE image_id = ? ORDER BY position", (image_id,)
        ).fetchall()
        return [
            PaletteColor(
                hex=r["hex"], r=r["r"], g=r["g"], b=r["b"],
                l=r["l"], a_star=r["a_star"], b_star=r["b_star"],
                position=r["position"], percentage=r["percentage"],
            )
            for r in rows
        ]

    def get_all_palettes(self) -> dict[int, list[PaletteColor]]:
        rows = self.conn.execute(
            "SELECT * FROM palettes ORDER BY image_id, position"
        ).fetchall()
        result: dict[int, list[PaletteColor]] = {}
        for r in rows:
            img_id = r["image_id"]
            color = PaletteColor(
                hex=r["hex"], r=r["r"], g=r["g"], b=r["b"],
                l=r["l"], a_star=r["a_star"], b_star=r["b_star"],
                position=r["position"], percentage=r["percentage"],
            )
            result.setdefault(img_id, []).append(color)
        return result

    # --- Collections ---

    def create_collection(
        self, name: str, description: str | None = None,
        type: str = "manual", query_json: str | None = None,
    ) -> Collection:
        cur = self.conn.execute(
            """INSERT INTO collections (name, description, type, query_json)
               VALUES (?, ?, ?, ?)""",
            (name, description, type, query_json),
        )
        self.conn.commit()
        return self.get_collection(cur.lastrowid)  # type: ignore[arg-type]

    def get_collection(self, collection_id: int) -> Collection:
        row = self.conn.execute(
            "SELECT * FROM collections WHERE id = ?", (collection_id,)
        ).fetchone()
        if row is None:
            raise ValueError(f"Collection not found: {collection_id}")
        count = self.conn.execute(
            "SELECT COUNT(*) FROM collection_images WHERE collection_id = ?",
            (collection_id,),
        ).fetchone()[0]
        cover = self.conn.execute(
            """SELECT i.thumbnail_path FROM collection_images ci
               JOIN images i ON i.id = ci.image_id
               WHERE ci.collection_id = ? ORDER BY ci.added_at DESC LIMIT 1""",
            (collection_id,),
        ).fetchone()
        return Collection(
            id=row["id"], name=row["name"], description=row["description"],
            type=row["type"], query_json=row["query_json"],
            image_count=count, cover_thumbnail=cover[0] if cover else None,
            created_at=row["created_at"], updated_at=row["updated_at"],
        )

    def list_collections(self) -> list[Collection]:
        rows = self.conn.execute("SELECT id FROM collections ORDER BY name").fetchall()
        return [self.get_collection(r["id"]) for r in rows]

    def delete_collection(self, collection_id: int) -> None:
        self.conn.execute("DELETE FROM collections WHERE id = ?", (collection_id,))
        self.conn.commit()

    def add_images_to_collection(self, collection_id: int, image_ids: list[int]) -> None:
        self.conn.executemany(
            "INSERT OR IGNORE INTO collection_images (collection_id, image_id) VALUES (?, ?)",
            [(collection_id, img_id) for img_id in image_ids],
        )
        self.conn.commit()

    def remove_images_from_collection(self, collection_id: int, image_ids: list[int]) -> None:
        placeholders = ",".join("?" * len(image_ids))
        self.conn.execute(
            f"DELETE FROM collection_images WHERE collection_id = ? AND image_id IN ({placeholders})",
            [collection_id, *image_ids],
        )
        self.conn.commit()

    def get_collection_images(
        self, collection_id: int, limit: int = 50, offset: int = 0
    ) -> tuple[list[ImageRecord], int]:
        total = self.conn.execute(
            "SELECT COUNT(*) FROM collection_images WHERE collection_id = ?",
            (collection_id,),
        ).fetchone()[0]
        rows = self.conn.execute(
            """SELECT i.* FROM images i
               JOIN collection_images ci ON ci.image_id = i.id
               WHERE ci.collection_id = ?
               ORDER BY ci.added_at DESC LIMIT ? OFFSET ?""",
            (collection_id, limit, offset),
        ).fetchall()
        return [self._row_to_image(r) for r in rows], total

    # --- Watch paths ---

    def add_watch_path(self, path: str, recursive: bool = True) -> int:
        cur = self.conn.execute(
            "INSERT OR IGNORE INTO watch_paths (path, recursive) VALUES (?, ?)",
            (path, int(recursive)),
        )
        self.conn.commit()
        return cur.lastrowid  # type: ignore[return-value]

    def list_watch_paths(self) -> list[dict]:
        rows = self.conn.execute("SELECT * FROM watch_paths WHERE active = 1").fetchall()
        return [dict(r) for r in rows]

    def remove_watch_path(self, watch_id: int) -> None:
        self.conn.execute("DELETE FROM watch_paths WHERE id = ?", (watch_id,))
        self.conn.commit()

    # --- Reverse prompts ---

    def insert_reverse_prompt(
        self, image_id: int, method: str, description: str | None,
        style_tags: list[str] | None, prompt_suggestion: str | None,
    ) -> ReversePromptResult:
        self.conn.execute(
            """INSERT INTO reverse_prompts (image_id, method, description, style_tags, prompt_suggestion)
               VALUES (?, ?, ?, ?, ?)""",
            (image_id, method, description, json.dumps(style_tags or []), prompt_suggestion),
        )
        self.conn.commit()
        return ReversePromptResult(
            image_id=image_id, method=method, description=description,
            style_tags=style_tags or [], prompt_suggestion=prompt_suggestion,
        )

    def get_reverse_prompt(self, image_id: int) -> ReversePromptResult | None:
        row = self.conn.execute(
            "SELECT * FROM reverse_prompts WHERE image_id = ? ORDER BY created_at DESC LIMIT 1",
            (image_id,),
        ).fetchone()
        if row is None:
            return None
        return ReversePromptResult(
            image_id=row["image_id"], method=row["method"],
            description=row["description"],
            style_tags=json.loads(row["style_tags"]) if row["style_tags"] else [],
            prompt_suggestion=row["prompt_suggestion"],
        )

    # --- Web search cache ---

    def cache_web_results(
        self, query_hash: str, provider: str, results_json: str, ttl_hours: int = 24,
    ) -> None:
        from datetime import timedelta
        expires = (datetime.utcnow() + timedelta(hours=ttl_hours)).isoformat()
        self.conn.execute(
            """INSERT INTO web_search_cache (query_hash, provider, results_json, expires_at)
               VALUES (?, ?, ?, ?)""",
            (query_hash, provider, results_json, expires),
        )
        self.conn.commit()

    def get_cached_web_results(self, query_hash: str, provider: str) -> str | None:
        row = self.conn.execute(
            """SELECT results_json FROM web_search_cache
               WHERE query_hash = ? AND provider = ? AND expires_at > datetime('now')
               ORDER BY created_at DESC LIMIT 1""",
            (query_hash, provider),
        ).fetchone()
        return row[0] if row else None

    # --- Helpers ---

    @staticmethod
    def _row_to_image(row: sqlite3.Row) -> ImageRecord:
        return ImageRecord(
            id=row["id"], path=row["path"], hash=row["hash"],
            thumbnail_path=row["thumbnail_path"],
            width=row["width"], height=row["height"],
            format=row["format"], file_size=row["file_size"],
            source=row["source"], source_url=row["source_url"],
            source_author=row["source_author"], source_license=row["source_license"],
            source_provider=row["source_provider"], faiss_id=row["faiss_id"],
            created_at=row["created_at"], updated_at=row["updated_at"],
        )
