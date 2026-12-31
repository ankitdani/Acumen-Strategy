from fastapi import Header, HTTPException

# shortcut: demo keys in plain text in code; move to a hashed keys table before real use.
KEYS = {"key-firm-a": 1, "key-firm-b": 2}


def firm_id(x_api_key: str | None = Header(None)) -> int:
    """Return the firm for the X-API-Key header, or 401."""
    if x_api_key not in KEYS:
        raise HTTPException(401, "invalid or missing API key")
    return KEYS[x_api_key]
