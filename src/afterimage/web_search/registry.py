"""Provider registry — discover and manage web search providers."""

from __future__ import annotations

from afterimage.web_search.provider import WebSearchProvider
from afterimage.web_search.providers.unsplash import UnsplashProvider
from afterimage.web_search.providers.wikimedia import WikimediaProvider
from afterimage.web_search.providers.pixabay import PixabayProvider


_BUILTIN_PROVIDERS: list[type[WebSearchProvider]] = [
    UnsplashProvider,
    WikimediaProvider,
    PixabayProvider,
]


class ProviderRegistry:
    def __init__(self) -> None:
        self._providers: dict[str, WebSearchProvider] = {}
        for cls in _BUILTIN_PROVIDERS:
            instance = cls()
            self._providers[instance.name] = instance

    def get(self, name: str) -> WebSearchProvider | None:
        return self._providers.get(name)

    def list_all(self) -> list[dict]:
        return [
            {
                "name": p.name,
                "enabled": p.is_configured(),
                "has_api_key": not p.requires_api_key or p.is_configured(),
            }
            for p in self._providers.values()
        ]

    def get_configured(self) -> list[WebSearchProvider]:
        return [p for p in self._providers.values() if p.is_configured()]

    def search(self, query: str, provider_names: list[str] | None = None, limit: int = 50) -> list:
        """Search across specified (or all configured) providers."""
        from afterimage.core.models import WebResult

        providers = (
            [self._providers[n] for n in provider_names if n in self._providers]
            if provider_names
            else self.get_configured()
        )

        all_results: list[WebResult] = []
        per_provider = max(limit // len(providers), 10) if providers else 0

        for provider in providers:
            try:
                results = provider.search_by_text(query, limit=per_provider)
                all_results.extend(results)
            except Exception:
                continue

        return all_results[:limit]


# Module-level singleton
_registry: ProviderRegistry | None = None


def get_registry() -> ProviderRegistry:
    global _registry
    if _registry is None:
        _registry = ProviderRegistry()
    return _registry
