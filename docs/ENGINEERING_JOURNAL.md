# Engineering journal
2026-12-01: Initialized BIH. Read-only review of MyLeagueMan capture_lanetalk_v6.py and parse_lanetalk_v2.py on recovery/local-week11-20261122. Capture stops at league finish window; parser expects bowler/team and TOTAL, assumes one year. Recreational format and identity unverified. No changes to MyLeagueMan.

2026-12-01: User selected PostgreSQL instead of SQLite for portability. No schema or database provisioned yet.

2026-12-01: Local PostgreSQL 18.6 provisioning, authentication, migration and idempotent rerun verified. Offline probe tests: 3 passed. Existing season-scoped HTML/TXT/JSON/CSV captures located, latest Oct 30. Center ID 643cd523-757a-11ea-821a-06350da096c0; America/Chicago. Next: inspect capture structure offline; no verified daily counts yet.
