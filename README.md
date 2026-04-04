# finn-parse

Parse Indian bank and credit card statement PDFs into structured data.

## Supported Banks

| Bank | Type | Status |
|------|------|--------|
| IDFC FIRST Bank | Savings Account | Supported |
| ICICI Bank | Savings Account | Supported |

## Installation

```bash
# Requires Node.js >= 18 (for LiteParse CLI)
uv add finn-parse
```

Or install from source:

```bash
git clone https://github.com/sureshdsk/finn-parse.git
cd finn-parse
uv sync
```

## Quick Start

```python
from finn_parse import parse_statement

# Auto-detects bank from PDF content
result = parse_statement("statement.pdf", password="your_password")

# Access structured data
print(result.account.bank_name)        # "ICICI Bank"
print(result.account.account_number)   # "XXXXXXXX5601"
print(result.summary.total_deposits)   # 50000.0
print(result.summary.total_withdrawals)# 30000.0

# Iterate transactions
for tx in result.transactions:
    print(f"{tx.date} {tx.description} {tx.withdrawal or tx.deposit}")

# Export to dict / JSON
data = result.model_dump()
json_str = result.model_dump_json(indent=2)
```

### Force a specific bank parser

```python
result = parse_statement("statement.pdf", password="xxx", bank="idfc")
```

### Parse from bytes

```python
with open("statement.pdf", "rb") as f:
    result = parse_statement(file_bytes=f.read(), password="xxx")
```

## Output Structure

`parse_statement()` returns a `StatementResult` with:

```python
StatementResult(
    account=AccountInfo(
        bank_name="ICICI Bank",
        account_number="XXXXXXXX5601",
        account_type="Savings",
        holder_name="MR.SURESH KUMAR D",
        ifsc="ICIC0000123",
        branch="MOUNT ROAD BRANCH",
        customer_id="XXXXX1197",
    ),
    statement_period=Period(from_date="February 01, 2026", to_date="February 28, 2026"),
    opening_balance=1044602.12,
    closing_balance=901621.46,
    currency="INR",
    transactions=[
        Transaction(date="01-02-2026", description="UPI/...", withdrawal=115.0, balance=1044487.12, mode="UPI"),
        ...
    ],
    summary=StatementSummary(total_transactions=42, total_deposits=5000.0, total_withdrawals=148000.0),
)
```

## Switching OCR Provider

finn-parse uses [LiteParse](https://developers.llamaindex.ai/liteparse/) by default but supports pluggable OCR providers so you're never locked in.

### Using a custom provider

```python
from finn_parse import parse_statement
from finn_parse.providers import OCRProvider, register_provider
from finn_parse.models import OCRResult, PageResult


class PyMuPDFProvider(OCRProvider):
    """Example: use PyMuPDF instead of LiteParse."""

    def extract(self, file_path=None, file_bytes=None, password=None):
        import pymupdf

        if file_path:
            doc = pymupdf.open(str(file_path))
        else:
            doc = pymupdf.open(stream=file_bytes, filetype="pdf")

        if password:
            doc.authenticate(password)

        pages = []
        full_text = []
        for i, page in enumerate(doc):
            text = page.get_text()
            pages.append(PageResult(page_number=i + 1, text=text))
            full_text.append(text)

        return OCRResult(text="\n".join(full_text), pages=pages)


# Register and use
register_provider("pymupdf", PyMuPDFProvider)
result = parse_statement("statement.pdf", password="xxx", provider="pymupdf")
```

## Adding a New Bank Parser

Create a new file in `src/finn_parse/parsers/`:

```python
# src/finn_parse/parsers/hdfc.py
from finn_parse.models import OCRResult, StatementResult, AccountInfo, Period, StatementSummary
from finn_parse.parsers import register_parser
from finn_parse.parsers.base import BankStatementParser


@register_parser
class HDFCParser(BankStatementParser):
    bank_name = "hdfc"

    def can_parse(self, ocr_result: OCRResult) -> bool:
        first_page = ocr_result.pages[0].text if ocr_result.pages else ocr_result.text
        return "HDFC BANK" in first_page

    def parse(self, ocr_result: OCRResult) -> StatementResult:
        # Your parsing logic here
        ...
```

Then import it in `src/finn_parse/parsers/__init__.py` inside `_register_defaults()`:

```python
def _register_defaults() -> None:
    from finn_parse.parsers import icici as _   # noqa: F401
    from finn_parse.parsers import idfc as _    # noqa: F401
    from finn_parse.parsers import hdfc as _    # noqa: F401
```

## Development

```bash
git clone https://github.com/sureshdsk/finn-parse.git
cd finn-parse
uv sync
```

## Requirements

- Python >= 3.11
- Node.js >= 18 (for LiteParse CLI)
