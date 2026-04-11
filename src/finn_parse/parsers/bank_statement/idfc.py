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
class IDFCParser(BankStatementParser):
    bank_name = Bank.IDFC

    def can_parse(self, ocr_result: OCRResult) -> bool:
        first_page = ocr_result.pages[0].text if ocr_result.pages else ocr_result.text
        return "IDFC FIRST" in first_page

    def parse(self, ocr_result: OCRResult) -> StatementResult:
        text = ocr_result.text
        raw = ocr_result.raw or {}

        customer_id = self._re_search(r"CUSTOMER ID\s*:\s*(\d+)", text)
        period_match = re.search(
            r"STATEMENT PERIOD\s*:\s*([\w-]+)\s+to\s+([\w-]+)", text
        )
        period = Period(
            from_date=period_match.group(1) if period_match else None,
            to_date=period_match.group(2) if period_match else None,
        )

        ac_match = re.search(r"A/C\s*:\s*(\d+)", text)
        account_no = ac_match.group(1) if ac_match else None

        name_match = re.search(r"(Mr\.|Ms\.|Mrs\.)\s*(\S+(?:\s+\S+)?)", text)
        customer_name = name_match.group(0).strip() if name_match else None

        ifsc = self._re_search(r"IFSC\s+(\S+)", text)
        branch_match = re.search(r"ACCOUNT BRANCH\s+(.+?)(?:\n|$)", text)
        branch = branch_match.group(1).strip() if branch_match else None

        ob_match = re.search(r"opening balance\s+([\d,]+\.\d{2})\s*CR", text)
        ob = _parse_amount(ob_match.group(1)) if ob_match else None

        transactions = self._extract_transactions(text, ob)
        cb = transactions[-1].balance if transactions else ob

        real = [t for t in transactions if t.description != "opening balance"]
        summary = StatementSummary(
            total_transactions=len(real),
            total_withdrawals=round(sum(t.withdrawal or 0 for t in real), 2),
            total_deposits=round(sum(t.deposit or 0 for t in real), 2),
        )

        return StatementResult(
            account=AccountInfo(
                bank_name=Bank.IDFC,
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

    def _re_search(self, pattern: str, text: str) -> str | None:
        m = re.search(pattern, text)
        return m.group(1).strip() if m else None

    def _extract_transactions(
        self, text: str, ob: float | None
    ) -> list[Transaction]:
        lines = text.split("\n")
        tx_start = None
        for i, line in enumerate(lines):
            if "opening balance" in line.lower():
                tx_start = i
                break
        if tx_start is None:
            return []

        transactions: list[Transaction] = [
            Transaction(description="opening balance", balance=ob)
        ]

        pending_prefix: list[str] = []
        date_re = re.compile(
            r"\s+(\d{1,2}\s+\w{3}\s+\d{2})\s+(\d{2}:\d{2})\s+(\d{1,2}\s+\w{3}\s+\d{2})\s+(.*)"
        )

        for line in lines[tx_start + 1 :]:
            stripped = line.strip()
            if "REGISTERED OFFICE" in stripped:
                break
            if re.search(r"Page \d+ of \d+", stripped):
                break

            m = date_re.match(line)
            if m:
                date_str = f"{m.group(1)} {m.group(2)}"
                value_date = m.group(3)
                rest = m.group(4).strip()

                desc_parts = " ".join(pending_prefix).strip()
                pending_prefix = []

                amounts = re.findall(r"([\d,]+\.\d{2})", rest)
                withdrawal = None
                deposit = None
                balance = None

                if len(amounts) == 2:
                    first_amt = _parse_amount(amounts[0])
                    balance = _parse_amount(amounts[1])
                    prev_bal = transactions[-1].balance if transactions else 0
                    if prev_bal is not None and balance < prev_bal:
                        withdrawal = first_amt
                    else:
                        deposit = first_amt
                elif len(amounts) == 1:
                    balance = _parse_amount(amounts[0])

                if len(amounts) >= 1:
                    desc_on_line = rest[: rest.find(amounts[0])].strip()
                else:
                    desc_on_line = rest

                full_desc = (
                    (desc_parts + " " + desc_on_line).strip()
                    if desc_parts
                    else desc_on_line
                )

                transactions.append(
                    Transaction(
                        date=date_str,
                        value_date=value_date,
                        description=full_desc,
                        withdrawal=withdrawal,
                        deposit=deposit,
                        balance=balance,
                    )
                )
            elif stripped:
                pending_prefix.append(stripped)

        return transactions
