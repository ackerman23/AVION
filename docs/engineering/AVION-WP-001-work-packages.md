> **Document control**
> Document ID: AVION-WP-001 | Revision: 0.1 | Status: Draft for owner review
> Owner: AVION Project Lead | Effective date: 2026-12-04
> Change authority: Project Owner | Classification: Internal project engineering

# Work Packages

Work packages (WP) group GitHub issues into deliverable units with an explicit
exit check. Scope is defined by AVION-SCP-001. Nothing here is complete until its
exit check passes and the owner accepts it.

## 1. Overview

| WP | Name | Issues | Depends on | Exit check |
|----|------|--------|-----------|-----------|
| WP-0.1 | Governance and baseline | #1, #3, #4, #6 | none | Records committed and reviewed; CI green on `main`; branch protection decided; M1 owners assigned |
| WP-0.2 | Reference data assessment | #5 | WP-0.1 | BIRDS assessment corrected, time semantics and labeling protocol decided |
| WP-0.3 | Platform foundation | #2, #8 | none | Container healthy; UI shell shows honest unavailable states; keyboard and 320 px verified |
| WP-1.1 | Core data contracts | #9 | WP-0.2 | Canonical observation time and units model accepted; contract tests pass |
| WP-1.2 | BIRDS/EPS ingestion | #10 | WP-1.1 | Dataset import with hash, quality report and no data mutation |
| WP-1.3 | Replay and run manifest | #11 | WP-1.2 | Bounded replay produces a manifest with evidence references and hashes |
| WP-1.4 | Evidence review UI | #12 | WP-0.3, WP-1.3 | Dataset, quality, replay and evidence pages use real data; no fault or health claims |
| WP-X | Extension path | #13 | WP-1.1 | Documented and tested plugin path for a second subsystem (e.g. thermal) |
| WP-1.5 | Operator validation | #17 | WP-1.4 | Real operator/engineer feedback records whether the evidence workflow is useful |
| WP-2.1 | Yamcs read-only replay | #25 | WP-1.4 | Representative XTCE/Parameter Archive fixture replayed; no command route |
| WP-2.2 | CSV portability | #26 | WP-2.1 | Mapping, units, time basis and row provenance demonstrated |
| WP-2.3 | Second mission gate | #27 | #17, WP-2.1 | OPS-SAT or replacement source accepted/rejected with immutable assessment |

## 1.1 Current implementation status

The first implementation slice is complete through WP-1.4:

- **WP-1.1 / #9:** canonical observations, relative and absolute time, quality and provenance.
- **WP-1.2 / #10:** read-only BIRDS EPS workbook import, source hashes and quality reports.
- **WP-1.3 / #11:** bounded replay and reproducible run manifests.
- **WP-1.4 / #12:** source-bound dataset, replay and evidence UI.
- **WP-X / #13:** plugin registry, thermal stub and architecture boundary guide.
- **Governance / #1:** branch protection, baseline CI and contribution rules.

This implementation does not add detection, diagnosis, health or prognostic analysis.
It proves the evidence-first foundation and should not be described as an operating
health-monitoring product.

## 2. M0 packages

### WP-0.1 Governance and baseline
- Commit and open a PR for the current uncommitted records.
- Verify `baseline.yml` on GitHub; decide branch protection (#1).
- Record the M0 review decision, M1 owners and dates (#4).
- Replace the shallow audit with a requirement-to-test check (#6).

### WP-0.2 Reference data assessment
- Correct UGUISU missing-cell statement (10 April 2021 sheet has 10 blank cells).
- Decide how relative `Time Stamp` seconds map to canonical event time.
- Define the labeling protocol, given no per-record fault labels exist.

### WP-0.3 Platform foundation
- Keep container pinned, read-only and healthy (#2).
- UI foundation (#8): remove hard-coded zeros, add unavailable states, verify
  focus, 320 px width and 200% zoom, keep shared UI subsystem-neutral.

## 3. M1 packages (to be issued after M0 review)

- **WP-1.1** (#9) Observation time model, units, quality flags; contract tests.
- **WP-1.2** (#10) Read-only BIRDS adapter, import hashing, blank and header-typo handling.
- **WP-1.3** (#11) Replay of a bounded interval; run manifest with inputs, versions, hashes.
- **WP-1.4** (#12) Dataset, quality, run and evidence pages backed by real data.
- **WP-1.5** (#17) Operator/engineer validation before detection or prediction work.
- **WP-X** (#13) Plugin guide and a stub second subsystem proving no core redesign.

## 4. Rules

- Advisory-only: no command or actuation path in any package.
- No operational health or fault claims without a labeled evaluation basis.
- Each package closes only with its exit check and owner acceptance.
