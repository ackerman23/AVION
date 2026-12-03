> **Document control**  
> Document ID: AVION-TA-001 | Revision: 0.1 | Status: Baseline / Draft for project review  
> Owner: AVION Systems Engineering | Effective date: 2026-12-03  
> Change authority: Project Lead (TBD) | Classification: Internal project engineering

# Technology and Gap Assessment

## 1. Purpose

This assessment allocates capabilities to established tools where practical and identifies decisions requiring prototypes. It is not a vendor selection approval or certification assessment.

## 2. Candidate allocation

| Capability | Candidate | Baseline position | Gap / decision |
|---|---|---|---|
| Telemetry ingestion, archive, MDB, replay | Yamcs | Reuse as primary telemetry infrastructure; evaluate supported interfaces and deployment. | Confirm version, operations model, access controls, XTCE subset, data scale, and plugin needs. |
| Telemetry/command database exchange | CCSDS/OMG XTCE | Use as exchange format for parameter/container definitions when applicable. | XTCE is database exchange, not a wire protocol; define version and unsupported feature handling. |
| Space packet and packet service semantics | CCSDS Space Packet Protocol; PUS | Apply only to mission interfaces/profile. | Mission-specific PUS edition/profile and packet conventions TBD. |
| Mission operations UI | OpenC3 COSMOS; Open MCT | Evaluate and reuse where their existing telemetry, displays, procedures, or visualization fit. | Compare interoperability, operational workflow, security, licensing, extension burden; do not rebuild equivalents without gap rationale. |
| Future flight software integration | NASA cFS | Future integration/simulation environment, not part of current ground baseline. | Select target release/platform and define adapter/simulation boundary when onboard scope is approved. |
| ML training | PyTorch | Candidate training framework for learned detectors/classifiers. | Model governance, deterministic builds, dataset lineage, export compatibility. |
| Inference/runtime | ONNX Runtime | Candidate portable inference runtime, especially for edge packaging. | Verify operator coverage, numerical parity, hardware providers, resource profile. |
| Physics and analytics | AVION-owned component | Develop domain models, residuals, reasoning and health synthesis. | Need validated models, telemetry semantics, labeled scenarios, explainability evaluation. |

## 3. Gaps and closure actions

GAP-01: no mission data/schema supplied. Close with an approved representative dataset and XTCE/MDB. GAP-02: no validated fault/nominal labels. Close with domain-reviewed scenario set and labeling protocol. GAP-03: quantitative success/latency/scale targets absent. Close via workload definition. GAP-04: no edge target profile. Close when onboard-compatible deployment is scheduled. GAP-05: security and assurance classification absent. Close through project tailoring review. GAP-06: candidate product versions/licenses have not been pinned; see third-party register.

## 4. Evaluation criteria

Prototype against reproducible scenarios: metadata fidelity; replayability; integration effort; unsupported format visibility; evidence and provenance; access boundary; deployability; testability; licensing and maintenance; operator usability. Selection decisions are recorded in configuration-controlled review minutes. No choice in this assessment implies flight qualification or endorsement by a standard body.
