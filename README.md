# AVION

<div align="center">

**Aerospace Vehicle Intelligence and Operations Network**

An open engineering framework for reproducible, evidence-backed spacecraft health analysis.

[![Baseline](https://github.com/ackerman23/AVION/actions/workflows/baseline.yml/badge.svg)](https://github.com/ackerman23/AVION/actions/workflows/baseline.yml)
[![Python 3.12](https://img.shields.io/badge/python-3.12-315f66)](https://www.python.org/downloads/)
[![License](https://img.shields.io/badge/license-Apache%202.0-315f66)](LICENSE)

</div>

---

AVION is a ground-first, **advisory-only** workspace for evaluating spacecraft telemetry without coupling analysis to commanding. It combines an explicit data contract, adapter boundaries, a small operator interface, and an engineering baseline for requirements, architecture, verification, security, and configuration control.

> AVION is an engineering baseline, not flight-qualified software. It does not ingest live mission telemetry, issue commands, or assert spacecraft health without reviewed evidence.

## Current capabilities

- Typed telemetry, evidence, and advisory records with validation.
- Pluggable telemetry adapters and analyzers with a mission-independent core.
- A read-only BIRDS EPS workbook adapter with provenance and integrity checks.
- A responsive FastAPI/Jinja workspace with explicit empty states.
- Containerized local development running as a non-root user.
- Controlled engineering documents and baseline checks.

```mermaid
flowchart LR
    A["Telemetry source"] --> B["Adapter"]
    B --> C["Canonical records"]
    C --> D["Analysis plugin"]
    D --> E["Evidence-backed advisory"]
    E --> F["Human review"]
```

## Quick start

Requirements: Python 3.12 and [uv](https://docs.astral.sh/uv/).

```bash
git clone https://github.com/ackerman23/AVION.git
cd AVION
make install
make test
make web
```

Open <http://127.0.0.1:8000>. The UI intentionally does not simulate mission data, completed runs, or health results.

| Command | Purpose |
|---|---|
| `make run` | Run the core CLI smoke path |
| `make web` | Start the FastAPI/Jinja operator UI |
| `make test` | Run the test suite |
| `make baseline` | Check document control and internal links |
| `make docker-up` | Build and run the read-only container service |
| `make sources` | List currently supported replay source wrappers |
| `make replay-birds` | Run the bounded BIRDS workbook replay |
| `make replay-yamcs INSTANCE=... PARAMETER=... START=... STOP=...` | Read a bounded Yamcs Parameter Archive interval |

Copy `.env.example` to `.env` only when local overrides are required.

## Project map

```text
src/avion/
├── core/       Transport-neutral models, ports, and registries
├── plugins/    Mission or subsystem adapters
└── web/        FastAPI application, templates, and styling
docs/
├── engineering/  Controlled architecture and assurance baseline
└── templates/    Reusable engineering records
tests/            Focused core, adapter, architecture, and web tests
```

## Engineering baseline

The baseline documents are maintained as immutable `AVION-{DISCIPLINE}-{NNN}` records with explicit revision and ownership fields.

| Area | Documents |
|---|---|
| Mission intent | [CONOPS](docs/engineering/AVION-CONOPS-001-conops.md), [approved scope](docs/engineering/AVION-SCP-001-approved-scope.md) |
| Requirements | [System](docs/engineering/AVION-SYS-REQ-001-system-requirements.md), [software](docs/engineering/AVION-SW-REQ-001-software-requirements.md), [traceability](docs/engineering/AVION-RTM-001-traceability-matrix.md) |
| Design | [Architecture](docs/engineering/AVION-SAD-001-architecture.md), [interfaces](docs/engineering/AVION-ICD-001-icd.md), [physics](docs/engineering/AVION-PHY-001-physics-model.md) |
| Analysis | [Anomaly detection](docs/engineering/AVION-AD-001-anomaly-detection.md), [fault diagnosis](docs/engineering/AVION-FD-001-fault-diagnosis.md), [health assessment](docs/engineering/AVION-HA-001-health-assessment.md) |
| Assurance | [V&V](docs/engineering/AVION-VVP-001-vv-plan.md), [tests](docs/engineering/AVION-TST-001-test-specifications.md), [security](docs/engineering/AVION-SPA-001-spa-security-plan.md) |
| Control | [Configuration](docs/engineering/AVION-CMP-001-configuration-management.md), [risk](docs/engineering/AVION-RSK-001-risk-register.md), [third parties](docs/engineering/AVION-3P-001-third-party-register.md) |
| M0 records | [Dataset assessment](docs/engineering/AVION-DATA-001-birds-eps-assessment.md), [audit](docs/engineering/AVION-AUD-001-m0-baseline-audit.md), [review package](docs/engineering/AVION-BLR-001-m0-review-package.md) |
| Delivery direction | [Evidence replay direction](docs/engineering/AVION-RD-001-evidence-replay-direction.md), [issue priority plan](docs/engineering/AVION-ISSUE-001-priority-plan.md) |

Reusable forms are available for [requirements](docs/templates/requirement-record.md), [tests](docs/templates/test-case.md), and [reviews](docs/templates/review-record.md).

## Operating boundary

AVION treats spacecraft data as untrusted and analysis output as advisory. Command transmission is outside the application boundary; operator authority, limitations, and evidence provenance remain explicit in every future health workflow.

## Status

Baseline **M0 / 0.1**. The current scope is an executable architecture and controlled documentation baseline. Flight hardware, mission interfaces, validated labels, qualification evidence, and ECSS compliance claims are not assumed.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) and the pull request template. Adapter,
plugin and source-data changes require focused tests, license review and owner
approval through a pull request.

## License

AVION is licensed under the [Apache License 2.0](LICENSE). Third-party source data and dependencies retain their respective licenses and notices.
