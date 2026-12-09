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

## 2.1 Evidence-replay gate

Before M3/M4 analytics, complete:

1. BIRDS/EPS bounded replay with provenance and quality.
2. A Yamcs XTCE/Parameter Archive replay fixture with no command route.
3. A generic source wrapper with the same reviewable manifest shape.
4. Structured review by 2-3 operators or mission engineers.

M3 and later analytics proceed only after `AVION-ISSUE-001` records an accepted
operator need and a data/label basis. The approved alternative is to revise or stop
the project if existing ground systems already satisfy the workflow.

## 3. Illustrative roadmap

The schedule below is a planning assumption for sequencing purposes, not an approved commitment. Calendar dates, staffing, budget, mission data availability, review authorities, and acceptance criteria remain subject to project-owner approval. The implementation starts with replay, data quality, and provenance before anomaly detection or machine learning, so later analytics are built on controlled and reproducible inputs.

```mermaid
gantt
    title AVION Ground-First Development Roadmap
    dateFormat YYYY-MM-DD
    axisFormat %b %Y
    todayMarker off

    section Governance
    M0 - Engineering baseline         :done, m0, 2026-12-01, 14d
    Mission and user approval          :milestone, m1approve, after m1, 0d
    Ground advisory acceptance         :milestone, m7approve, after m7, 0d

    section Definition
    M1 - Mission and use cases         :active, m1, 2026-12-08, 28d
    Representative data and labels     :m1data, 2026-12-15, 35d
    Performance target definition      :m1criteria, 2026-12-22, 21d

    section Foundation
    M2 - Yamcs and telemetry adapter   :m2, after m1, 42d
    Canonical schemas and ICD          :m2schema, after m1, 35d
    Data quality and provenance        :m2quality, after m2schema, 35d

    section Intelligence
    M3 - Physics models and residuals  :m3, after m2, 35d
    M4 - Statistical anomaly baseline  :m4a, after m3, 35d
    ML detector evaluation            :m4b, after m4a, 21d
    M5 - Fault diagnosis               :m5diag, after m4a, 42d
    M5 - Health and prognostics        :m5health, after m5diag, 35d

    section Integration
    M6 - End-to-end ground system      :m6, after m5health, 42d
    Analyst visualization integration  :m6ui, after m2quality, 84d
    Security and robustness review     :m6sec, after m6, 28d

    section Acceptance
    M7 - Independent V&V               :m7, after m6sec, 35d
    Operator evaluation                :m7ops, after m6, 28d
    Controlled release                 :release, after m7, 14d

    section Portability
    M8 - ONNX and edge assessment      :m8, after release, 35d
    Future cFS integration proposal    :m8cfs, after m8, 21d
```

### 3.1 Delivery approach

1. **Define and approve the initial use case.** Select one bounded spacecraft subsystem, representative operator role, telemetry source, scenario set, and measurable acceptance criteria before implementation.
2. **Establish controlled telemetry replay.** Demonstrate Yamcs ingestion or an equivalent read-only adapter, canonical observations, quality flags, unsupported-mapping visibility, and reproducible provenance.
3. **Verify physics before learning.** Implement independently checkable models, residuals, uncertainty, and applicability limits; abstain outside the model envelope.
4. **Introduce statistical detection first.** Compare transparent baselines with learned candidates, using frozen training, calibration, and held-out sets and explicit model governance.
5. **Add diagnosis and health synthesis.** Preserve supporting and contradicting evidence, ranked or unresolved hypotheses, and `unknown`, `conflicting`, and `not_estimable` outcomes.
6. **Validate the integrated advisory workflow.** Exercise end-to-end replay, analyst review, robustness, security isolation, reproducibility, and human-factors acceptance.
7. **Assess portability separately.** Evaluate PyTorch/ONNX parity and future edge or cFS integration as M8 scope without implying flight qualification.

## 4. Governance

Requirements and design reviews are tailored project reviews inspired by ECSS SRR/PDR/CDR/QR/ORR concepts; titles do not assert formal review compliance. Changes to accepted baseline require change request, impact assessment, review, and synchronized updates to RTM/tests. Schedule and acceptance authorities are TBD.
