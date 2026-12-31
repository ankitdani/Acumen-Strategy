# AI usage

## Tools
- Claude Code (Claude Opus 5.5) in the VS Code extension. CLAUDE.md held the project rules.

## Key prompts
1. "Read the CLAUDE.md file and confirm if you have understood the project rules and guardrails. Ask any questions." Claude asked 9 questions (stack, keys and roles, types, duplicate key, currencies, date format, negative flag, double reversal); I answered them.
2. I wrote `rules.py` (parse_row) and the CSV reader in `imports.py` myself, then asked Claude to wire parse_row into POST /imports with per-row results, docstrings and tests.
3. "Write it now, keep it minimal": entries table with UNIQUE(firm_id, external_id) and append-only triggers, firm from X-API-Key, imported/duplicate/conflict/rejected statuses, per-firm balance with as_of, tests for duplicate upload and cross-firm isolation.
4. Write README.md, NOTES.md and this file.

## Corrections and rejections
- Rejected Claude's first proposed step (full schema with api_keys table, audit_log, leg column and reversal triggers) in favour of a smaller spec I wrote.
- Hashed keys in a table, agreed in the Q&A, were dropped for two plain-text demo keys to save time.
- Claude kept the code in `src/acumen_strategy_assessment/` when my prompt said `app/`, since `app/` does not exist.
- Told Claude that CLAUDE.md is reference only and to change nothing beyond what each prompt asked.
