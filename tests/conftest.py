"""Shared fixtures for finn-parse tests."""

from __future__ import annotations

import pytest

from finn_parse.models import OCRResult, PageResult


# ---------------------------------------------------------------------------
# Mock IDFC FIRST Bank OCR output
# ---------------------------------------------------------------------------

IDFC_PAGE_TEXT = (
    "IDFC FIRST Bank\n"
    "CUSTOMER ID : 1234567890\n"
    "Mr. John Doe\n"
    "A/C : 9876543210\n"
    "IFSC IDFB0080102\n"
    "ACCOUNT BRANCH Nungambakkam Branch\n"
    "STATEMENT PERIOD : 01-JAN-2026 to 31-JAN-2026\n"
    "opening balance 10,000.00 CR\n"
    "   24 Jan 26 15:52 24 Jan 26 POS-VISA/COFFEE SHOP 500.00 9,500.00\n"
    "   25 Jan 26 10:00 25 Jan 26 NEFT SALARY CREDIT 5,000.00 14,500.00\n"
    "REGISTERED OFFICE\n"
)


@pytest.fixture
def idfc_ocr_result() -> OCRResult:
    return OCRResult(
        text=IDFC_PAGE_TEXT,
        pages=[PageResult(page_number=1, text=IDFC_PAGE_TEXT)],
        raw={"pages": [{"text": IDFC_PAGE_TEXT}]},
    )


# ---------------------------------------------------------------------------
# Mock ICICI Bank OCR output
# ---------------------------------------------------------------------------

ICICI_PAGE_TEXT = (
    "ICICI Bank\n"
    "Customer ID : CID9999\n"
    "ACCOUNT HOLDERS : MR. JANE DOE\n"
    "Savings A/c 1234567890\n"
    "Your Base Branch : Park Street Branch,\n"
    "IFS CODE ICIC0001234\n"
    "Statement of account for the period February 01, 2026 - February 28, 2026\n"
)

ICICI_FULL_TEXT = (
    "Header stuff\n"
    "DATE  MODE  PARTICULARS  DEPOSITS  WITHDRAWALS  BALANCE\n"
    "01-02-2026 B/F 50,000.00\n"
    "01-02-2026 UPI/GROCERY STORE 200.00 49,800.00\n"
    "02-02-2026 ACH/SALARY CREDIT 10,000.00 59,800.00\n"
    "03-02-2026 UPI/ELECTRICITY BILL 1,500.00 58,300.00\n"
    "Sincerely\n"
)


@pytest.fixture
def icici_ocr_result() -> OCRResult:
    return OCRResult(
        text=ICICI_FULL_TEXT,
        pages=[PageResult(page_number=1, text=ICICI_PAGE_TEXT)],
        raw={"pages": [{"text": ICICI_PAGE_TEXT}]},
    )
