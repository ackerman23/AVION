> **Document control**
>
> Document ID: AVION-BLR-001 | Revision: 0.1 | Status: Baseline / Draft for project review
> Owner: AVION Project Lead | Effective date: 2026-12-04
> Change authority: Project Owner | Classification: Internal project engineering

# M0 Baseline Review and M1 Entry Package

## 1. Scope summary

AVION is a mission-generic, ground-first, advisory-only framework. The approved
reference vertical slice is a BIRDS-style EPS plugin. It excludes command uplink,
live spacecraft integration, hardware-in-the-loop MVP dependency, flight qualification,
and formal certification claims.

## 2. Novelty and assumptions

- Evidence-first offline/replay is the first product behavior.
- A mission-neutral core will support plugins for telemetry, physics, anomaly,
  diagnosis, health, and prognostics.
- Read-only Yamcs/MDB integration is a future M2 decision, not an M0 implementation
  claim.
- BIRDS provides public EPS reference data, not confirmed mission labels or a
  mission interface.

## 3. Candidate M1 stakeholders and workflow

Representative users: spacecraft systems engineer, operations analyst, data/integration
engineer, algorithm developer, product assurance/security reviewer.

Candidate workflow: select controlled data -> inspect quality -> normalize telemetry
-> run pilot residual/detection evidence -> review limitations -> export reproducible
advisory record.

## 4. Open M1 decisions

| Decision | Proposed owner | Target |
|---|---|---|
| First use-case and stakeholder set | Project Lead / Operations Lead | M1 week 1 |
| BIRDS revision, data ingestion, and label protocol | Data/Algorithm Lead | M1 week 2 |
| Workload, latency, throughput, scale, and retention targets | Systems Engineering | M1 week 3 |
| Mission safety/assurance classification | Project Lead / PA | M1 week 2 |
| CCSDS/PUS/XTCE and telemetry platform profile | Interface Owner | M1/M2 boundary |

## 5. M1 entry criteria

- This M0 package is accepted or accepted with recorded actions.
- M1 owners and target dates are assigned.
- EPS remains a reference vertical slice, not a core dependency.
- Representative data source/license and label protocol are selected.
- P1 acceptance values are measurable or explicitly moved to rework.

## 6. M1 exit criteria

- CONOPS, stakeholders, scenarios, workload, and performance targets are approved.
- Updated SYS/SW requirements and RTM have no unresolved P1 ambiguity.
- Representative fixture and label sources are configuration-controlled.
- Data-source, safety, interface, and risk decisions are recorded.

## 7. M0 decision

Recommendation: **Accept with actions**. The scope and BIRDS assessment are sufficient
to begin M1 planning. M1 implementation shall not begin until open M1 entry actions
are assigned and the project owner records acceptance or approved deviations.
