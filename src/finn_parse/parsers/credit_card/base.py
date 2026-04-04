from __future__ import annotations

from abc import ABC, abstractmethod

from finn_parse.models import CreditCardStatementResult, OCRResult


class CreditCardStatementParser(ABC):
    """Base class for credit card statement parsers."""

    @abstractmethod
    def can_parse(self, ocr_result: OCRResult) -> bool:
        """Return True if this parser can handle the given document."""

    @abstractmethod
    def parse(self, ocr_result: OCRResult) -> CreditCardStatementResult:
        """Parse OCR output into a structured CreditCardStatementResult."""
