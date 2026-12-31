import csv
import io

from fastapi import APIRouter, HTTPException, UploadFile

from .rules import parse_row

COLUMNS = ["external_id", "client_ref", "type", "amount", "currency", "date"]
MAX_BYTES = 1_000_000
MAX_ROWS = 5_000

router = APIRouter()

def read_csv(file: UploadFile) -> list[dict]:
    """Read the upload as a UTF-8 CSV with the expected header, or raise an HTTP error."""
    data = file.file.read(MAX_BYTES + 1)
    if len(data) > MAX_BYTES:
        raise HTTPException(413, "file too large")
    try:
        text = data.decode("utf-8-sig")  
        reader = csv.DictReader(io.StringIO(text, newline=""), strict=True)
        if reader.fieldnames != COLUMNS:
            raise HTTPException(400, f"header must be {','.join(COLUMNS)}")
        rows = list(reader)
    except (UnicodeDecodeError, csv.Error):
        raise HTTPException(400, "file is not valid UTF-8 CSV") from None
    if len(rows) > MAX_ROWS:
        raise HTTPException(413, "too many rows")
    return rows


@router.post("/imports")
def import_csv(file: UploadFile):
    """Validate every row on its own and report each row's status."""
    results = []
    for n, row in enumerate(read_csv(file), start=1):
        try:
            parse_row(row)
            results.append({"row": n, "status": "valid"})
        except ValueError as e:
            results.append({"row": n, "status": "rejected", "reason": str(e)})
    return {"results": results}