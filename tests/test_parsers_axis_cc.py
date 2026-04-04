"""Tests for Axis Credit Card parser."""

from finn_parse.models import OCRResult, PageResult
from finn_parse.parsers.credit_card.axis import AxisCreditCardParser


AXIS_PAGE_TEXT = (
    "Flipkart Axis Bank Credit Card Statement\n"
    "\n"
    "\n"
    "SURESH KUMAR\n"
    "8/312A 2ND STREET,GANESH NAGAR,,\n"
    "NANMANGALAM,KOVILAMBAKKAM,\n"
    "CHENNAI 600129\n"
    "\n"
    "\n"
    "\n"
    "\n"
    "\n"
    "\n"
    "\n"
    "\n"
    "\n"
    "                                 PAYMENT SUMMARY\n"
    "Total Payment Due       Minimum Payment Due                      Statement Period       Payment Due Date  Statement Generation Date\n"
    "2,504.04     Dr              100.00       Dr                 12/01/2026 - 10/02/2026       02/03/2026                     10/02/2026\n"
    "Credit Card Number           Credit Limit                     Available Credit Limit  Available Cash Limit  For hassle free payments register for\n"
    "533467******8858                   58,000.00                        55,495.96              17,400.00          Auto-Debit facility on 18605005555\n"
    "Previous Balance - Payments - Credits + Purchase + Cash Advance + Other Debit&Charges =Total Payment Due    Making only the minimum payment every\n"
    "904.00 Dr           904.00   9.00     2,513.04               0.00       0.00      2,504.04     Dr month would result in the repayment stretching\n"
    "                                                                                                     over years with consequent interest payment\n"
    "                                                             Account Summary\n"
    "DATE                         TRANSACTION DETAILS                       MERCHANT CATEGORY     AMOUNT (Rs.)   CASHBACK EARNED\n"
    " Card No:           533467******8858                               Name                     SURESH KUMAR\n"
    "14/01/2026   PYU*FLIPKART,BENGALURU                                DEPT STORES                   758.00 Dr                              37.00 Cr\n"
    "16/01/2026   ORBGEN TECHNOLOGIES,GURGAON                           ENTERTAINMENT                 311.04 Dr                               3.00 Cr\n"
    "18/01/2026   PYU*INSTAMART GROCERY,BANGALORE                       DEPT STORES                   842.00 Dr                               8.00 Cr\n"
    "22/01/2026   FLIPKART PAYMENTS,BANGALORE                           MISC STORE                    602.00 Dr                              30.00 Cr\n"
    "24/01/2026   BBPS PAYMENT RECEIVED - DP016024095834HUCE4H                                        904.00 Cr                               0.00 Dr\n"
    "05/02/2026   CASHBACK CREDIT JAN26-POS:9                                                           9.00 Cr                               0.00 Dr\n"
    "                                                  **** End of Statement ****\n"
    "\n"
    "\n"
    "\n"
    "                                                                              CASHBACK DETAILS\n"
    " Cashback Earned                                                                                                                                   Cashback Credited\n"
    "      78.00                                                                                                                                        9.00\n"
    "IMPORTANT MESSAGE\n"
)


class TestAxisCreditCardCanParse:
    def test_detects_axis_credit_card(self):
        ocr = OCRResult(
            text=AXIS_PAGE_TEXT,
            pages=[PageResult(page_number=1, text=AXIS_PAGE_TEXT)],
        )
        assert AxisCreditCardParser().can_parse(ocr) is True

    def test_rejects_bank_statement(self):
        ocr = OCRResult(
            text="ICICI Bank\nSavings A/c 12345",
            pages=[PageResult(page_number=1, text="ICICI Bank\nSavings A/c 12345")],
        )
        assert AxisCreditCardParser().can_parse(ocr) is False

    def test_rejects_icici_credit_card(self):
        ocr = OCRResult(
            text="CREDIT CARD STATEMENT\nICICI Bank",
            pages=[PageResult(page_number=1, text="CREDIT CARD STATEMENT\nICICI Bank")],
        )
        assert AxisCreditCardParser().can_parse(ocr) is False


class TestAxisCreditCardParse:
    @classmethod
    def setup_class(cls):
        ocr = OCRResult(
            text=AXIS_PAGE_TEXT,
            pages=[PageResult(page_number=1, text=AXIS_PAGE_TEXT)],
        )
        cls.result = AxisCreditCardParser().parse(ocr)

    def test_card_info(self):
        assert self.result.card.bank_name == "Axis Bank"
        assert self.result.card.card_number == "533467******8858"
        assert self.result.card.holder_name == "SURESH KUMAR"

    def test_statement_dates(self):
        assert self.result.statement_date == "10/02/2026"
        assert self.result.payment_due_date == "02/03/2026"

    def test_statement_period(self):
        assert self.result.statement_period.from_date == "12/01/2026"
        assert self.result.statement_period.to_date == "10/02/2026"

    def test_summary(self):
        s = self.result.summary
        assert s.total_amount_due == 2504.04
        assert s.minimum_amount_due == 100.00
        assert s.previous_balance == 904.00
        assert s.purchases_charges == 2513.04
        assert s.cash_advances == 0.00
        assert s.payments_credits == 904.00
        assert s.credit_limit == 58000.00
        assert s.available_credit == 55495.96
        assert s.cash_limit == 17400.00

    def test_transaction_count(self):
        assert len(self.result.transactions) == 6

    def test_debit_transaction(self):
        tx = self.result.transactions[0]
        assert tx.date == "14/01/2026"
        assert tx.description == "PYU*FLIPKART,BENGALURU"
        assert tx.amount == 758.00
        assert tx.is_credit is False

    def test_second_debit_transaction(self):
        tx = self.result.transactions[1]
        assert tx.date == "16/01/2026"
        assert tx.description == "ORBGEN TECHNOLOGIES,GURGAON"
        assert tx.amount == 311.04
        assert tx.is_credit is False

    def test_third_debit_transaction(self):
        tx = self.result.transactions[2]
        assert tx.date == "18/01/2026"
        assert tx.description == "PYU*INSTAMART GROCERY,BANGALORE"
        assert tx.amount == 842.00
        assert tx.is_credit is False

    def test_fourth_debit_transaction(self):
        tx = self.result.transactions[3]
        assert tx.date == "22/01/2026"
        assert tx.description == "FLIPKART PAYMENTS,BANGALORE"
        assert tx.amount == 602.00
        assert tx.is_credit is False

    def test_credit_payment_transaction(self):
        tx = self.result.transactions[4]
        assert tx.date == "24/01/2026"
        assert "BBPS PAYMENT RECEIVED" in tx.description
        assert tx.amount == 904.00
        assert tx.is_credit is True

    def test_cashback_credit_transaction(self):
        tx = self.result.transactions[5]
        assert tx.date == "05/02/2026"
        assert "CASHBACK CREDIT" in tx.description
        assert tx.amount == 9.00
        assert tx.is_credit is True

    def test_currency(self):
        assert self.result.currency == "INR"
