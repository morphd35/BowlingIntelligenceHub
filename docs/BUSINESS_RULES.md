# Business rules
- Count individual completed games, not series records.
- Observed lines are not sales; revenue is modeled.
- Record timestamps are not individual completion times unless verified.
- Missing coverage is unknown, not zero; pagination failure is not proof of completeness.
- Preserve multiplicity; verify stable identity before merging captures.
- Use center-local calendar boundaries and handle DST/year rollover.
- Keep classification uncertainty visible.

2026-12-01: Expanded completed endpoint object exposes belongsTo (observed null), blockId (string), gameIds (integer array), gameScores (integer array), modified (integer), playerName, teamName, totalScore. Sample has three IDs and three scores with matching total. Candidate identity is source + center + gameId pending stability verification. Validate array lengths, duplicate IDs and score totals; do not persist player names. Record modified is not an individual game completion timestamp. Do not infer league status solely from teamName or game count. Automated access permission remains unresolved.

2026-12-01 — Operator domain knowledge: prior MLM work establishes displayed block timestamp as ending time of grouped games; mapping of API modified to that display still requires comparison. LT does not expose a start time in observed data. Thursday league nominal start approximately 18:30 local; actual team starts vary. Outside league sessions generic Team N often corresponds to lane N, but this is not a verified lane identifier; leagues typically adopt names after first night. Proposed reporting convention: attribute observed game IDs to block ending date, explicitly label hourly counts as block-ending attribution, flag midnight boundary limitations. League/recreational classification is probabilistic, using schedules, group sizes and aggregate temporal patterns; unknown is valid. No player names needed. Actual lane occupancy, duration, revenue and individual game completion times remain unverified.

2026-12-01: Historical text adapter verified locally (18 tests passed); four private historical captures parsed without rejected records. Actual counts remain outside the public repository. Missing hourly observations are not zero activity. Historical aggregate counts must remain capture-scoped, not summed across overlapping captures or combined with native-ID totals. Block-ending attribution is not individual game completion time.

Revenue modeling: distinguish session lineage from prize and secretary fees, activity scenarios from assumed paid-position contractual scenarios, and documented league-specific rates from center-wide assumptions. Preserve exact session fees until final monetary rounding. Actual pricing and source images stay private. Effective-dated pricing persistence and dashboard integration remain pending. Reporting tests and new revenue tests await local verification; do not sum overlapping captures or treat estimates as actual sales.

2026-12-01: Reporting and revenue regression baseline verified: 36 passed in 16.27s at 2f71272. Migration 004 adds effective-dated pricing scoped by center, activity and explicit scope; latest effective start on or before reporting date wins, with no implicit fallback. Prior rates remain stored; end dates are inferred from subsequent starts. Actual pricing remains private. Two synthetic integration tests pending; pricing UI and dashboard not yet implemented.
