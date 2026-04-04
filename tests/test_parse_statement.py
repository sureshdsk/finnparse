"""Tests for the top-level parse_statement function."""

from __future__ import annotations

from pathlib import Path
from unittest.mock import patch

import pytest

from finn_parse import parse_statement
from finn_parse.models import OCRResult, PageResult
from finn_parse.providers import register_provider
from finn_parse.providers.base import OCRProvider


class StubProvider(OCRProvider):
    """Provider that returns pre-configured OCR output."""

    def __init__(self):
        self._result: OCRResult | None = None

    def set_result(self, result: OCRResult):
        self._result = result

    def extract(self, file_path=None, file_bytes=None, password=None):
        if self._result:
            return self._result
        raise RuntimeError("No result configured")


@pytest.fixture
def stub_provider():
    provider = StubProvider()
    register_provider("stub", type(provider))
    return provider


def _make_idfc_ocr() -> OCRResult:
    text = (
        "IDFC FIRST Bank\n"
        "CUSTOMER ID : 111\n"
        "Mr. Test User\n"
        "A/C : 222\n"
        "IFSC TEST0001\n"
        "ACCOUNT BRANCH Test Branch\n"
        "STATEMENT PERIOD : 01-JAN-2026 to 31-JAN-2026\n"
        "opening balance 1,000.00 CR\n"
        "   1 Jan 26 10:00 1 Jan 26 PURCHASE 200.00 800.00\n"
        "REGISTERED OFFICE\n"
    )
    return OCRResult(
        text=text,
        pages=[PageResult(page_number=1, text=text)],
        raw={"pages": [{"text": text}]},
    )


def test_parse_statement_with_bank_param():
    """parse_statement with explicit bank= skips auto-detection."""
    ocr_result = _make_idfc_ocr()

    with patch("finn_parse.get_provider") as mock_get:
        mock_provider = StubProvider()
        mock_provider._result = ocr_result
        mock_get.return_value = mock_provider

        result = parse_statement(file_path="dummy.pdf", provider="stub", bank="idfc")
        assert result.account.bank_name == "IDFC FIRST Bank"
        assert result.summary.total_transactions == 1


def test_parse_statement_auto_detect():
    """parse_statement without bank= auto-detects from OCR output."""
    ocr_result = _make_idfc_ocr()

    with patch("finn_parse.get_provider") as mock_get:
        mock_provider = StubProvider()
        mock_provider._result = ocr_result
        mock_get.return_value = mock_provider

        result = parse_statement(file_path="dummy.pdf", provider="stub")
        assert result.account.bank_name == "IDFC FIRST Bank"


def test_parse_statement_unknown_bank_raises():
    """parse_statement raises ValueError when bank can't be detected."""
    ocr_result = OCRResult(
        text="Unknown Bank Statement",
        pages=[PageResult(page_number=1, text="Unknown Bank Statement")],
    )

    with patch("finn_parse.get_provider") as mock_get:
        mock_provider = StubProvider()
        mock_provider._result = ocr_result
        mock_get.return_value = mock_provider

        with pytest.raises(ValueError, match="Could not auto-detect bank"):
            parse_statement(file_path="dummy.pdf", provider="stub")
