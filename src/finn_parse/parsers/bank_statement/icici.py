from __future__ import annotations

import re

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


def _parse_amount(s: str) -> float:
    return float(s.replace(",", "").strip())


@register_parser
class ICICIParser(BankStatementParser):
    bank_name = Bank.ICICI

    def can_parse(self, ocr_result: OCRResult) -> bool:
        first_page = ocr_result.pages[0].text if ocr_result.pages else ocr_result.text
        return "ICICI" in first_page

    def parse(self, ocr_result: OCRResult) -> StatementResult:
        text = ocr_result.text
        raw = ocr_result.raw or {}
        pages = raw.get("pages", [])

        customer_id = self._re_search(pages, r"Customer ID\s*:\s*(\S+)")
        customer_name = self._re_search(pages, r"ACCOUNT HOLDERS\s*:\s*(.+)")
        account_no = self._re_search(pages, r"Savings A/c\s+(\S+)")
        branch_m = self._search_text(pages, r"Your Base Branch\s*:\s*(.+?)(?:,|\n)")
        branch = branch_m.strip() if branch_m else None
        ifsc = self._re_search(pages, r"IFS\s*CODE\s+(\S+)")

        period = Period()
        for page in pages:
            m = re.search(
                r"for the period\s+(.+?\d{4})\s*-\s*(.+?\d{4})", page["text"]
            )
            if m:
                period = Period(
                    from_date=m.group(1).strip().rstrip(","),
                    to_date=m.group(2).strip(),
                )
                break

        transactions = self._extract_transactions(text)
        ob = transactions[0].balance if transactions else None
        cb = transactions[-1].balance if transactions else None

        real = [t for t in transactions if t.description != "B/F"]
        summary = StatementSummary(
            total_transactions=len(real),
            total_deposits=round(sum(t.deposit or 0 for t in real), 2),
            total_withdrawals=round(sum(t.withdrawal or 0 for t in real), 2),
        )

        return StatementResult(
            account=AccountInfo(
                bank_name=Bank.ICICI,
                customer_id=customer_id,
                holder_name=customer_name,
                account_number=account_no,
                account_type="Savings",
                ifsc=ifsc,
                branch=branch,
            ),
            statement_period=period,
            opening_balance=ob,
            closing_balance=cb,
            currency="INR",
            transactions=transactions,
            summary=summary,
        )

    def _re_search(self, pages: list[dict], pattern: str) -> str | None:
        for page in pages:
            m = re.search(pattern, page["text"])
            if m:
                return m.group(1).strip()
        return None

    def _search_text(self, pages: list[dict], pattern: str) -> str | None:
        for page in pages:
            m = re.search(pattern, page["text"])
            if m:
                return m.group(1)
        return None

    def _extract_transactions(self, full_text: str) -> list[Transaction]:
        lines = full_text.split("\n")
        tx_lines: list[str] = []
        in_tx = False
        for line in lines:
            if re.search(r"DATE\s+MODE\s+PARTICULARS", line):
                in_tx = True
                continue
            if not in_tx:
                continue
            if re.search(r"Page \d+ of \d+", line):
                continue
            if re.search(r"Account Related|Legends|Card blocking|Sincerely", line):
                break
            if re.search(r"Total:", line):
                continue
            if not line.strip():
                continue
            tx_lines.append(line)

        date_line_re = re.compile(r"^\s*(\d{2}-\d{2}-\d{4})\s+(.*)")
        transactions: list[Transaction] = []

        for line in tx_lines:
            m = date_line_re.match(line)
            if m:
                date = m.group(1)
                rest = m.group(2).strip()

                amounts = re.findall(r"([\d,]+\.\d{2})", rest)
                withdrawal = None
                deposit = None
                balance = None

                if len(amounts) >= 2:
                    first_amt = _parse_amount(amounts[-2])
                    balance = _parse_amount(amounts[-1])
                    prev_bal = transactions[-1].balance if transactions else 0
                    if prev_bal is not None and balance < prev_bal:
                        withdrawal = first_amt
                    else:
                        deposit = first_amt
                    idx = rest.find(amounts[-2])
                    desc_on_line = rest[:idx].strip()
                elif len(amounts) == 1:
                    balance = _parse_amount(amounts[0])
                    idx = rest.find(amounts[0])
                    desc_on_line = rest[:idx].strip()
                else:
                    desc_on_line = rest

                mode = None
                if desc_on_line.startswith("UPI/"):
                    mode = "UPI"
                elif desc_on_line.startswith("ACH/"):
                    mode = "ACH"
                elif desc_on_line.startswith("CMS/"):
                    mode = "CMS"

                transactions.append(
                    Transaction(
                        date=date,
                        description=desc_on_line,
                        withdrawal=withdrawal,
                        deposit=deposit,
                        balance=balance,
                        mode=mode,
                    )
                )
            else:
                desc = line.strip()
                if desc and transactions:
                    transactions[-1].description = (
                        transactions[-1].description + " " + desc
                    ).strip()

        return transactions
