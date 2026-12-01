# Current state — 2026-12-01
Discovery. MyLeagueMan capture_lanetalk_v6.py uses Playwright, Finished Games and bounded LOAD MORE pagination. parse_lanetalk_v2.py extracts multiple scores per record and one timestamp. No public API established. Next: inspect authorized local capture for recreational coverage, timestamp semantics, stable identity and full-day coverage. No live BIH capture yet.

Database: PostgreSQL selected; separate bowlingintelligencehub database, DATABASE_URL configuration, versioned migrations planned. No database provisioned yet.

2026-12-01: Local PostgreSQL 18.6 provisioning, authentication, migration and idempotent rerun verified. Offline probe tests: 3 passed. Existing season-scoped HTML/TXT/JSON/CSV captures located, latest Oct 30. Center ID 643cd523-757a-11ea-821a-06350da096c0; America/Chicago. Next: inspect capture structure offline; no verified daily counts yet.

2026-12-01: Oct 30 capture yielded 250/250 recognized records, 793 candidate lines, zero rejected; 199 three-game records, 26 shorter and 25 longer. HTML contains 250 article/header/aside elements, no obvious game-specific data attributes or datetime attributes. Three tests passed locally. Exact 250 count requires pagination/coverage investigation; no verified unique or daily totals. Added offline timestamp window probe with explicit assumed year.
