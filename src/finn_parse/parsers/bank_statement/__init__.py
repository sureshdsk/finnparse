from __future__ import annotations

from finn_parse.models import Bank, OCRResult
from finn_parse.parsers.bank_statement.base import BankStatementParser

_parsers: list[type[BankStatementParser]] = []


def register_parser(
    parser_cls: type[BankStatementParser],
) -> type[BankStatementParser]:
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


def get_parser(bank: str | Bank) -> BankStatementParser:
    """Get a parser by bank name (case-insensitive str or Bank enum)."""
    try:
        key = Bank(bank.lower()) if isinstance(bank, str) else bank
    except ValueError:
        raise ValueError(
            f"No parser for bank '{bank}'. "
            f"Available: {[p.bank_name.value for p in _parsers]}"
        ) from None
    for parser_cls in _parsers:
        if parser_cls.bank_name == key:
            return parser_cls()
    raise ValueError(
        f"No parser for bank '{bank}'. "
        f"Available: {[p.bank_name.value for p in _parsers]}"
    )


def _register_defaults() -> None:
    from finn_parse.parsers.bank_statement import icici as _  # noqa: F401
    from finn_parse.parsers.bank_statement import idfc as _  # noqa: F401


_register_defaults()

__all__ = [
    "BankStatementParser",
    "detect_parser",
    "get_parser",
    "register_parser",
]
