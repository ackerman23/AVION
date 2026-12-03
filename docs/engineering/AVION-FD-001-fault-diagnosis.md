> **Document control**  
> Document ID: AVION-FD-001 | Revision: 0.1 | Status: Baseline / Draft for project review  
> Owner: AVION Systems Engineering | Effective date: 2026-12-03  
> Change authority: Project Lead (TBD) | Classification: Internal project engineering

# Fault Diagnosis Specification

## 1. Objective

Rank plausible causes across subsystem boundaries using temporal evidence, physics relations, telemetry dependencies, and known fault signatures. Diagnosis is not guaranteed root cause and remains advisory.

## 2. Conceptual method

Represent observations, residuals, events, subsystem states, and candidate faults as a time-indexed evidence graph. Candidate methods include rule/causal models, Bayesian ranking, and learned classification; selection depends on data and explainability evaluation. Combine evidence only when time alignment, unit meaning, and model validity are adequate. Contradictions and missing evidence must remain visible.

## 3. Output

For each candidate: fault hypothesis ID, rank/score, supporting evidence references, contradicting evidence, affected subsystems, temporal sequence, confidence/calibration status, assumptions, and unresolved alternatives. If evidence is insufficient, output `unresolved` rather than a forced label.

## 4. Validation

Create domain-reviewed scenarios including single faults, coupled faults, misleading symptoms, sensor faults, and ambiguous cases. Evaluate top-k recall, ranking quality, false attribution, calibration, evidence completeness, and time-to-diagnosis. Numeric acceptance is TBD until scenario corpus and intended use are approved. Results require independent review by a spacecraft systems subject-matter expert.
