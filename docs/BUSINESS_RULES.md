# Business rules
- Count individual completed games, not series records.
- Observed lines are not sales; revenue is modeled.
- Record timestamps are not individual completion times unless verified.
- Missing coverage is unknown, not zero; pagination failure is not proof of completeness.
- Preserve multiplicity; verify stable identity before merging captures.
- Use center-local calendar boundaries and handle DST/year rollover.
- Keep classification uncertainty visible.

2026-12-01: Expanded completed endpoint object exposes belongsTo (observed null), blockId (string), gameIds (integer array), gameScores (integer array), modified (integer), playerName, teamName, totalScore. Sample has three IDs and three scores with matching total. Candidate identity is source + center + gameId pending stability verification. Validate array lengths, duplicate IDs and score totals; do not persist player names. Record modified is not an individual game completion timestamp. Do not infer league status solely from teamName or game count. Automated access permission remains unresolved.
