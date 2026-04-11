from __future__ import annotations

from enum import Enum
from pathlib import Path

from pydantic import BaseModel


class Bank(str, Enum):
    """Supported banks."""

    ICICI = "icici"
    IDFC = "idfc"
    AXIS = "axis"

    @property
    def display_name(self) -> str:
        return _DISPLAY_NAMES[self]


_DISPLAY_NAMES: dict[Bank, str] = {
    Bank.ICICI: "ICICI Bank",
    Bank.IDFC: "IDFC FIRST Bank",
    Bank.AXIS: "Axis Bank",
}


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
    bank_name: Bank
    account_number: str | None = None
    account_type: str | None = None
    holder_name: str | None = None
    ifsc: str | None = None
    branch: str | None = None
    customer_id: str | None = None


class StatementResult(BaseModel):
    """Parsed bank statement."""

    account: AccountInfo
    statement_period: Period
    opening_balance: float | None = None
    closing_balance: float | None = None
    currency: str = "INR"
    transactions: list[Transaction]
    summary: StatementSummary


class CreditCardTransaction(BaseModel):
    date: str | None = None
    serial_number: str | None = None
    description: str
    reward_points: int | None = None
    intl_amount: str | None = None
    amount: float
    is_credit: bool


class CreditCardInfo(BaseModel):
    bank_name: Bank
    card_number: str | None = None
    card_type: str | None = None
    holder_name: str | None = None


class CreditCardSummary(BaseModel):
    total_amount_due: float | None = None
    minimum_amount_due: float | None = None
    previous_balance: float | None = None
    purchases_charges: float | None = None
    cash_advances: float | None = None
    payments_credits: float | None = None
    credit_limit: float | None = None
    available_credit: float | None = None
    cash_limit: float | None = None
    available_cash: float | None = None


class CreditCardStatementResult(BaseModel):
    """Parsed credit card statement."""

    card: CreditCardInfo
    statement_period: Period
    statement_date: str | None = None
    payment_due_date: str | None = None
    currency: str = "INR"
    transactions: list[CreditCardTransaction]
    summary: CreditCardSummary
