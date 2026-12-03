> **Document control**  
> Document ID: AVION-SW-REQ-001 | Revision: 0.1 | Status: Baseline / Draft for project review  
> Owner: AVION Systems Engineering | Effective date: 2026-12-03  
> Change authority: Project Lead (TBD) | Classification: Internal project engineering

# Software Requirements Specification

## 1. Scope

Software requirements allocate AV-SYS requirements to deployable logical components. Component boundaries are provisional pending architecture review. System acceptance remains controlled by AVION-SYS-REQ-001.

## 2. Software requirements

| ID | Requirement | Priority | Verification | Measurable acceptance | Component | Test |
|---|---|---|---|---|---|---|
| AV-SW-001 | Adapter shall normalize an approved source record into the canonical observation contract while retaining raw provenance. | P1 | T | 100% of valid fixture records map to expected fields; invalid records emit reason-coded rejects. | Ingest Adapter | SW-TC-001 |
| AV-SW-002 | Quality monitor shall flag missing, stale, invalid, and time-misaligned observations. | P1 | T | Each injected condition yields its corresponding flag in the result. | Quality Monitor | SW-TC-002 |
| AV-SW-003 | Yamcs connector shall consume a selected read-only archive/replay interface and report connection/schema errors. | P1 | T/D | Fixture archive replay matches expected timestamps and parameters; no write/command operation is invoked. | Yamcs Connector | SW-TC-003 |
| AV-SW-004 | Physics service shall return residual, units, validity, uncertainty, and model version for each evaluated point. | P1 | T/A | Hand-calculated fixtures match within documented numerical tolerance; invalid-domain fixture returns invalid applicability. | Physics Service | SW-TC-004 |
| AV-SW-005 | Anomaly service shall emit score, alert state, evidence interval, detector version, and calibration reference. | P1 | T | Output schema is complete for nominal, anomalous, and insufficient-data fixtures. | Anomaly Service | SW-TC-005 |
| AV-SW-006 | Diagnosis service shall rank hypotheses and preserve supporting and contradicting evidence links. | P1 | T | Labeled fixture produces expected top-k or unresolved outcome; all links resolve. | Diagnosis Service | SW-TC-006 |
| AV-SW-007 | Health service shall synthesize state/trend with confidence, evidence, applicability and limitations. | P1 | T | Schema-complete outputs for healthy, degraded, unknown and conflicting-evidence cases. | Health Service | SW-TC-007 |
| AV-SW-008 | Prognostics service shall abstain when model applicability or data sufficiency criteria fail. | P2 | T | Out-of-domain and insufficient-data fixtures return `not_estimable` with reason. | Prognostics Service | SW-TC-008 |
| AV-SW-009 | Deployment configuration shall expose no spacecraft command transmit endpoint or credentials. | P1 | I/T | Configuration and dependency inspection show no enabled uplink; negative test confirms command route absent. | Deployment Boundary | SW-TC-009 |
| AV-SW-010 | Run manifest shall identify code, model, config, dataset and schema versions by immutable identifiers or hashes. | P1 | T | Incomplete manifest blocks result publication; complete manifest reproduces run identity. | Provenance Service | SW-TC-010 |
| AV-SW-011 | Model export pipeline shall compare PyTorch and ONNX Runtime outputs on a frozen validation set before release. | P2 | T | Parity report records max/mean deviation and pass/fail against model-specific approved tolerance (TBD). | Model Packaging | SW-TC-011 |
| AV-SW-012 | User-facing results shall distinguish measured evidence from inferred hypotheses and predictions. | P1 | I/T | Review of all output types identifies evidence provenance and labels inference/prediction with uncertainty. | Presentation/API | SW-TC-012 |

## 3. Design constraints

Use Yamcs for telemetry infrastructure where selected; evaluate OpenC3 COSMOS and Open MCT for existing mission-control and visualization capabilities; use PyTorch for training and ONNX Runtime for portable inference where suitable; consider NASA cFS only as future integration environment. CCSDS, PUS and XTCE applicability is profile-dependent. No tool choice asserts flight qualification.

## 4. Traceability

Allocation and verification links are in AVION-RTM-001. Software tests use AVION-TST-001 templates and must state exact build, model, configuration, and dataset versions.
