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


@register_parser
class ICICICreditCardParser(CreditCardStatementParser):
    bank_name = Bank.ICICI

    def can_parse(self, ocr_result: OCRResult) -> bool:
        text = ocr_result.pages[0].text if ocr_result.pages else ocr_result.text
        return "CREDIT CARD STATEMENT" in text

    def parse(self, ocr_result: OCRResult) -> CreditCardStatementResult:
        text = ocr_result.text

        holder_name = self._extract_holder_name(text)
        card_number = self._extract_card_number(text)
        card_type = self._extract_card_type(text)
        statement_date = self._extract_statement_date(text)
        payment_due_date = self._extract_payment_due_date(text)
        period = self._extract_period(text)
        summary = self._extract_summary(text)
        transactions = self._extract_transactions(text)

        return CreditCardStatementResult(
            card=CreditCardInfo(
                bank_name=Bank.ICICI,
                card_number=card_number,
                card_type=card_type,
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
        for line in text.split("\n"):
            m = re.match(r"\s*(MR\.|MS\.|Mrs\.)\s*(\S+(?:\s\S+)*)", line)
            if m:
                return m.group(0).strip()
        return None

    def _extract_card_number(self, text: str) -> str | None:
        m = re.search(r"(\d{4}X+\d{4})", text)
        return m.group(1) if m else None

    def _extract_card_type(self, text: str) -> str | None:
        return None

    def _extract_statement_date(self, text: str) -> str | None:
        m = re.search(
            r"STATEMENT\s+DATE\s+(.*?)(?:PAYMENT|STATEMENT\s+SUMMARY)", text, re.DOTALL
        )
        if m:
            chunk = m.group(1)
            dm = re.search(r"(\w+\s+\d{1,2},\s*\d{4})", chunk)
            if dm:
                return dm.group(1).strip()
        return None

    def _extract_payment_due_date(self, text: str) -> str | None:
        m = re.search(
            r"PAYMENT.{0,30}DUE.{0,30}DATE(.*?)(?:STATEMENT\s+SUMMARY|Minimum)",
            text,
            re.DOTALL | re.IGNORECASE,
        )
        if m:
            dm = re.search(r"(\w+\s+\d{1,2},\s*\d{4})", m.group(1))
            if dm:
                return dm.group(1).strip()
        return None

    def _extract_period(self, text: str) -> Period:
        m = re.search(
            r"Statement period\s*:\s*(\w+\s+\d{1,2},\s*\d{4})\s+to\s+(\w+\s+\d{1,2},\s*\d{4})",
            text,
        )
        if m:
            return Period(from_date=m.group(1), to_date=m.group(2))
        return Period()

    def _extract_summary(self, text: str) -> CreditCardSummary:
        amounts_line = re.search(
            r"`?([\d,]+\.\d{2})\s*=\s*`?([\d,]+\.\d{2})\s*\+\s*"
            r"`?([\d,]+\.\d{2})\s*\+\s*`?([\d,]+\.\d{2})\s*-\s*"
            r"`?([\d,]+\.\d{2})",
            text,
        )
        total_due = _parse_amount(amounts_line.group(1)) if amounts_line else None
        prev_bal = _parse_amount(amounts_line.group(2)) if amounts_line else None
        purchases = _parse_amount(amounts_line.group(3)) if amounts_line else None
        cash = _parse_amount(amounts_line.group(4)) if amounts_line else None
        payments = _parse_amount(amounts_line.group(5)) if amounts_line else None

        min_match = re.search(
            r"Minimum Amount due\s*.*?`?([\d,]+\.\d{2})", text, re.DOTALL
        )
        min_due = _parse_amount(min_match.group(1)) if min_match else None

        credit_section = re.search(
            r"Credit Limit\s*\(Including cash\)(.*?)(?:SPENDS\s+OVERVIEW|$)",
            text,
            re.DOTALL,
        )
        credit_limit = available_credit = cash_limit = available_cash = None
        if credit_section:
            camts = re.findall(r"`?([\d,]+\.\d{2})", credit_section.group(1))
            if len(camts) >= 4:
                credit_limit = _parse_amount(camts[0])
                available_credit = _parse_amount(camts[1])
                cash_limit = _parse_amount(camts[2])
                available_cash = _parse_amount(camts[3])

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
            available_cash=available_cash,
        )

    def _extract_transactions(self, text: str) -> list[CreditCardTransaction]:
        lines = text.split("\n")
        tx_lines: list[str] = []
        in_tx = False

        for line in lines:
            if re.search(r"Transaction Details", line):
                in_tx = True
                continue
            if not in_tx:
                continue
            if re.search(
                r"EARNINGS|IMPORTANT MESSAGES|# International|"
                r"ICICI Bank Rewards|Total Points earned|"
                r"Others-\d+%",
                line,
            ):
                break
            if re.search(r"Page \d+ of \d+", line):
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
                    stripped = line.strip()
                    if re.match(r"^\d+%$", stripped):
                        continue
                    transactions[-1].description = (
                        transactions[-1].description + " " + stripped
                    ).strip()

        return transactions

    def _parse_tx_line(self, line: str) -> CreditCardTransaction | None:
        m = re.match(r"\s*(\d{2}/\d{2}/\d{4})\s+", line)
        if not m:
            return None

        date = m.group(1)
        rest = line[m.end() :]

        amt_match = re.search(r"([\d,]+\.\d{2})\s*(CR)?\s*$", rest)
        if not amt_match:
            return None

        amount = _parse_amount(amt_match.group(1))
        is_credit = amt_match.group(2) == "CR"
        before_amount = rest[: amt_match.start()].strip()

        intl_amount = None
        intl_match = re.search(
            r"(\d+(?:[\d,]*\.\d{2})?)\s+([A-Z]{3})\s*$", before_amount
        )
        if intl_match:
            intl_amount = f"{intl_match.group(1)} {intl_match.group(2)}"
            before_amount = before_amount[: intl_match.start()].strip()

        reward_points = None
        rp_match = re.search(r"\s+(-?\d+)\s*$", before_amount)
        if rp_match:
            try:
                reward_points = int(rp_match.group(1))
                before_amount = before_amount[: rp_match.start()].strip()
            except ValueError:
                pass

        sn_match = re.match(r"(\d{10,12})\s+", before_amount)
        serial_number = None
        description = before_amount
        if sn_match:
            serial_number = sn_match.group(1)
            description = before_amount[sn_match.end() :].strip()

        return CreditCardTransaction(
            date=date,
            serial_number=serial_number,
            description=description,
            reward_points=reward_points,
            intl_amount=intl_amount,
            amount=amount,
            is_credit=is_credit,
        )
