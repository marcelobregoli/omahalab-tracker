# Architecture and implementation gates

## MVP flow
WPN/ACR local hand-history directory -> encoding-aware file reader -> hand block segmentation -> conservative parser -> SQLite raw archive + normalized parse JSON -> reporting.

## Trust model
Raw text is immutable evidence. Parser output is derived data. Every hand is keyed by room hand ID; raw SHA-256 is retained for audit. Duplicate imports are idempotent. Parse uncertainty is recorded as warnings. Unrecognized variants are excluded from PLO5 metrics.

## PLO5 correctness gates
1. Obtain real, owner-supplied ACR/WPN PLO5 cash hand histories (redact screen names if desired; do not modify card/action text).
2. Confirm UTF-16/UTF-8 handling, header grammar, five hole cards, seat/button, blinds/antes, action increments vs raise-to amounts, board cards, side pots, uncalled bets, rake/jackpot drop and awards.
3. Reconcile each hand: total contributions = awards + rake/fees, with explicit treatment of uncalled returns and side pots.
4. Build independent fixture tests for all observed format versions and edge cases.
5. Only then calculate net results, bb/100, VPIP/PFR/3-bet and opponent statistics.

## Security and room policy
- Local-first; no automatic upload.
- Import completed hand-history files only in this phase.
- No memory scraping, client injection, packet interception or hidden API access.
- No HUD/live assistance until current WPN terms and technical restrictions are verified for the exact feature.
