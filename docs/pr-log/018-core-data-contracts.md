# PR #18: Core data contracts
Merged: 2026-12-04 | Issues: #9

**Goal:** Define the canonical telemetry and provenance contracts.
**Done:**
- Added absolute, relative and unresolved observation times.
- Added immutable source references.
- Made provenance mandatory and validated source locations.
- Added quality flags for missing, duplicate and misaligned time.

**Not done / gaps:** No workbook normalization or storage was added.
**Next:** Implement the BIRDS workbook adapter (#10).
