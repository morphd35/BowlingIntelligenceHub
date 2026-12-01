# Decision log
- Python 3.10+ and local Streamlit dashboard proposed. PostgreSQL selected by user, superseding initial SQLite proposal.
- Provider-independent analytics, no MyLeagueMan runtime dependency.
- Public repository contains code and synthetic fixtures only.
- First milestone: one validated center-local day. Automated access requires verified permission and limits.

- PostgreSQL is the sole initial database backend. Use a separate database and least-privilege application role, environment-based DATABASE_URL and versioned migrations. Proposed driver: psycopg 3; migration tooling to be selected during implementation.

2026-12-01 — Operator domain knowledge: prior MLM work establishes displayed block timestamp as ending time of grouped games; mapping of API modified to that display still requires comparison. LT does not expose a start time in observed data. Thursday league nominal start approximately 18:30 local; actual team starts vary. Outside league sessions generic Team N often corresponds to lane N, but this is not a verified lane identifier; leagues typically adopt names after first night. Proposed reporting convention: attribute observed game IDs to block ending date, explicitly label hourly counts as block-ending attribution, flag midnight boundary limitations. League/recreational classification is probabilistic, using schedules, group sizes and aggregate temporal patterns; unknown is valid. No player names needed. Actual lane occupancy, duration, revenue and individual game completion times remain unverified.
