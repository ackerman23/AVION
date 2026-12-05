# PR #19: BIRDS workbook importer
Merged: 2026-12-05 | Issues: #10

**Goal:** Turn a real BIRDS workbook sheet into canonical observations with provenance.
**Done:**
- Read-only UGUISU/XLSX adapter; raw and converted values kept as separate parameters
- Commit, file SHA-256, sheet and row on every observation
- Blank, duplicate and irregular timestamps reported; blank timestamps become unresolved time
- `make populate-birds` downloads the pinned commit outside Git

**Not done / gaps:** only UGUISU is hash-pinned and validated; RAAVANA, NEPALISAT and TSURU are detected but unvalidated.
**Next:** bounded replay and run manifest (#11).
