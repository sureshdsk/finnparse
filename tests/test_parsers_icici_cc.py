"""Tests for ICICI Credit Card parser."""

from finn_parse.models import OCRResult, PageResult
from finn_parse.parsers.credit_card.icici import ICICICreditCardParser


AMAZON_PAGE_TEXT = (
    "CREDIT CARD STATEMENT\n"
    "\n"
    "MR. SURESHKUMAR D\n"
    "8/312,A,\n"
    "2ND ST\n"
    "GANESHNAGAR, NANMANGALAM\n"
    "TAMIL NADU, CHENNAI 600117\n"
    "\n"
    "STATEMENT DATE\n"
    "March 12, 2026\n"
    "\n"
    "PAYMENT DUE DATE\n"
    "March 30, 2026\n"
    "\n"
    "STATEMENT SUMMARY\n"
    "\n"
    "Total Amount due           Previous Balance           Purchases / Charges      Cash Advances                Payments / Credits\n"
    "`13,593.37     =                `11,503.37     +   `13,659.87     +     `0.00                          -                      `11,569.87\n"
    "\n"
    "Minimum Amount due                CREDIT SUMMARY\n"
    "`930.00           Credit Limit (Including cash)    Available Credit (Including cash)      Cash Limit                           Available Cash\n"
    "`4,60,000.00               `4,46,406.63      `46,000.00                                                   `46,000.00\n"
    "\n"
    "SPENDS OVERVIEW     Date       SerNo.                 Transaction Details                               Reward                  Intl.#                       Amount (in`)\n"
    "                                                                                         Points                  amount\n"
    "\n"
    "                                            4315XXXXXXXX9005\n"
    "\n"
    "                                            12/02/2026          12866590863   ZOMATO NEW DELHI IN                                 4                                                        444.93\n"
    "\n"
    "                                            13/02/2026          12871125732   ZOMATO NEW DELHI IN                                 4                                                        433.96\n"
    "\n"
    "                                            17/02/2026          12896437016   AMAZON INDIA CYBS SI MUMBAI IN                      -2                                                     66.50 CR\n"
    "\n"
    "                                            19/02/2026          12902958132   BBPS Payment received                               0                                                  11,503.37 CR\n"
    "\n"
    "                                            05/03/2026          12988338504   CLAUDE.AI SUBSCRIPTION                              0                     118 USD                         11,149.05\n"
    "                                                                            ANTHROPIC.COM US*\n"
    "\n"
    "EARNINGS\n"
    "\n"
    "Statement period : February 13, 2026 to March 12, 2026\n"
)


PLATINUM_PAGE_TEXT = (
    "CREDIT CARD STATEMENT\n"
    "\n"
    "MR. SURESHKUMAR D\n"
    "8/312,A,\n"
    "2ND ST\n"
    "GANESHNAGAR, NANMANGALAM\n"
    "TAMIL NADU, CHENNAI 600117\n"
    "\n"
    "STATEMENT DATE\n"
    "March 23, 2026\n"
    "\n"
    "PAYMENT DUE DATE\n"
    "April 10, 2026\n"
    "\n"
    "STATEMENT SUMMARY\n"
    "\n"
    "Total Amount due           Previous Balance           Purchases / Charges      Cash Advances               Payments / Credits\n"
    "`2,886.00      =                  `299.09        + `2,886.00     +      `0.00                           -      `299.09\n"
    "\n"
    "Minimum Amount due                 CREDIT SUMMARY\n"
    "`150.00           Credit Limit (Including cash) Available Credit (Including cash)      Cash Limit      Available Cash\n"
    "`1,62,000.00              `1,59,114.00      `16,200.00                         `16,200.00\n"
    "\n"
    "SPENDS OVERVIEW       Date           SerNo.           Transaction Details                                Reward  Intl.#                            Amount (in`)\n"
    "                                                                                                       Points  amount\n"
    "\n"
    "                                  4375XXXXXXXX3003\n"
    "\n"
    "                                  25/02/2026  12939022366         BBPS Payment received                                0                                          299.09 CR\n"
    "\n"
    "                                  27/02/2026  12952980117         AMAZON PAY INDIA PRIVATET Bengaluru IN               0                                           2,886.00\n"
    "\n"
    "EARNINGS\n"
    "\n"
    "Statement period : February 24, 2026 to March 23, 2026\n"
)


