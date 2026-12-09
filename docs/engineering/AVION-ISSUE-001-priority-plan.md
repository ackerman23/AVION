> **Document control**
>
> Document ID: AVION-ISSUE-001 | Revision: 1.0 | Status: Proposed
> Owner: AVION Project Lead | Effective date: 2026-12-09
> Change authority: Project Owner | Classification: Internal project engineering

# GitHub Issue Priority Plan

## 1. Priority order

| Rank | Issue | Proposed priority | Reason |
|---:|---|---|---|
| 1 | #25 Yamcs archive adapter | P1 / Next | Proves one live archive-style source and read-only replay |
| 2 | #17 Operator usefulness validation | P1 / Stop-go | Determines whether the evidence workflow is worth continuing |
| 3 | #26 Generic CSV adapter | P2 / After Yamcs | Cheap portable ingestion boundary for exports and fixtures |
| 4 | #27 OPS-SAT re-entry assessment | P2 / Second-source gate | Candidate for a second mission, not a commitment |
| 5 | #28 FUNcube-1 snapshot adapter | P3 / Deferred | Snapshot and orbit enrichment add complexity and terms review |
| 6 | #24 Thermal evidence plugin | P3 / Deferred | Needs reviewed equations and validated data |
| 7 | #29 ADCS plugin boundary | P3 / Deferred | Needs attitude data and validation basis |

Issue #25 must remain read-only and should not gain command, link or uplink scope.
Issue #17 must not introduce fault-detection acceptance claims.

## 2. Proposed issue title changes

- #25: `P1: Add a read-only Yamcs archive replay adapter`
- #26: `P2: Add a generic CSV telemetry adapter`
- #27: `P2: Assess OPS-SAT re-entry for the second-source gate`
- #28: `P3: Add a FUNcube-1 snapshot adapter after source assessment`
- #24: `P3: Add a thermal evidence plugin only after a validation basis`
- #29: `P3: Add an ADCS evidence boundary only after a validation basis`

## 3. Proposed labels

Use labels as available:

- P1: `priority:p1`
- P2: `priority:p2`
- P3: `priority:p3`
- Architecture: `ground-integration`, `replay`, `read-only`
- Validation: `operator-validation`, `stop-go`

The exact label names depend on repository label configuration.

## 4. Issue relationships

```text
#25 -> #17
#26 -> #25
#27 -> #17
#27 -> #26 (optional cross-source fixture support)
#28/#24/#29 -> owner-approved data and validation basis
```

## 5. GitHub update availability

This environment has neither `gh` nor a GitHub API token. The priority changes are
therefore tracked in this repository but not applied directly to GitHub. Repository
owner authentication is required before live issue metadata can be changed.
