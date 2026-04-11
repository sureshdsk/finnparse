from __future__ import annotations

import re

from finn_parse.models import (
    Bank,
    CreditCardInfo,
    CreditCardStatementResult,
    CreditCardSummary,
    CreditCardTransaction,
    OCRResult,
    Period,
)
from finn_parse.parsers.credit_card import register_parser
from finn_parse.parsers.credit_card.base import CreditCardStatementParser


def _parse_amount(s: str) -> float:
    return float(s.replace(",", "").strip())


def _find_value_below_header(
    header_line: str, label: str, lines: list[str], idx: int
) -> str | None:
    header = lines[idx] if idx < len(lines) else ""
    pos = header.find(label)
    if pos == -1:
        return None
    label_end = pos + len(label)
    if idx + 1 >= len(lines):
        return None
    data_line = lines[idx + 1]
    remaining = header[label_end:]
    span = len(remaining) + len(remaining.lstrip())
    chunk = data_line[pos : pos + span].strip() if span > 0 else data_line[pos:].strip()
    return chunk if chunk else None


@register_parser
class AxisCreditCardParser(CreditCardStatementParser):
    bank_name = Bank.AXIS

    def can_parse(self, ocr_result: OCRResult) -> bool:
        text = ocr_result.pages[0].text if ocr_result.pages else ocr_result.text
        return "Axis Bank" in text and "Credit Card Statement" in text

    def parse(self, ocr_result: OCRResult) -> CreditCardStatementResult:
        text = ocr_result.text

        holder_name = self._extract_holder_name(text)
        card_number = self._extract_card_number(text)
        statement_date = self._extract_statement_date(text)
        payment_due_date = self._extract_payment_due_date(text)
        period = self._extract_period(text)
        summary = self._extract_summary(text)
        transactions = self._extract_transactions(text)

        return CreditCardStatementResult(
            card=CreditCardInfo(
                bank_name=Bank.AXIS,
                card_number=card_number,
                card_type=None,
                holder_name=holder_name,
            ),
            statement_period=period,
            statement_date=statement_date,
            payment_due_date=payment_due_date,
            currency="INR",
            transactions=transactions,
            summary=summary,
        )

    def _extract_holder_name(self, text: str) -> str | None:
        m = re.search(r"Name\s+([A-Z][A-Z\s]+?)(?:\s*\n)", text)
        if m:
            return m.group(1).strip()
        lines = text.split("\n")
        for line in lines:
            stripped = line.strip()
            if re.match(r"^[A-Z][A-Z\s]{2,}$", stripped) and len(stripped.split()) >= 2:
                skip = {"PAYMENT SUMMARY", "ACCOUNT SUMMARY", "CASHBACK DETAILS"}
                if stripped not in skip:
                    return stripped
        return None

    def _extract_card_number(self, text: str) -> str | None:
        m = re.search(r"(\d{6}\*{6}\d{4})", text)
        return m.group(1) if m else None

    def _extract_statement_date(self, text: str) -> str | None:
        lines = text.split("\n")
        for i, line in enumerate(lines):
            if "Statement Generation Date" in line:
                pos = line.index("Statement Generation Date")
                if i + 1 < len(lines):
                    chunk = lines[i + 1][pos:].strip()
                    dm = re.match(r"(\d{2}/\d{2}/\d{4})", chunk)
                    if dm:
                        return dm.group(1)
        return None

    def _extract_payment_due_date(self, text: str) -> str | None:
        lines = text.split("\n")
        for i, line in enumerate(lines):
            if "Payment Due Date" in line:
                pos = line.index("Payment Due Date")
                if i + 1 < len(lines):
                    chunk = lines[i + 1][pos:].strip()
                    dm = re.match(r"(\d{2}/\d{2}/\d{4})", chunk)
                    if dm:
                        return dm.group(1)
        return None

    def _extract_period(self, text: str) -> Period:
        m = re.search(
            r"Statement Period[\s\S]*?(\d{2}/\d{2}/\d{4})\s*-\s*(\d{2}/\d{2}/\d{4})",
            text,
        )
        if m:
            return Period(from_date=m.group(1), to_date=m.group(2))
        return Period()

    def _extract_summary(self, text: str) -> CreditCardSummary:
        total_due = min_due = prev_bal = purchases = cash = payments = None
        credit_limit = available_credit = cash_limit = available_cash = None

        lines = text.split("\n")
        for i, line in enumerate(lines):
            if "Total Payment Due" in line:
                pos = line.index("Total Payment Due")
                data_line = (
                    line
                    if re.search(r"[\d,]+\.\d{2}\s+Dr", line[pos:])
                    else (lines[i + 1] if i + 1 < len(lines) else "")
                )
                if data_line:
                    chunk = data_line[pos:].strip()
                    m = re.match(r"([\d,]+\.\d{2})\s+Dr", chunk)
                    if m:
                        total_due = _parse_amount(m.group(1))
                break

        for i, line in enumerate(lines):
            if "Minimum Payment Due" in line:
                pos = line.index("Minimum Payment Due")
                data_line = (
                    line
                    if re.search(r"[\d,]+\.\d{2}\s+Dr", line[pos:])
                    else (lines[i + 1] if i + 1 < len(lines) else "")
                )
                if data_line:
                    chunk = data_line[pos:].strip()
                    m = re.match(r"([\d,]+\.\d{2})\s+Dr", chunk)
                    if m:
                        min_due = _parse_amount(m.group(1))
                break

        eq_m = re.search(
            r"Previous Balance\s*-\s*Payments\s*-\s*Credits\s*\+\s*Purchase"
            r"\s*\+\s*Cash Advance\s*\+\s*Other Debit&Charges\s*=\s*Total Payment Due",
            text,
        )
        if eq_m:
            after = text[eq_m.end() :]
            amounts = re.findall(r"([\d,]+\.\d{2})", after[:300])
            if len(amounts) >= 7:
                prev_bal = _parse_amount(amounts[0])
                payments = _parse_amount(amounts[1])
                purchases = _parse_amount(amounts[3])
                cash = _parse_amount(amounts[4])

        card_section = re.search(
            r"Credit Card Number\s+([\d*]+)\s+([\d,]+\.\d{2})\s+([\d,]+\.\d{2})\s+([\d,]+\.\d{2})",
            text,
        )
        if card_section:
            credit_limit = _parse_amount(card_section.group(2))
            available_credit = _parse_amount(card_section.group(3))
            cash_limit = _parse_amount(card_section.group(4))
        else:
            for i, line in enumerate(lines):
                if "Credit Card Number" in line:
                    pos = line.index("Credit Card Number")
                    data_line = lines[i + 1] if i + 1 < len(lines) else ""
                    if data_line:
                        chunk = data_line[pos:].strip()
                        amts = re.findall(r"([\d,]+\.\d{2})", chunk)
                        if len(amts) >= 3:
                            credit_limit = _parse_amount(amts[0])
                            available_credit = _parse_amount(amts[1])
                            cash_limit = _parse_amount(amts[2])
                    break

        return CreditCardSummary(
            total_amount_due=total_due,
            minimum_amount_due=min_due,
            previous_balance=prev_bal,
            purchases_charges=purchases,
            cash_advances=cash,
            payments_credits=payments,
            credit_limit=credit_limit,
            available_credit=available_credit,
            cash_limit=cash_limit,
            available_cash=None,
        )

    def _extract_transactions(self, text: str) -> list[CreditCardTransaction]:
        lines = text.split("\n")
        tx_lines: list[str] = []
        in_tx = False

        for line in lines:
            if re.search(r"Card No:\s+\d{6}\*+\d{4}", line):
                in_tx = True
                continue
            if not in_tx:
                continue
            if "**** End of Statement ****" in line:
                break
            if not line.strip():
                continue
            tx_lines.append(line)

        transactions: list[CreditCardTransaction] = []
        date_re = re.compile(r"(\d{2}/\d{2}/\d{4})\s+")

        for line in tx_lines:
            m = date_re.search(line)
            if m:
                parsed = self._parse_tx_line(line[m.start() :])
                if parsed:
                    transactions.append(parsed)
            else:
                if transactions and line.strip():
                    transactions[-1].description = (
                        transactions[-1].description + " " + line.strip()
                    ).strip()

        return transactions

    def _parse_tx_line(self, line: str) -> CreditCardTransaction | None:
        m = re.match(r"\s*(\d{2}/\d{2}/\d{4})\s+", line)
        if not m:
            return None

        date = m.group(1)
        rest = line[m.end() :]

        amt_match = re.search(r"([\d,]+\.\d{2})\s+(Dr|Cr)", rest)
        if not amt_match:
            return None

        amount = _parse_amount(amt_match.group(1))
        is_credit = amt_match.group(2) == "Cr"
        description = rest[: amt_match.start()].strip()

        cat_match = re.search(
            r"\s+(DEPT STORES|ENTERTAINMENT|MISC STORE|GROCERY|RESTAURANT|"
            r"TRAVEL|FUEL|UTILITY|INSURANCE|HEALTH|EDUCATION|OTHERS)\s*$",
            description,
            re.IGNORECASE,
        )
        if cat_match:
            description = description[: cat_match.start()].strip()

        return CreditCardTransaction(
            date=date,
            serial_number=None,
            description=description,
            amount=amount,
            is_credit=is_credit,
        )
