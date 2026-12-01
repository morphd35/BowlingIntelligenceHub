# Decision log
- Python 3.10+ and local Streamlit dashboard proposed. PostgreSQL selected by user, superseding initial SQLite proposal.
- Provider-independent analytics, no MyLeagueMan runtime dependency.
- Public repository contains code and synthetic fixtures only.
- First milestone: one validated center-local day. Automated access requires verified permission and limits.

- PostgreSQL is the sole initial database backend. Use a separate database and least-privilege application role, environment-based DATABASE_URL and versioned migrations. Proposed driver: psycopg 3; migration tooling to be selected during implementation.

2026-12-01 — Operator domain knowledge: prior MLM work establishes displayed block timestamp as ending time of grouped games; mapping of API modified to that display still requires comparison. LT does not expose a start time in observed data. Thursday league nominal start approximately 18:30 local; actual team starts vary. Outside league sessions generic Team N often corresponds to lane N, but this is not a verified lane identifier; leagues typically adopt names after first night. Proposed reporting convention: attribute observed game IDs to block ending date, explicitly label hourly counts as block-ending attribution, flag midnight boundary limitations. League/recreational classification is probabilistic, using schedules, group sizes and aggregate temporal patterns; unknown is valid. No player names needed. Actual lane occupancy, duration, revenue and individual game completion times remain unverified.

2026-12-01: Browser request includes Apikey header; unauthenticated direct request returned 401 with explicit developer enrollment instructions to support@lanetalk.com (name, company, application purpose). Operator reported 49 items; exact page size and page 3 behavior remain unverified. Decision: do not reuse web-client credentials or enable live automated collection until authorized. Continue offline development using synthetic fixtures. No credential values retained.

2026-12-01: Migration 003 and historical aggregate store implemented; daily totals derived from capture-scoped hourly counts. Fingerprint deduplication is exact decoded-text identity, scoped by center, source and assumed year. Different captures remain separate, coverage unknown and identity unverified. Local wall-clock buckets do not distinguish repeated DST hours. Synthetic PostgreSQL tests pending local verification; no actual data imported.
