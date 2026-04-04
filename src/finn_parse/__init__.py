"""finn-parse: Parse bank and credit card statements into structured data."""

from __future__ import annotations

from pathlib import Path

from finn_parse.models import StatementResult
from finn_parse.parsers import detect_parser, get_parser
from finn_parse.providers import get_provider


def parse_statement(
    file_path: str | Path | None = None,
    file_bytes: bytes | None = None,
    password: str | None = None,
    provider: str = "liteparse",
    bank: str | None = None,
) -> StatementResult:
    """Parse a bank statement PDF into structured data.

    Args:
        file_path: Path to the PDF file.
        file_bytes: Raw PDF bytes (alternative to file_path).
        password: PDF password if encrypted.
        provider: OCR provider name (default: "liteparse").
        bank: Force a specific bank parser (e.g. "idfc", "icici").
              If None, auto-detects the bank.

    Returns:
        StatementResult with account info, transactions, and summary.

    Raises:
        ValueError: If the bank cannot be detected or no parser matches.
    """
    ocr = get_provider(provider)
    ocr_result = ocr.extract(
        file_path=Path(file_path) if file_path else None,
        file_bytes=file_bytes,
        password=password,
    )

    if bank:
        parser = get_parser(bank)
    else:
        parser = detect_parser(ocr_result)
        if parser is None:
            raise ValueError(
                "Could not auto-detect bank. "
                "Pass bank='idfc' or bank='icici' explicitly."
            )

    return parser.parse(ocr_result)


__all__ = ["parse_statement", "StatementResult"]
