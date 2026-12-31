from datetime import date, datetime, timezone

from fastapi import APIRouter, Depends, HTTPException

from .auth import firm_id
from .db import get_db

router = APIRouter()


@router.get("/clients/{ref}/balance")
def balance(ref: str, as_of: date | None = None, firm: int = Depends(firm_id), db=Depends(get_db)):
    """Sum this firm's entries for one client per currency, up to as_of (default today UTC)."""
    if not db.execute("SELECT 1 FROM entries WHERE firm_id = ? AND client_ref = ?", (firm, ref)).fetchone():
        raise HTTPException(404, "client not found")
    as_of = as_of or datetime.now(timezone.utc).date()
    rows = db.execute(
        "SELECT currency, SUM(amount_cents) FROM entries"
        " WHERE firm_id = ? AND client_ref = ? AND date <= ? GROUP BY currency",
        (firm, ref, as_of.isoformat()),
    ).fetchall()
    return {"client_ref": ref, "as_of": as_of.isoformat(), "balances_cents": dict(rows)}
