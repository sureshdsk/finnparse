from __future__ import annotations

from abc import ABC, abstractmethod
from pathlib import Path

from finn_parse.models import OCRResult


class OCRProvider(ABC):
    """Base class for OCR/text extraction providers."""

    @abstractmethod
    def extract(
        self,
        file_path: Path | None = None,
        file_bytes: bytes | None = None,
        password: str | None = None,
    ) -> OCRResult:
        """Extract text from a document.

        Provide either file_path or file_bytes, not both.
        """
