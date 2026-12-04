# AVION Engineering Documentation

**AVION — Aerospace Vehicle Intelligence and Operations Network**  
Engineering documentation baseline, revision **0.1**, dated **2026-12-03**.

This repository is currently documentation-only. The baseline defines a ground-first, advisory-only spacecraft health intelligence system, with future onboard-compatible deployment considered as a design constraint. It does not claim flight qualification, mission readiness, or formal ECSS certification.

## Document set

| ID | Document | Revision | Link |
|---|---|---:|---|
| AVION-SYS-REQ-001 | System Requirements Specification | 0.1 | [System requirements](docs/engineering/AVION-SYS-REQ-001-system-requirements.md) |
| AVION-CONOPS-001 | Concept of Operations | 0.1 | [CONOPS](docs/engineering/AVION-CONOPS-001-conops.md) |
| AVION-TA-001 | Technology and Gap Assessment | 0.1 | [Technology assessment](docs/engineering/AVION-TA-001-technology-assessment.md) |
| AVION-SAD-001 | System Architecture Document | 0.1 | [Architecture](docs/engineering/AVION-SAD-001-architecture.md) |
| AVION-ICD-001 | Interface Control Document | 0.1 | [ICD](docs/engineering/AVION-ICD-001-icd.md) |
| AVION-SW-REQ-001 | Software Requirements Specification | 0.1 | [Software requirements](docs/engineering/AVION-SW-REQ-001-software-requirements.md) |
| AVION-PHY-001 | Physics Model Specification | 0.1 | [Physics model](docs/engineering/AVION-PHY-001-physics-model.md) |
| AVION-AD-001 | Anomaly Detection Specification | 0.1 | [Anomaly detection](docs/engineering/AVION-AD-001-anomaly-detection.md) |
| AVION-FD-001 | Fault Diagnosis Specification | 0.1 | [Fault diagnosis](docs/engineering/AVION-FD-001-fault-diagnosis.md) |
| AVION-HA-001 | Health Assessment Specification | 0.1 | [Health assessment](docs/engineering/AVION-HA-001-health-assessment.md) |
| AVION-VVP-001 | Verification and Validation Plan | 0.1 | [V&V plan](docs/engineering/AVION-VVP-001-vv-plan.md) |
| AVION-TST-001 | Test Specifications and Case Templates | 0.1 | [Test specifications](docs/engineering/AVION-TST-001-test-specifications.md) |
| AVION-RTM-001 | Requirements Traceability Matrix | 0.1 | [RTM](docs/engineering/AVION-RTM-001-traceability-matrix.md) |
| AVION-PMP-001 | Project Development and Milestone Plan | 0.1 | [Milestone plan](docs/engineering/AVION-PMP-001-development-plan.md) |
| AVION-RSK-001 | Risk Register | 0.1 | [Risk register](docs/engineering/AVION-RSK-001-risk-register.md) |
| AVION-STD-001 | Standards Tailoring and Compliance Matrix | 0.1 | [Standards matrix](docs/engineering/AVION-STD-001-standards-matrix.md) |
| AVION-CMP-001 | Configuration Management Plan | 0.1 | [Configuration management](docs/engineering/AVION-CMP-001-configuration-management.md) |
| AVION-SPA-001 | Software Product Assurance and Security Plan | 0.1 | [SPA & security](docs/engineering/AVION-SPA-001-spa-security-plan.md) |
| AVION-3P-001 | Third-Party Software and License Register | 0.1 | [Third-party register](docs/engineering/AVION-3P-001-third-party-register.md) |

Reusable forms: [Requirement record](docs/templates/requirement-record.md), [Test case](docs/templates/test-case.md), [Review record](docs/templates/review-record.md).

## Document and requirement conventions

Document IDs are immutable `AVION-{DISCIPLINE}-{NNN}` identifiers; filenames begin with that ID. Revisions use `0.x` for draft baseline and `1.0+` after project approval. Every document carries its ID, revision, status, owner, and effective date. Requirements use immutable `AV-SYS-NNN` and `AV-SW-NNN` IDs, priorities `P1` (essential), `P2` (important), `P3` (desirable), a verification method, measurable acceptance criteria, implementation component, and test case. Changes retain IDs; retired requirements are marked retired, never reused.

Verification methods: **T** test, **A** analysis, **I** inspection, **D** demonstration. `TBD` means a decision or value is not yet established; `ASSUMPTION` means a working premise requiring confirmation; `TARGET—UNVERIFIED` means a proposed measurable target without validation evidence. Traceability must be maintained bidirectionally in the RTM.

## Scope and status

This baseline is an initial engineering proposal, not approved mission requirements. No flight hardware, command uplink, autonomous control action, safety criticality classification, spacecraft interface dataset, or flight qualification evidence is assumed. Project owner approval is required for TBDs identified in the system requirements, plan, risk, standards, and assurance documents.

## Engineering workflow

Requirements changes flow through review and impact analysis; accepted revisions update the source requirement and RTM together. Each milestone has defined outputs, test cases, and exit criteria in the development plan. Verification evidence and review decisions are configuration controlled. See [configuration management plan](docs/engineering/AVION-CMP-001-configuration-management.md) and [V&V plan](docs/engineering/AVION-VVP-001-vv-plan.md).

## Python skeleton

The M0 Python skeleton is intentionally limited to executable architecture boundaries:

- `avion.core.models` defines transport-neutral telemetry, evidence, and advisory contracts.
- `avion.core.ports` exposes read-only telemetry and advisory-analysis protocols.
- `avion.core.registry` allows adapters and analyzers to be registered without coupling the core to a mission.
- `avion.plugins.eps` reserves the first subsystem plugin without making EPS semantics a core dependency.

## Local environment

Requirements: Python 3.12 and [uv](https://docs.astral.sh/uv/). Run `make install` once, then use:

- `make run` for the core CLI smoke path.
- `make web` for the FastAPI/Jinja operator UI at `http://127.0.0.1:8000`.
- `make test` for the test suite.

Copy `.env.example` to `.env` only when overrides are needed. For an isolated container run, use `make docker-up`; Docker Compose builds and starts the same application with a read-only, non-commanding service boundary. The Docker image runs as a non-root user.

The M0 UI is intentionally an honest shell: datasets, analysis runs, and advisories are visible as future workspaces, but no data or health result is simulated. There is no live telemetry, spacecraft commanding, or flight functionality.

## M0 baseline records

- [Approved M0 scope](docs/engineering/AVION-SCP-001-approved-scope.md)
- [BIRDS EPS dataset assessment](docs/engineering/AVION-DATA-001-birds-eps-assessment.md)
- [M0 baseline audit](docs/engineering/AVION-AUD-001-m0-baseline-audit.md)
- [M0 review and M1 entry package](docs/engineering/AVION-BLR-001-m0-review-package.md)

Run `make baseline` to check document-control IDs, internal links, and the baseline
engineering document set.
