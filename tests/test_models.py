"""Tests for Pydantic models."""

from finn_parse.models import (
    AccountInfo,
    Bank,
    OCRResult,
    PageResult,
    Period,
    StatementResult,
    StatementSummary,
    Transaction,
)


def test_transaction_minimal():
    tx = Transaction(description="test")
    assert tx.description == "test"
    assert tx.withdrawal is None
    assert tx.deposit is None
    assert tx.balance is None


def test_transaction_full():
    tx = Transaction(
        date="01-01-2026",
        value_date="01-01-2026",
        description="UPI/STORE",
        withdrawal=100.0,
        balance=900.0,
        mode="UPI",
        reference="REF123",
    )
    assert tx.mode == "UPI"
    assert tx.withdrawal == 100.0


def test_statement_result_serialization():
    result = StatementResult(
        account=AccountInfo(bank_name=Bank.ICICI),
        statement_period=Period(from_date="2026-01-01", to_date="2026-01-31"),
        opening_balance=1000.0,
        closing_balance=900.0,
        transactions=[Transaction(description="test", withdrawal=100.0, balance=900.0)],
        summary=StatementSummary(total_transactions=1, total_deposits=0, total_withdrawals=100.0),
    )
    data = result.model_dump()
    assert data["account"]["bank_name"] == "icici"
    assert len(data["transactions"]) == 1

    json_str = result.model_dump_json()
    assert "icici" in json_str


def test_ocr_result():
    ocr = OCRResult(
        text="hello",
        pages=[PageResult(page_number=1, text="hello")],
    )
    assert ocr.raw is None
    assert ocr.pages[0].page_number == 1
