# Engineering journal
2026-12-01: Initialized BIH. Read-only review of MyLeagueMan capture_lanetalk_v6.py and parse_lanetalk_v2.py on recovery/local-week11-20261122. Capture stops at league finish window; parser expects bowler/team and TOTAL, assumes one year. Recreational format and identity unverified. No changes to MyLeagueMan.

2026-12-01: User selected PostgreSQL instead of SQLite for portability. No schema or database provisioned yet.

2026-12-01: Local PostgreSQL 18.6 provisioning, authentication, migration and idempotent rerun verified. Offline probe tests: 3 passed. Existing season-scoped HTML/TXT/JSON/CSV captures located, latest Oct 30. Center ID 643cd523-757a-11ea-821a-06350da096c0; America/Chicago. Next: inspect capture structure offline; no verified daily counts yet.

2026-12-01: Oct 30 capture yielded 250/250 recognized records, 793 candidate lines, zero rejected; 199 three-game records, 26 shorter and 25 longer. HTML contains 250 article/header/aside elements, no obvious game-specific data attributes or datetime attributes. Three tests passed locally. Exact 250 count requires pagination/coverage investigation; no verified unique or daily totals. Added offline timestamp window probe with explicit assumed year.

2026-12-01: Four October captures yielded 1,050 recognized records and 3,194 candidate lines, zero rejected. Displayed timestamps descending; coverage and uniqueness unverified. Browser DevTools confirmed GET https://api.lanetalk.com/v1/bowlingcenters/{centerId}/completed/2 returns HTTP 200 JSON array with blockId, modified (apparently epoch seconds), playerName. Numbered pagination is a hypothesis; identifier stability, timestamp semantics, nested game schema, authentication, retention, and permission for automated access remain unverified. No personal data or raw responses retained in repository. Next: inspect one expanded response object's field structure with personal values redacted.
