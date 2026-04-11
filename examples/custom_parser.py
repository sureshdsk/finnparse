"""Example: add a new bank parser to finn-parse."""

from finn_parse.models import (
    AccountInfo,
    Bank,
    OCRResult,
    Period,
    StatementResult,
    StatementSummary,
    Transaction,
)
from finn_parse.parsers.bank_statement import register_parser
from finn_parse.parsers.bank_statement.base import BankStatementParser


# Step 1: Add the bank to the Bank enum (in finn_parse/models.py)
# Bank.HDFC = "hdfc"  # with display_name "HDFC Bank"


# Step 2: Create the parser
@register_parser
class HDFCParser(BankStatementParser):
    bank_name = Bank.ICICI  # replace with Bank.HDFC after adding to enum

    def can_parse(self, ocr_result: OCRResult) -> bool:
        first_page = ocr_result.pages[0].text if ocr_result.pages else ocr_result.text
        return "HDFC BANK" in first_page.upper()

    def parse(self, ocr_result: OCRResult) -> StatementResult:
        # Your bank-specific parsing logic here
        text = ocr_result.text

        return StatementResult(
            account=AccountInfo(
                bank_name=Bank.ICICI,  # replace with Bank.HDFC
                account_number="...",
                holder_name="...",
            ),
            statement_period=Period(from_date="...", to_date="..."),
            transactions=[
                Transaction(
                    date="01-01-2026",
                    description="Sample transaction",
                    withdrawal=100.0,
                    balance=9900.0,
                )
            ],
            summary=StatementSummary(
                total_transactions=1,
                total_deposits=0,
                total_withdrawals=100.0,
            ),
        )


# Step 3: Import in parsers/bank_statement/__init__.py _register_defaults():
#   from finn_parse.parsers.bank_statement import hdfc as _  # noqa: F401


# --- Same pattern for credit card parsers ---

from finn_parse.models import (
    CreditCardInfo,
    CreditCardStatementResult,
    CreditCardSummary,
    CreditCardTransaction,
)
from finn_parse.parsers.credit_card import register_parser as register_cc_parser
from finn_parse.parsers.credit_card.base import CreditCardStatementParser


@register_cc_parser
class HDFCCreditCardParser(CreditCardStatementParser):
    bank_name = Bank.ICICI  # replace with Bank.HDFC

    def can_parse(self, ocr_result: OCRResult) -> bool:
        text = ocr_result.pages[0].text if ocr_result.pages else ocr_result.text
        return "HDFC" in text and "CREDIT CARD" in text.upper()

    def parse(self, ocr_result: OCRResult) -> CreditCardStatementResult:
        return CreditCardStatementResult(
            card=CreditCardInfo(
                bank_name=Bank.ICICI,  # replace with Bank.HDFC
                card_number="1234XXXXXXXX5678",
            ),
            statement_period=Period(from_date="...", to_date="..."),
            transactions=[
                CreditCardTransaction(
                    date="01/01/2026",
                    description="Amazon purchase",
                    amount=1500.0,
                    is_credit=False,
                )
            ],
            summary=CreditCardSummary(total_amount_due=1500.0),
        )

# Step 4: Import in parsers/credit_card/__init__.py _register_defaults():
#   from finn_parse.parsers.credit_card import hdfc as _  # noqa: F401
