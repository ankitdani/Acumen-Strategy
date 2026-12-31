import re
from datetime import date, datetime, timezone
from decimal import Decimal

CURRENCIES = {"USD", "EUR", "GBP"}
SIGNS = {"deposit": 1, "withdrawal": -1, "fee": -1}
ID = re.compile(r"[A-Za-z0-9_-]{1,64}")
AMOUNT = re.compile(r"[0-9]{1,12}(\.[0-9]{1,2})?")
DATE = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}")


def parse_row(row: dict) -> dict:
    """Validate one CSV row and return it normalised, or raise ValueError with the reason."""
    if None in row:
        raise ValueError("too many columns")
    row = {k: (v or "").strip() for k, v in row.items()}
    missing = [k for k, v in row.items() if not v]
    if missing:
        raise ValueError("missing " + ", ".join(missing))

    kind = row["type"].lower()
    if kind not in SIGNS:
        raise ValueError("unsupported type")
    if not ID.fullmatch(row["external_id"]) or not ID.fullmatch(row["client_ref"]):
        raise ValueError("invalid external_id or client_ref")
    if not AMOUNT.fullmatch(row["amount"]):
        raise ValueError("amount must be positive, at most 2 decimals")
    minor = int(Decimal(row["amount"]) * 100)
    if minor == 0:
        raise ValueError("amount must be positive")
    currency = row["currency"].upper()
    if currency not in CURRENCIES:
        raise ValueError("unknown currency")
    if not DATE.fullmatch(row["date"]):
        raise ValueError("date must be YYYY-MM-DD")
    if date.fromisoformat(row["date"]) > datetime.now(timezone.utc).date():
        raise ValueError("date is in the future")

    return {**row, "type": kind, "currency": currency, "amount": SIGNS[kind] * minor}