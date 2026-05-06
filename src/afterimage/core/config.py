"""Library configuration management."""

from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path

try:
    import tomllib
except ImportError:
    try:
        import tomli as tomllib  # type: ignore[no-redef]
    except ImportError:
        tomllib = None  # type: ignore[assignment]


AFTERIMAGE_DIR = ".afterimage"
CONFIG_FILE = "config.toml"
DB_FILE = "afterimage.db"
FAISS_INDEX_FILE = "faiss.index"
FAISS_IDS_FILE = "faiss_ids.json"
THUMBNAILS_DIR = "thumbnails"

DEFAULT_MODEL = "ViT-B-16-SigLIP-384"
DEFAULT_EMBEDDING_DIM = 768
DEFAULT_THUMBNAIL_MAX_SIZE = 400


@dataclass
class LibraryConfig:
    root_path: Path
    model_name: str = DEFAULT_MODEL
    embedding_dim: int = DEFAULT_EMBEDDING_DIM
    thumbnail_max_size: int = DEFAULT_THUMBNAIL_MAX_SIZE
    watch_paths: list[str] = field(default_factory=list)

    @property
    def afterimage_dir(self) -> Path:
        return self.root_path / AFTERIMAGE_DIR

    @property
    def db_path(self) -> Path:
        return self.afterimage_dir / DB_FILE

    @property
    def index_path(self) -> Path:
        return self.afterimage_dir / FAISS_INDEX_FILE

    @property
    def ids_path(self) -> Path:
        return self.afterimage_dir / FAISS_IDS_FILE

    @property
    def thumbnail_dir(self) -> Path:
        return self.afterimage_dir / THUMBNAILS_DIR


@dataclass
class AppConfig:
    """Environment-level config (API keys, etc.)."""

    unsplash_access_key: str = ""
    unsplash_secret_key: str = ""
    pixabay_key: str = ""

    @classmethod
    def from_env(cls) -> AppConfig:
        return cls(
            unsplash_access_key=os.environ.get("AFTERIMAGE_UNSPLASH_ACCESS_KEY", ""),
            unsplash_secret_key=os.environ.get("AFTERIMAGE_UNSPLASH_SECRET_KEY", ""),
            pixabay_key=os.environ.get("AFTERIMAGE_PIXABAY_KEY", ""),
        )


def find_library(start_path: Path | None = None) -> LibraryConfig:
    """Walk up the directory tree to find .afterimage/."""
    path = (start_path or Path.cwd()).resolve()
    while True:
        candidate = path / AFTERIMAGE_DIR
        if candidate.is_dir():
            return load_config(path)
        parent = path.parent
        if parent == path:
            break
        path = parent
    from afterimage.core.exceptions import LibraryNotFoundError

    raise LibraryNotFoundError(str(start_path or Path.cwd()))


def load_config(library_root: Path) -> LibraryConfig:
    """Load config from .afterimage/config.toml."""
    config_path = library_root / AFTERIMAGE_DIR / CONFIG_FILE
    if config_path.exists():
        if tomllib is not None:
            with open(config_path, "rb") as f:
                data = tomllib.load(f)
        else:
            data = _parse_simple_toml(config_path.read_text())
        return LibraryConfig(
            root_path=library_root,
            model_name=data.get("model_name", DEFAULT_MODEL),
            embedding_dim=int(data.get("embedding_dim", DEFAULT_EMBEDDING_DIM)),
            thumbnail_max_size=int(data.get("thumbnail_max_size", DEFAULT_THUMBNAIL_MAX_SIZE)),
            watch_paths=data.get("watch_paths", []),
        )
    return LibraryConfig(root_path=library_root)


def _parse_simple_toml(text: str) -> dict:
    """Minimal TOML parser for our simple key = value config."""
    import ast
    result: dict = {}
    for line in text.strip().splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        if "=" not in line:
            continue
        key, _, value = line.partition("=")
        key = key.strip()
        value = value.strip()
        try:
            result[key] = ast.literal_eval(value)
        except (ValueError, SyntaxError):
            result[key] = value.strip('"').strip("'")
    return result


def save_config(config: LibraryConfig) -> None:
    """Save config to .afterimage/config.toml."""
    config_path = config.afterimage_dir / CONFIG_FILE
    lines = [
        f'model_name = "{config.model_name}"',
        f"embedding_dim = {config.embedding_dim}",
        f"thumbnail_max_size = {config.thumbnail_max_size}",
        f"watch_paths = {config.watch_paths!r}",
    ]
    config_path.write_text("\n".join(lines) + "\n")
