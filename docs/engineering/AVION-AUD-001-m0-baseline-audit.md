> **Document control**
>
> Document ID: AVION-AUD-001 | Revision: 0.1 | Status: Baseline / Draft for project review
> Owner: AVION Systems Engineering | Effective date: 2026-12-04
> Change authority: Project Lead (TBD) | Classification: Internal project engineering

# M0 Baseline Requirements and Traceability Audit

## 1. Scope

This audit assesses the M0 documents for document control, internal links, duplicate
document IDs, requirement/source consistency, component allocations, and test links.

## 2. Findings

| Finding | Classification | Disposition |
|---|---|---|
| The baseline had no BIRDS data-source record. | Gap | Closed by `AVION-DATA-001-birds-eps-assessment.md` |
| The scope decision was present as draft guidance but not an approval record. | Gap | Closed by `AVION-SCP-001-approved-scope.md` |
| Repository branch/release controls were not machine-enforced. | Gap | Baseline workflow and check added; branch protection remains a project-owner setting |
| Duplicate IDs and broken internal links had no automated check. | Gap | Closed by `scripts/check_baseline.py` and CI workflow |
| Change and deviation forms were not present. | Gap | Change-request and deviation templates added |
| The project Python floor did not consistently state 3.12. | Inconsistency | Update to Python 3.12 in project metadata |
| Acceptance values for scale, safety classification, detection/diagnosis thresholds, edge profile, and mission interfaces remain TBD. | Baseline TBD | Open M1/M2 decision actions; not silently converted to final values |

## 3. Traceability disposition

Every active `AV-SYS-NNN` entry in the RTM maps to an `AV-SW-NNN` allocation where
applicable, an architecture component, and a system test. Every reverse `AV-SW-NNN`
entry maps to a parent requirement, component, and software test.

No requirement ID reuse or duplicate software allocation was introduced by this audit.
Final M1 review remains required before requirements are marked Approved.

## 4. Open actions

| Action | Owner | Target | Closure evidence |
|---|---|---|---|
| Approve branch protection and named review roles | Project Lead | M1 start | Repository settings and access record |
| Resolve dataset absolute-time semantics | Data/Algorithm Lead | M1 data baseline | BIRDS ingestion mapping and source evidence |
| Establish synthetic/fault label protocol | Algorithm Lead | M1 data baseline | Reviewed label schema and scenario set |
| Approve workload and performance targets | Systems Engineering | M1 exit | Updated SYS/SW requirements and RTM |
