"""Tests for ICICI Bank parser."""

from finn_parse.models import OCRResult, PageResult
from finn_parse.parsers.bank_statement.icici import ICICIParser


class TestICICICanParse:
    def test_detects_icici(self, icici_ocr_result):
        assert ICICIParser().can_parse(icici_ocr_result) is True

    def test_rejects_other_bank(self):
        ocr = OCRResult(
            text="SBI statement",
            pages=[PageResult(page_number=1, text="SBI statement")],
        )
        assert ICICIParser().can_parse(ocr) is False


class TestICICIParse:
    def test_account_info(self, icici_ocr_result):
        result = ICICIParser().parse(icici_ocr_result)
        assert result.account.bank_name == "icici"
        assert result.account.customer_id == "CID9999"
        assert result.account.holder_name == "MR. JANE DOE"
        assert result.account.account_number == "1234567890"
        assert result.account.branch == "Park Street Branch"
        assert result.account.ifsc == "ICIC0001234"

    def test_statement_period(self, icici_ocr_result):
        result = ICICIParser().parse(icici_ocr_result)
        assert result.statement_period.from_date == "February 01, 2026"
        assert result.statement_period.to_date == "February 28, 2026"

    def test_balances(self, icici_ocr_result):
        result = ICICIParser().parse(icici_ocr_result)
        assert result.opening_balance == 50000.0
        assert result.closing_balance == 58300.0

    def test_transactions(self, icici_ocr_result):
        result = ICICIParser().parse(icici_ocr_result)
        assert len(result.transactions) == 4

        # B/F entry
        assert result.transactions[0].description == "B/F"
        assert result.transactions[0].balance == 50000.0

        # UPI withdrawal
        tx1 = result.transactions[1]
        assert tx1.date == "01-02-2026"
        assert tx1.withdrawal == 200.0
        assert tx1.balance == 49800.0
        assert tx1.mode == "UPI"

        # ACH deposit
        tx2 = result.transactions[2]
        assert tx2.deposit == 10000.0
        assert tx2.balance == 59800.0
        assert tx2.mode == "ACH"

        # UPI withdrawal
        tx3 = result.transactions[3]
        assert tx3.withdrawal == 1500.0
        assert tx3.balance == 58300.0

    def test_summary_excludes_bf(self, icici_ocr_result):
        result = ICICIParser().parse(icici_ocr_result)
        assert result.summary.total_transactions == 3
        assert result.summary.total_deposits == 10000.0
        assert result.summary.total_withdrawals == 1700.0
