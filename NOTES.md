# Notes
- Choices: FastAPI + stdlib sqlite3; amounts parsed with Decimal, stored as signed integer cents; balances are summed from entries per currency, never stored.
- Duplicates: insert with ON CONFLICT DO NOTHING on UNIQUE(firm_id, external_id), then compare normalised content: duplicate or conflict. No check-then-insert.
- Isolation: firm_id comes only from X-API-Key; every query filters by it; another firm's client is a 404, same as an unknown one.
- Append-only: triggers abort UPDATE and DELETE on entries. Each row is validated alone; one bad row never blocks the rest.
- Not built: reversals, audit log, hashed API keys (keys are plain text in code), roles (read/support), transfers, monthly summary, support lookup, rate limit, negative-balance flag.
- Risks: CSV rows of type transfer get a generic "unsupported type" reason; ledger.db is not in .gitignore; an import commits once at the end, so a crash mid-file saves nothing from it.
- At 100x load: one SQLite file serialises all writes (imports queue on the write lock); a connection and schema check per request; balance has no index on (firm_id, client_ref, date); 1 MB/5,000-row uploads are held in memory.
- Next at scale: Postgres with that index, a pooled connection, streaming or background imports, per-firm rate limits.
