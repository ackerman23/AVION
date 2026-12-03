> **Document control**  
> Document ID: AVION-HA-001 | Revision: 0.1 | Status: Baseline / Draft for project review  
> Owner: AVION Systems Engineering | Effective date: 2026-12-03  
> Change authority: Project Lead (TBD) | Classification: Internal project engineering

# Health Assessment Specification

## 1. Objective

Synthesize telemetry quality, physics consistency, anomaly evidence, diagnosis hypotheses, and trends into an explainable spacecraft/subsystem health advisory. Health state is an interpretation, not a direct measurement or operational command.

## 2. State model (proposed)

Proposed categorical states: `nominal`, `degraded`, `critical-indication`, `unknown`, and `conflicting`. Definitions, transitions, thresholds, and any mission-specific severity mapping are TBD and require operational stakeholder approval. `unknown` is mandatory when data or model coverage is insufficient; `conflicting` represents material contradictory evidence.

## 3. Assessment record

Each record includes scope, time window, state, trend, confidence/uncertainty, contributing and opposing evidence, quality flags, implicated subsystems, diagnosis references, model versions, applicability, and explanatory text. Forecasts include horizon, conditional assumptions, uncertainty bounds and abstention status. Health must not be inferred as nominal solely because no anomaly was detected.

## 4. Validation and human factors

Review representative healthy, degraded, critical-indication, unknown, and conflict scenarios with domain experts. Measure state agreement, calibration, alert burden, evidence traceability, and analyst comprehension; numerical acceptance targets TBD. UI wording shall distinguish observations, algorithmic inferences, and prognoses. The analyst retains decision authority.