class TestICICICreditCardCanParse:
    def test_detects_credit_card(self):
        ocr = OCRResult(
            text=AMAZON_PAGE_TEXT,
            pages=[PageResult(page_number=1, text=AMAZON_PAGE_TEXT)],
        )
        assert ICICICreditCardParser().can_parse(ocr) is True

    def test_rejects_bank_statement(self):
        ocr = OCRResult(
            text="ICICI Bank\nSavings A/c 12345",
            pages=[PageResult(page_number=1, text="ICICI Bank\nSavings A/c 12345")],
        )
        assert ICICICreditCardParser().can_parse(ocr) is False


class TestICICICreditCardAmazonParse:
    @classmethod
    def setup_class(cls):
        ocr = OCRResult(
            text=AMAZON_PAGE_TEXT,
            pages=[PageResult(page_number=1, text=AMAZON_PAGE_TEXT)],
        )
        cls.result = ICICICreditCardParser().parse(ocr)

    def test_card_info(self):
        assert self.result.card.bank_name == "ICICI Bank"
        assert self.result.card.card_number == "4315XXXXXXXX9005"
        assert self.result.card.holder_name == "MR. SURESHKUMAR D"

    def test_statement_dates(self):
        assert self.result.statement_date == "March 12, 2026"
        assert self.result.payment_due_date == "March 30, 2026"

    def test_statement_period(self):
        assert self.result.statement_period.from_date == "February 13, 2026"
        assert self.result.statement_period.to_date == "March 12, 2026"

    def test_summary(self):
        s = self.result.summary
        assert s.total_amount_due == 13593.37
        assert s.minimum_amount_due == 930.0
        assert s.previous_balance == 11503.37
        assert s.purchases_charges == 13659.87
        assert s.cash_advances == 0.0
        assert s.payments_credits == 11569.87
        assert s.credit_limit == 460000.0
        assert s.available_credit == 446406.63
        assert s.cash_limit == 46000.0
        assert s.available_cash == 46000.0

    def test_transaction_count(self):
        assert len(self.result.transactions) == 5

    def test_debit_transaction(self):
        tx = self.result.transactions[0]
        assert tx.date == "12/02/2026"
        assert tx.serial_number == "12866590863"
        assert tx.description == "ZOMATO NEW DELHI IN"
        assert tx.reward_points == 4
        assert tx.amount == 444.93
        assert tx.is_credit is False

    def test_credit_transaction(self):
        tx = self.result.transactions[2]
        assert tx.date == "17/02/2026"
        assert tx.description == "AMAZON INDIA CYBS SI MUMBAI IN"
        assert tx.reward_points == -2
        assert tx.amount == 66.50
        assert tx.is_credit is True

    def test_payment_transaction(self):
        tx = self.result.transactions[3]
        assert tx.date == "19/02/2026"
        assert "BBPS Payment received" in tx.description
        assert tx.amount == 11503.37
        assert tx.is_credit is True

    def test_international_transaction(self):
        tx = self.result.transactions[4]
        assert tx.date == "05/03/2026"
        assert "CLAUDE.AI SUBSCRIPTION" in tx.description
        assert "ANTHROPIC.COM US*" in tx.description
        assert tx.intl_amount == "118 USD"
        assert tx.amount == 11149.05
        assert tx.is_credit is False


class TestICICICreditCardPlatinumParse:
    @classmethod
    def setup_class(cls):
        ocr = OCRResult(
            text=PLATINUM_PAGE_TEXT,
            pages=[PageResult(page_number=1, text=PLATINUM_PAGE_TEXT)],
        )
        cls.result = ICICICreditCardParser().parse(ocr)

    def test_card_info(self):
        assert self.result.card.card_number == "4375XXXXXXXX3003"

    def test_statement_dates(self):
        assert self.result.statement_date == "March 23, 2026"
        assert self.result.payment_due_date == "April 10, 2026"

    def test_summary(self):
        s = self.result.summary
        assert s.total_amount_due == 2886.0
        assert s.minimum_amount_due == 150.0
        assert s.previous_balance == 299.09
        assert s.purchases_charges == 2886.0
        assert s.credit_limit == 162000.0

    def test_transactions(self):
        assert len(self.result.transactions) == 2
        assert self.result.transactions[0].is_credit is True
        assert self.result.transactions[0].amount == 299.09
        assert self.result.transactions[1].is_credit is False
        assert self.result.transactions[1].amount == 2886.0
