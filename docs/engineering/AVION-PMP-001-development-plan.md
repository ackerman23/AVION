> **Document control**  
> Document ID: AVION-PMP-001 | Revision: 0.1 | Status: Baseline / Draft for project review  
> Owner: AVION Systems Engineering | Effective date: 2026-12-03  
> Change authority: Project Lead (TBD) | Classification: Internal project engineering

# Project Development and Milestone Plan

## 1. Planning basis

The plan uses M0 as project/documentation baseline and M1–M8 as eight development milestones, resolving the phrase “eight development milestones, M0–M8.” Dates, staffing, budget, target mission, and review authorities are TBD. Milestone exits require recorded evidence and approval by the project lead and designated technical reviewers.

## 2. Milestones

| Milestone | Objective and deliverables | Test cases | Exit criteria |
|---|---|---|---|
| M0 — Engineering baseline | Document set v0.1; IDs, assumptions, TBD register, initial RTM, risk and standards tailoring. | SYS-TC-015 (document/link audit) | All 19 requested documents indexed; identifiers and links resolve; owner accepts baseline scope. |
| M1 — Mission/use-case definition | Approved CONOPS, stakeholders, data source, scenarios, measurable workload/performance targets, updated SYS/SW requirements. | SYS-TC-001/002/012 on representative fixtures; scenario walkthrough | P1 requirements have approved measurable acceptance; TBD owners/dates assigned. |
| M2 — Data and telemetry foundation | Yamcs integration decision, sample MDB/XTCE, ICD schemas, read-only ingestion/replay adapter. | SYS-TC-001/002/003/014; SW-TC-001/002/003 | Data lineage and metadata mappings demonstrated; unsupported constructs visible; no command route. |
| M3 — Physics-informed feature baseline | Selected physics model records, residual pipeline, validity and uncertainty. | SYS-TC-004; SW-TC-004 | Independent hand-calculation and domain review pass for approved model set; applicability limits documented. |
| M4 — Anomaly detection baseline | Detector comparison, frozen development/calibration/test sets, model cards, baseline thresholds. | SYS-TC-005; SW-TC-005/011 | Approved metrics/thresholds met on held-out set or scope deferred; outputs explainable and reproducible. |
| M5 — Diagnosis and health baseline | Cross-subsystem evidence model, ranked hypotheses, explainable health and prognostics abstention rules. | SYS-TC-006/007/008; SW-TC-006/007/008/012 | Domain-reviewed scenarios pass approved measures; unresolved/conflict states work; prognostics limits explicit. |
| M6 — Integrated ground system | End-to-end replay, analyst presentation integration decision, audit/provenance, robustness/security review. | SYS-TC-001…010, 012…015 | Integration, degradation, no-command boundary, reproducibility, and security findings dispositioned. |
| M7 — Ground advisory acceptance | Independent V&V, operator evaluation, controlled release package, assurance and license review. | Full approved system/software regression | All P1 verified; acceptance scenarios pass; no open critical defects; deviations approved; baseline released. |
| M8 — Portability and future integration assessment | Ground-to-edge packaging profile; PyTorch/ONNX parity; cFS simulation/interface study; future scope proposal. | SYS-TC-011/013; SW-TC-011 | Portability and resource evidence reviewed; future onboard scope approved or explicitly deferred. No flight qualification claim. |

## 3. Governance

Requirements and design reviews are tailored project reviews inspired by ECSS SRR/PDR/CDR/QR/ORR concepts; titles do not assert formal review compliance. Changes to accepted baseline require change request, impact assessment, review, and synchronized updates to RTM/tests. Schedule and acceptance authorities are TBD.
