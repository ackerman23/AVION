# PR #21: Bounded replay and run manifest
Merged: 2026-12-05 | Issues: #11

**Goal:** Replay a bounded row interval and record exactly what was used.
**Done:**
- `ReplayRequest`, deterministic run ID and identity hashes
- JSON manifest with source commit/hash, rows, quality counts and evidence references
- `avion replay-birds` and `make replay-birds`

**Not done / gaps:** manifest orders evidence references as text (`row-10` before `row-2`); changing it would change run IDs.
**Next:** evidence review UI (#12).
