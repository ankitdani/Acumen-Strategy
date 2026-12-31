import csv
import io

from fastapi import APIRouter, HTTPException, UploadFile

COLUMNS = ["external_id", "client_ref", "type", "amount", "currency", "date"]
MAX_BYTES = 1_000_000
MAX_ROWS = 5_000

router = APIRouter()

def read_csv(file: UploadFile) -> list[dict]:
    '''
    Accept only csv file. Error out other type of files.
    '''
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
    return {"rows": read_csv(file)}