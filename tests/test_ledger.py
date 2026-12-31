import sqlite3

import pytest
from fastapi.testclient import TestClient

from acumen_strategy_assessment.db import connect
from acumen_strategy_assessment.main import create_app

A = {"X-API-Key": "key-firm-a"}
B = {"X-API-Key": "key-firm-b"}
HEADER = "external_id,client_ref,type,amount,currency,date\n"
CSV = HEADER + "e1,c1,deposit,10.00,USD,2026-01-15\ne2,c1,fee,1.50,USD,2026-01-16\n"


@pytest.fixture
def client(tmp_path):
    """An app on a fresh temporary database."""
    return TestClient(create_app(tmp_path / "test.db"))


def upload(client, csv, headers):
    """Post a CSV and return the status of each row."""
    r = client.post("/imports", files={"file": ("a.csv", csv)}, headers=headers)
    return [row["status"] for row in r.json()["results"]]


def balance(client, headers, **params):
    """Return the balance response for client c1."""
    return client.get("/clients/c1/balance", headers=headers, params=params)


def test_duplicate_upload_does_not_change_balance(client):
    """Re-uploading the same file marks rows duplicate and leaves the balance alone."""
    assert upload(client, CSV, A) == ["imported", "imported"]
    assert upload(client, CSV, A) == ["duplicate", "duplicate"]
    assert balance(client, A).json()["balances_cents"] == {"USD": 850}
    assert balance(client, A, as_of="2026-01-15").json()["balances_cents"] == {"USD": 1000}


def test_same_id_different_content_is_conflict(client):
    """A changed row under an existing ID is a conflict and is not saved; 10 equals 10.00."""
    upload(client, CSV, A)
    assert upload(client, HEADER + "e1,c1,deposit,20.00,USD,2026-01-15\n", A) == ["conflict"]
    assert upload(client, HEADER + "e1, c1 ,deposit,10,usd,2026-01-15\n", A) == ["duplicate"]
    assert balance(client, A).json()["balances_cents"] == {"USD": 850}


def test_firm_a_cannot_read_firm_b(client):
    """Firm B's client is a 404 for firm A, and firm A may reuse firm B's IDs."""
    upload(client, CSV, B)
    assert balance(client, A).status_code == 404
    assert balance(client, B).json()["balances_cents"] == {"USD": 850}
    assert upload(client, CSV, A) == ["imported", "imported"]


def test_missing_or_unknown_key_is_401(client):
    """No key or an unknown key is refused."""
    assert balance(client, {}).status_code == 401
    assert balance(client, {"X-API-Key": "nope"}).status_code == 401


def test_entries_are_append_only(tmp_path):
    """The triggers block UPDATE and DELETE on entries."""
    db = connect(tmp_path / "t.db")
    db.execute("INSERT INTO entries VALUES (1, 'c1', 'e1', 'deposit', 100, 'USD', '2026-01-15')")
    with pytest.raises(sqlite3.DatabaseError, match="append-only"):
        db.execute("UPDATE entries SET amount_cents = 0")
    with pytest.raises(sqlite3.DatabaseError, match="append-only"):
        db.execute("DELETE FROM entries")
