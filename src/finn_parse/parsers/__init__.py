from __future__ import annotations

from finn_parse.models import OCRResult
from finn_parse.parsers.base import BankStatementParser

_parsers: list[type[BankStatementParser]] = []


def register_parser(parser_cls: type[BankStatementParser]) -> type[BankStatementParser]:
    """Register a bank statement parser. Can be used as a decorator."""
    _parsers.append(parser_cls)
    return parser_cls


def detect_parser(ocr_result: OCRResult) -> BankStatementParser | None:
    """Auto-detect the right parser for the given OCR output."""
    for parser_cls in _parsers:
        parser = parser_cls()
        if parser.can_parse(ocr_result):
            return parser
    return None


def get_parser(bank: str) -> BankStatementParser:
    """Get a parser by bank name (case-insensitive)."""
    bank_lower = bank.lower()
    for parser_cls in _parsers:
        if parser_cls.bank_name.lower() == bank_lower:  # type: ignore[attr-defined]
            return parser_cls()
    raise ValueError(
        f"No parser for bank '{bank}'. "
        f"Available: {[p.bank_name for p in _parsers]}"  # type: ignore[attr-defined]
    )


def _register_defaults() -> None:
    from finn_parse.parsers import icici as _  # noqa: F401
    from finn_parse.parsers import idfc as _  # noqa: F401


_register_defaults()

__all__ = ["BankStatementParser", "detect_parser", "get_parser", "register_parser"]
