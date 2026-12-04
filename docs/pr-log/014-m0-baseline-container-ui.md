# PR #14: M0 baseline, container, UI foundation
Merged: 2026-12-04 | Issues: #1, #3, #4, #5, #6, #8 (all still open)

**Goal:** Record the approved scope and stabilize the platform before real work.
**Done:**
- Approved scope, BIRDS assessment, audit, review package, work packages (AVION-WP-001)
- `make baseline` doc check and CI workflow
- Exact dependency pins, Python 3.12 only, digest-pinned read-only container (port 8001)
- Minimal UI redesign and `avion-ui` skill
- M1 issues #9-#13

**Not done / gaps:**
- BIRDS assessment wrongly says UGUISU has no blank cells; time mapping and labeling undecided
- Audit check is shallow (no requirement-to-test link check)
- CI not yet confirmed on GitHub; UI shows hard-coded zeros

**Next:** fix BIRDS assessment (#5), decide time mapping (unblocks #9), strengthen audit (#6).
