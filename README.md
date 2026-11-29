# OmahaLab Tracker

Local-first PLO5 hand-history tracker. Initial delivery targets post-session ACR/WPN imports. HUD and any in-game functionality are explicitly out of scope until room rules are verified.

## Current status

Foundation / parser prototype. WPN hand-history export is documented as local text files; saving must be enabled in the poker client. The destination path is user-configurable and varies by installation. Older WPN client files may be UTF-16. The importer therefore detects common Unicode encodings and never assumes one fixed path.

## Quick start

```bash
python3 -m om_tracker --help
python3 -m om_tracker init --db ~/.local/share/omahalab/tracker.sqlite3
python3 -m om_tracker import /path/to/WPN/handHistory --db ~/.local/share/omahalab/tracker.sqlite3
python3 -m om_tracker stats --db ~/.local/share/omahalab/tracker.sqlite3
```

No third-party Python packages are required for this prototype.

## Design principles

- Preserve original hand text and source-file provenance.
- Idempotent imports: the same hand ID is not inserted twice.
- Unknown or ambiguous formats are reported, not silently coerced.
- PLO5 is detected from explicit game descriptors or five-card hole-card records; PLO4 hands are not included in PLO5 totals.
- Financial/statistical reporting remains conservative until pot/rake/award reconciliation is implemented and validated against real ACR samples.
- Local database by default; no telemetry or cloud upload.

## Current limitations

This is an initial parser skeleton, not yet a validated ACR PLO5 parser. Real anonymized ACR/WPN cash-game hand-history samples are required to verify the exact header, action, card and settlement variants. Current stats report import counts and format detection only; no win-rate, rake, EV or HUD claims.

## Sources

- WPN hand-history setup and local export path: https://kb.holdemmanager.com/knowledge-base/article/wpn-winning-poker-network
- WPN export files may be UTF-16 and paths vary by skin/client: https://solvepoker.app/poker-hand-history-files
