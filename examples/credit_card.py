"""Example: parse credit card statements with finn-parse."""

from finn_parse import Bank, parse_cc_statement

# Auto-detect card issuer from PDF content
result = parse_cc_statement("cc_statement.pdf", password="mypassword")

print(f"Bank: {result.card.bank_name}")                    # Bank.ICICI
print(f"Bank (display): {result.card.bank_name.display_name}")  # "ICICI Bank"
print(f"Card: {result.card.card_number}")                  # "4315XXXXXXXX9005"
print(f"Holder: {result.card.holder_name}")
print(f"Statement date: {result.statement_date}")
print(f"Due date: {result.payment_due_date}")
print(f"Period: {result.statement_period.from_date} to {result.statement_period.to_date}")

# Summary
print(f"Total due: {result.summary.total_amount_due}")
print(f"Min due: {result.summary.minimum_amount_due}")
print(f"Credit limit: {result.summary.credit_limit}")
print(f"Available credit: {result.summary.available_credit}")

# Transactions
for tx in result.transactions[:5]:
    direction = "CR" if tx.is_credit else "DR"
    print(f"  {tx.date} | {tx.description[:40]} | {tx.amount} {direction}")

# Force a specific bank parser
result = parse_cc_statement("cc_statement.pdf", bank="axis")
result = parse_cc_statement("cc_statement.pdf", bank=Bank.AXIS)

# Parse from bytes
with open("cc_statement.pdf", "rb") as f:
    result = parse_cc_statement(file_bytes=f.read())

# Export
data = result.model_dump()
json_str = result.model_dump_json(indent=2)
