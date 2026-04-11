"""Tests for IDFC FIRST Bank parser."""

from finn_parse.models import OCRResult, PageResult
from finn_parse.parsers.bank_statement.idfc import IDFCParser


class TestIDFCCanParse:
    def test_detects_idfc(self, idfc_ocr_result):
        parser = IDFCParser()
        assert parser.can_parse(idfc_ocr_result) is True

    def test_rejects_other_bank(self):
        ocr = OCRResult(
            text="HDFC Bank statement",
            pages=[PageResult(page_number=1, text="HDFC Bank statement")],
        )
        assert IDFCParser().can_parse(ocr) is False


class TestIDFCParse:
    def test_account_info(self, idfc_ocr_result):
        result = IDFCParser().parse(idfc_ocr_result)
        assert result.account.bank_name == "idfc"
        assert result.account.customer_id == "1234567890"
        assert result.account.account_number == "9876543210"
        assert result.account.holder_name == "Mr. John Doe"
        assert result.account.ifsc == "IDFB0080102"
        assert result.account.branch == "Nungambakkam Branch"

    def test_statement_period(self, idfc_ocr_result):
        result = IDFCParser().parse(idfc_ocr_result)
        assert result.statement_period.from_date == "01-JAN-2026"
        assert result.statement_period.to_date == "31-JAN-2026"

    def test_balances(self, idfc_ocr_result):
        result = IDFCParser().parse(idfc_ocr_result)
        assert result.opening_balance == 10000.0
        assert result.closing_balance == 14500.0

    def test_transactions(self, idfc_ocr_result):
        result = IDFCParser().parse(idfc_ocr_result)
        # opening balance + 2 real transactions
        assert len(result.transactions) == 3
        assert result.transactions[0].description == "opening balance"
        assert result.transactions[0].balance == 10000.0

        # Withdrawal: balance went from 10000 to 9500
        tx1 = result.transactions[1]
        assert tx1.date == "24 Jan 26 15:52"
        assert tx1.withdrawal == 500.0
        assert tx1.balance == 9500.0

        # Deposit: balance went from 9500 to 14500
        tx2 = result.transactions[2]
        assert tx2.deposit == 5000.0
        assert tx2.balance == 14500.0

    def test_summary(self, idfc_ocr_result):
        result = IDFCParser().parse(idfc_ocr_result)
        assert result.summary.total_transactions == 2
        assert result.summary.total_withdrawals == 500.0
        assert result.summary.total_deposits == 5000.0

    def test_no_transactions_when_no_opening_balance(self):
        ocr = OCRResult(
            text="IDFC FIRST Bank\nno transactions here",
            pages=[PageResult(page_number=1, text="IDFC FIRST Bank")],
        )
        result = IDFCParser().parse(ocr)
        assert result.transactions == []
