> **Document control**  
> Document ID: AVION-SAD-001 | Revision: 0.1 | Status: Baseline / Draft for project review  
> Owner: AVION Systems Engineering | Effective date: 2026-12-03  
> Change authority: Project Lead (TBD) | Classification: Internal project engineering

# System Architecture Document

## 1. Architectural drivers

Ground-first ingestion and replay; explicit provenance and data quality; modular, independently testable physics/anomaly/diagnosis/health functions; reusable telemetry infrastructure; advisory-only security boundary; portable inference interfaces for future edge deployment; reproducible evidence.

## 2. Logical architecture

```text
Telemetry sources / files
        | read-only adapters
        v
 Yamcs + Mission Database (XTCE; CCSDS/PUS profile as applicable)
        | normalized, time-tagged observations + quality/provenance
        v
 Data quality & alignment --> Physics model/residual service
                                  |                     |
                                  +--> anomaly detection+
                                           |
                              cross-subsystem diagnosis
                                           |
                              health & prognostic synthesis
                                           |
                           evidence API / analyst presentation
                                           |
                           run manifest, audit, export
```

The presentation layer may integrate OpenC3 COSMOS and/or Open MCT after evaluation. AVION analytics expose versioned APIs and do not duplicate established telemetry display/command capabilities without a documented gap. A deployment boundary isolates analytics from telemetry infrastructure. Baseline deployment has no command transmit service or credentials.

## 3. Components and responsibilities

- **Ingest Adapter:** acquire approved data; preserve source identifiers and raw reference.
- **Yamcs/MDB:** packet/parameter handling, archive and replay as selected; XTCE input boundaries documented.
- **Normalizer/Quality Monitor:** canonical units/time and explicit data-quality states.
- **Physics Service:** model applicability, predictions/residuals, uncertainty.
- **Anomaly Service:** detector execution, scores, evidence, calibration metadata.
- **Diagnosis Service:** temporal/cross-subsystem evidence graph and ranked hypotheses.
- **Health Service:** explainable state/trend and conditional prognostics.
- **Evidence/Audit Service:** immutable run manifest, model/config/data version references.
- **Presentation/Export:** analyst review and advisory outputs.

## 4. Data and deployment views

Canonical observation record includes parameter ID, value, unit, event time, reception time when known, quality, source, and mapping version. Results carry interval, algorithm/model version, input references, uncertainty, and explanation. Exact schemas and retention are TBD in the ICD.

Ground deployment is the only baseline target. Edge deployment is a future profile using bounded interfaces and potentially ONNX Runtime. NASA cFS is a future integration/simulation environment and does not imply code is flight software. PyTorch is intended for training experiments; portable inference may export ONNX after parity verification.

## 5. Safety/security constraints and tradeoffs

Read-only integration, least privilege, no uplink route, explicit degraded states, auditable results. Scalability, fault tolerance, latency and availability targets remain TBD. Architectural reviews should occur at requirements, preliminary design, and detailed design milestones, tailored to project scale.

## 6. EPS plugin execution boundary

The first software-only execution path shall be source file -> ingest adapter -> normalized
observations -> configured quality/EPS analysis -> evidence/advisory record -> run
manifest. EPS parameter semantics and equations reside in `avion.plugins.eps`; common
telemetry, evidence, provenance, and registry contracts remain in `avion.core`.
