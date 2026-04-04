from __future__ import annotations

from pathlib import Path

from finn_parse.models import OCRResult, PageResult
from finn_parse.providers.base import OCRProvider


class LiteParseProvider(OCRProvider):
    """OCR provider using LlamaParse's LiteParse library."""

    def extract(
        self,
        file_path: Path | None = None,
        file_bytes: bytes | None = None,
        password: str | None = None,
    ) -> OCRResult:
        from liteparse import LiteParse

        lp = LiteParse()

        kwargs: dict = {"ocr_enabled": False}
        if password:
            kwargs["password"] = password

        if file_path is not None:
            result = lp.parse(str(file_path), **kwargs)
        elif file_bytes is not None:
            result = lp.parse(file_bytes, **kwargs)
        else:
            raise ValueError("Provide either file_path or file_bytes")

        pages = [
            PageResult(page_number=i + 1, text=page["text"])
            for i, page in enumerate(result.json.get("pages", []))
        ]

        return OCRResult(text=result.text, pages=pages, raw=result.json)
