"""Statement parsers — bank account and credit card statements.

Bank account statement parsers:
    from finn_parse.parsers.bank_statement import get_parser, detect_parser

Credit card statement parsers:
    from finn_parse.parsers.credit_card import get_parser, detect_parser
"""

from finn_parse.parsers.bank_statement import (  # noqa: F401
    BankStatementParser,
    detect_parser,
    get_parser,
    register_parser,
)

__all__ = [
    "BankStatementParser",
    "detect_parser",
    "get_parser",
    "register_parser",
]
