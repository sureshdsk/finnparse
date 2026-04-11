from __future__ import annotations

from abc import ABC, abstractmethod

from finn_parse.models import Bank, OCRResult, StatementResult


class BankStatementParser(ABC):
    """Base class for bank statement parsers."""

    bank_name: Bank

    @abstractmethod
    def can_parse(self, ocr_result: OCRResult) -> bool:
        """Return True if this parser can handle the given document."""

    @abstractmethod
    def parse(self, ocr_result: OCRResult) -> StatementResult:
        """Parse OCR output into a structured StatementResult."""
