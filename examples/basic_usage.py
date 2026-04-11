"""Example: parse bank statements with finn-parse."""

from finn_parse import Bank, parse_statement

# Auto-detect bank from PDF content
result = parse_statement("statement.pdf", password="mypassword")

print(f"Bank: {result.account.bank_name}")              # Bank.ICICI
print(f"Bank (display): {result.account.bank_name.display_name}")  # "ICICI Bank"
print(f"Account: {result.account.account_number}")
print(f"Period: {result.statement_period.from_date} to {result.statement_period.to_date}")
print(f"Transactions: {result.summary.total_transactions}")
print(f"Deposits: {result.summary.total_deposits}")
print(f"Withdrawals: {result.summary.total_withdrawals}")

# Access individual transactions
for tx in result.transactions[:5]:
    print(f"  {tx.date} | {tx.description[:40]} | {tx.withdrawal or tx.deposit}")

# Force a specific bank parser (str or Bank enum)
result = parse_statement("statement.pdf", password="xxx", bank="idfc")
result = parse_statement("statement.pdf", password="xxx", bank=Bank.IDFC)

# Parse from bytes
with open("statement.pdf", "rb") as f:
    result = parse_statement(file_bytes=f.read(), password="xxx")

# Export to dict/JSON
data = result.model_dump()
json_str = result.model_dump_json(indent=2)
