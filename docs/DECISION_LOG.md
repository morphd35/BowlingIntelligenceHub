# Decision log
- Python 3.10+ and local Streamlit dashboard proposed. PostgreSQL selected by user, superseding initial SQLite proposal.
- Provider-independent analytics, no MyLeagueMan runtime dependency.
- Public repository contains code and synthetic fixtures only.
- First milestone: one validated center-local day. Automated access requires verified permission and limits.

- PostgreSQL is the sole initial database backend. Use a separate database and least-privilege application role, environment-based DATABASE_URL and versioned migrations. Proposed driver: psycopg 3; migration tooling to be selected during implementation.
