"""Tests for parser registry and detection."""

from finn_parse.models import OCRResult, PageResult
from finn_parse.parsers.bank_statement import detect_parser, get_parser, register_parser
from finn_parse.parsers.bank_statement.base import BankStatementParser

import pytest


def test_detect_parser_idfc(idfc_ocr_result):
    parser = detect_parser(idfc_ocr_result)
    assert parser is not None
    assert parser.bank_name == "idfc"


def test_detect_parser_icici(icici_ocr_result):
    parser = detect_parser(icici_ocr_result)
    assert parser is not None
    assert parser.bank_name == "icici"


def test_detect_parser_returns_none_for_unknown():
    ocr = OCRResult(
        text="random text",
        pages=[PageResult(page_number=1, text="random text")],
    )
    assert detect_parser(ocr) is None


def test_get_parser_by_name():
    parser = get_parser("idfc")
    assert parser.bank_name == "idfc"

    parser = get_parser("icici")
    assert parser.bank_name == "icici"


def test_get_parser_unknown_raises():
    with pytest.raises(ValueError, match="No parser for bank"):
        get_parser("nonexistent_bank")
