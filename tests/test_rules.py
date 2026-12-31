from datetime import date, timedelta

import pytest
from fastapi.testclient import TestClient

from acumen_strategy_assessment.main import create_app
from acumen_strategy_assessment.rules import parse_row

GOOD = {"external_id": "e1", "client_ref": "c1", "type": "deposit",
        "amount": "10.00", "currency": "usd", "date": "2026-01-15"}


def test_good_row_is_normalised():
    """A valid row comes back with minor units and an uppercase currency."""
    assert parse_row(GOOD) == {**GOOD, "amount": 1000, "currency": "USD"}


@pytest.mark.parametrize("field, value, reason", [
    ("amount", "-5", "amount must be positive"),
    ("currency", "JPY", "unknown currency"),
    ("date", (date.today() + timedelta(days=2)).isoformat(), "date is in the future"),
    ("client_ref", "", "missing client_ref"),
])
def test_bad_row_is_rejected(field, value, reason):
    """Each bad field raises ValueError with its reason."""
    with pytest.raises(ValueError, match=reason):
        parse_row({**GOOD, field: value})


def test_bad_row_does_not_block_good_rows(tmp_path):
    """The endpoint reports every row, rejected ones included."""
    csv = ("external_id,client_ref,type,amount,currency,date\n"
           "e1,c1,deposit,10.00,USD,2026-01-15\n"
           "e2,c1,deposit,-5,USD,2026-01-15\n"
           "e3,c1,fee,1.50,GBP,2026-01-15\n")
    r = TestClient(create_app(tmp_path / "test.db")).post(
        "/imports", files={"file": ("a.csv", csv)}, headers={"X-API-Key": "key-firm-a"})
    assert r.status_code == 200
    assert r.json() == {"results": [
        {"row": 1, "status": "imported"},
        {"row": 2, "status": "rejected", "reason": "amount must be positive, at most 2 decimals"},
        {"row": 3, "status": "imported"},
    ]}
