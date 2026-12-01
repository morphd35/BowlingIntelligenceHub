# BowlingIntelligenceHub (BIH)

Center-level bowling activity analytics and estimated bowling revenue. Initial pilot: Bowlero Euless, Texas.

## Goals
- Count distinct completed individual games (lines) by center, hour, day, calendar week, month and quarter.
- Track collection coverage and distinguish missing data from zero activity.
- Estimate league versus recreational activity with explicit uncertainty.
- Model gross bowling revenue using configurable assumptions, never represent estimates as actual sales.

## Approach
Python 3.10+, PostgreSQL, local dashboard (proposed Streamlit). Provider adapters isolate collection from analytics. First milestone: validate one complete local calendar day against an authorized source. Review MyLeagueMan retrieval read-only; do not modify that project. No automated provider access until permissions and limits are established.

## Privacy
Public source repository: no credentials, cookies, raw provider payloads, personal identifiers or production databases. Persist minimal game identity and timing metadata locally.

## Status
Discovery; no live data or validated game counts yet.
