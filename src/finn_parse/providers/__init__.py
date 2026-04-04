from __future__ import annotations

from typing import TYPE_CHECKING

from finn_parse.providers.base import OCRProvider

if TYPE_CHECKING:
    pass

_providers: dict[str, type[OCRProvider]] = {}


def register_provider(name: str, provider_cls: type[OCRProvider]) -> None:
    """Register an OCR provider by name."""
    _providers[name] = provider_cls


def get_provider(name: str) -> OCRProvider:
    """Get an instantiated OCR provider by name."""
    if name not in _providers:
        raise ValueError(
            f"Unknown provider '{name}'. "
            f"Available: {list(_providers.keys())}"
        )
    return _providers[name]()


def _register_defaults() -> None:
    from finn_parse.providers.liteparse import LiteParseProvider

    register_provider("liteparse", LiteParseProvider)


_register_defaults()

__all__ = ["OCRProvider", "get_provider", "register_provider"]
