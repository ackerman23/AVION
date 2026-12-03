> **Document control**  
> Document ID: AVION-TST-001 | Revision: 0.1 | Status: Baseline / Draft for project review  
> Owner: AVION Systems Engineering | Effective date: 2026-12-03  
> Change authority: Project Lead (TBD) | Classification: Internal project engineering

# Test Specifications and Test Case Templates

## 1. Test management

Test IDs are immutable `SYS-TC-NNN` or `SW-TC-NNN`. Record procedure revision, requirement links, environment, input data/version, expected result, actual result, evidence, verdict, deviations, tester, reviewer, date, and software/model/configuration hashes. Templates are in `docs/templates/test-case.md`.

## 2. Baseline system cases

| Test ID | Purpose / stimulus | Pass criteria | Requirement |
|---|---|---|---|
| SYS-TC-001 | Ingest 10,000 valid records with source IDs; include malformed records. | Valid count/provenance exact; rejects counted. | AV-SYS-001 |
| SYS-TC-002 | Round-trip unit, quality, time basis; omit fields in separate cases. | Present metadata unchanged; absence surfaced. | AV-SYS-002 |
| SYS-TC-003 | Load representative XTCE/MDB in Yamcs; inspect unsupported mapping. | Loads selected supported fixture; gaps enumerated. | AV-SYS-003 |
| SYS-TC-004 | Compare physics residual to hand-computed cases; test out-of-domain. | Match approved tolerance; validity/uncertainty populated; abstain outside domain. | AV-SYS-004 |
| SYS-TC-005 | Run frozen nominal/anomaly fixtures. | Alert includes interval, evidence, version and score; metrics reported; numeric target TBD. | AV-SYS-005 |
| SYS-TC-006 | Run labeled cross-subsystem scenarios, including ambiguity. | Correct cause in top-3 or unresolved; evidence links resolve. | AV-SYS-006 |
| SYS-TC-007 | Run healthy/degraded/unknown/conflict scenarios. | State and required evidence/context fields present. | AV-SYS-007 |
| SYS-TC-008 | Run prognostic in-domain and insufficient/out-of-domain cases. | Conditional forecast with uncertainty or explicit not-estimable. | AV-SYS-008 |
| SYS-TC-009 | Inspect deployment and attempt prohibited command-route access. | No endpoint/credentials/path; attempt rejected and audited. | AV-SYS-009 |
| SYS-TC-010 | Replay complete and incomplete manifests. | Complete provenance emitted; incomplete result publication blocked. | AV-SYS-010 |
| SYS-TC-011 | Assess packaging against declared future edge profile. | Dependency/resource/interface report complete; profile TBD if not selected. | AV-SYS-011 |
| SYS-TC-012 | Inject missing, stale, invalid, misaligned telemetry. | Each condition visible and excluded/degraded appropriately. | AV-SYS-012 |
| SYS-TC-013 | Repeat fixed replay under pinned environment. | Discrete outputs exact; numerical outputs within approved tolerance. | AV-SYS-013 |
| SYS-TC-014 | Validate packet/PUS metadata mapping where supplied. | Identity/service fields preserved; profile gaps reported. | AV-SYS-014 |
| SYS-TC-015 | Audit requirement/component/test cross-links. | Every active requirement has component/test; all test links resolve. | AV-SYS-015 |

## 3. Software case allocation

| Test ID | Purpose / stimulus | Pass criteria | Requirement |
|---|---|---|---|
| SW-TC-001 | Normalize valid and malformed source records. | Expected fields and provenance retained; rejects reason-coded. | AV-SW-001 |
| SW-TC-002 | Inject each quality condition. | Correct quality flag emitted. | AV-SW-002 |
| SW-TC-003 | Replay selected Yamcs fixture. | Expected parameter/time sequence received; no write operation. | AV-SW-003 |
| SW-TC-004 | Check hand-computable model cases and invalid domain. | Within approved tolerance; invalid case abstains. | AV-SW-004 |
| SW-TC-005 | Run nominal, anomalous and insufficient-data fixtures. | Required fields present for each outcome. | AV-SW-005 |
| SW-TC-006 | Run labeled and ambiguous diagnosis cases. | Expected top-k or unresolved; evidence links resolve. | AV-SW-006 |
| SW-TC-007 | Run healthy, degraded, unknown and conflicting inputs. | Required assessment fields present in all cases. | AV-SW-007 |
| SW-TC-008 | Run insufficient-data and out-of-domain prognosis. | `not_estimable` and reason returned. | AV-SW-008 |
| SW-TC-009 | Inspect configuration and probe command route. | No enabled route or credentials; attempt rejected. | AV-SW-009 |
| SW-TC-010 | Submit incomplete and complete run manifests. | Incomplete blocked; complete identity recorded. | AV-SW-010 |
| SW-TC-011 | Compare PyTorch and ONNX Runtime on frozen set. | Deviation report produced and assessed against approved tolerance. | AV-SW-011 |
| SW-TC-012 | Review result serialization for evidence and inference labels. | Observations, inferences and forecasts distinguishable with provenance. | AV-SW-012 |

Detailed procedures are instantiated from the test template after implementation components and environments are approved. No application functionality is implemented by this documentation baseline.
