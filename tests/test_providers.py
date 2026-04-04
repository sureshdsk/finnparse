"""Tests for OCR provider registry and custom providers."""

from __future__ import annotations

from pathlib import Path

import pytest

from finn_parse.models import OCRResult, PageResult
from finn_parse.providers import OCRProvider, get_provider, register_provider


class FakeProvider(OCRProvider):
    def extract(self, file_path=None, file_bytes=None, password=None):
        return OCRResult(
            text="fake text",
            pages=[PageResult(page_number=1, text="fake text")],
        )


def test_register_and_get_custom_provider():
    register_provider("fake", FakeProvider)
    provider = get_provider("fake")
    assert isinstance(provider, FakeProvider)
    result = provider.extract(file_path=Path("/dummy.pdf"))
    assert result.text == "fake text"


def test_get_unknown_provider():
    with pytest.raises(ValueError, match="Unknown provider"):
        get_provider("nonexistent_provider_xyz")


def test_liteparse_provider_registered():
    provider = get_provider("liteparse")
    assert provider is not None
