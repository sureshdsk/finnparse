from __future__ import annotations

from pathlib import Path

from pydantic import BaseModel


class ParseRequest(BaseModel):
    """Input for parsing a statement."""

    file_path: Path | None = None
    file_bytes: bytes | None = None
    password: str | None = None
    provider: str = "liteparse"


class PageResult(BaseModel):
    """OCR result for a single page."""

    page_number: int
    text: str


class OCRResult(BaseModel):
    """Output from an OCR provider."""

    text: str
    pages: list[PageResult]
    raw: dict | None = None  # provider-specific raw data


class Period(BaseModel):
    from_date: str | None = None
    to_date: str | None = None


class Transaction(BaseModel):
    date: str | None = None
    value_date: str | None = None
    description: str
    withdrawal: float | None = None
    deposit: float | None = None
    balance: float | None = None
    mode: str | None = None
    reference: str | None = None


class StatementSummary(BaseModel):
    total_transactions: int
    total_deposits: float
    total_withdrawals: float


class AccountInfo(BaseModel):
    bank_name: str
    account_number: str | None = None
    account_type: str | None = None
    holder_name: str | None = None
    ifsc: str | None = None
    branch: str | None = None
    customer_id: str | None = None


class StatementResult(BaseModel):
    """Parsed bank/credit card statement."""

    account: AccountInfo
    statement_period: Period
    opening_balance: float | None = None
    closing_balance: float | None = None
    currency: str = "INR"
    transactions: list[Transaction]
    summary: StatementSummary
