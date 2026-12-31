# Tenant Ledger

Install: `uv sync`. Run: `uv run uvicorn --factory acumen_strategy_assessment.main:create_app` (creates `ledger.db` in the current folder).
Test: `uv run pytest` (each test uses a temporary database).
Auth: header `X-API-Key: key-firm-a` (firm 1) or `key-firm-b` (firm 2). These are demo keys only.
Endpoints: `POST /imports` (multipart `file`, CSV) and `GET /clients/{ref}/balance?as_of=YYYY-MM-DD`.

✅ CSV import
✅ Bad rows rejected with a reason
✅ Duplicate and conflict detection
✅ Firm isolation by API key
✅ Balance, including as of a date
❌ Reversals
❌ Audit log
❌ User roles
❌ Transfers
❌ Monthly summary
❌ Support lookup
❌ Rate limiting
