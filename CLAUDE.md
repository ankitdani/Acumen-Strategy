Working rules -
1.Never say tests pass unless you ran them.
2.Never delete or modify an existing database. Tests use a temporary one.
3.Add no dependency or feature without asking.
4.If I correct or reject a suggestion, note it in AI_USAGE.md.
5.Propose the change and wait for my approval before creating, editing or deleting files.
6.One small step at a time, with its tests.

Project Overview -
A backend ledger where several advisory firms record deposits, withdrawals, fees and transfers for their clients. It imports CSV files without letting bad or repeated rows corrupt balances, corrects mistakes by reversal instead of editing history, keeps each firm's data isolated, and answers balance, monthly summary and audit questions (if time permits). Time limit = 1 hour from 1st git commit.

Rules that must never break -
1.firm_id and user role come only from the API key, never from the request.
2.Every query filters by firm_id. Another firm's data returns 404.
3.Clients are opaque references only. Never store or log names.
4.Entries and audit_log are append-only, enforced by database triggers.
5.Money is parsed from strings with Decimal and stored as integer minor units. No floats.
6.Balances are calculated from entries, never stored.
7.Each change and its audit record commit in one transaction.
8.The database prevents duplicates and double reversals, not check-then-insert.

Rules of the ledger -
1.Import: one CSV per request with columns external_id,client_ref,type,amount,currency,date.
2.Each row is validated alone; a bad row never blocks good ones.
3.Reject: missing field, amount <= 0, more than 2 decimals, currency other than USD/EUR/GBP, date after today (UTC), unknown type.
4.Same ID and same content: duplicate. Same ID, different content: conflict
5.Reversal: opposite entry, same type and effective date, reason required, only once. Its ID is rev:<original>; imported IDs may not start with rev:
6.Negative balances are recorded and flagged, not rejected.

Priority -
1.Import, validation, duplicates, isolation
2.Reversals, audit log, tests
3.Balance as of date, monthly summary
4.Transfers, support lookup (If time permits)
5.Per-firm rate limit, only if time remains (If time permits)

Deliverables
1.README.md: run and test instructions, 5 lines or fewer
2.NOTES.md: 10 lines or fewer (choices, risks, skipped, what breaks at 100x load)
3.AI_USAGE.md: tools, key prompts, corrections
