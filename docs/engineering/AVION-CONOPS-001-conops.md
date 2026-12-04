> **Document control**  
> Document ID: AVION-CONOPS-001 | Revision: 0.1 | Status: Baseline / Draft for project review  
> Owner: AVION Systems Engineering | Effective date: 2026-12-03  
> Change authority: Project Lead (TBD) | Classification: Internal project engineering

# Concept of Operations (CONOPS)

## 1. Operational concept

AVION is a ground-side engineering and operations decision-support system. It receives telemetry from recorded data, replay, or a controlled read-only Yamcs integration, aligns it with metadata and context, evaluates model residuals and anomaly evidence, ranks plausible cross-subsystem causes, and presents health and progression advisories to a human analyst.

The analyst reviews evidence, confidence, data quality, model applicability, and competing hypotheses, then decides whether to escalate through existing mission procedures. AVION has no command authority and does not replace flight operations procedures.

## 2. Actors and modes

Actors: data/integration engineer; spacecraft systems engineer; operations analyst; algorithm developer; product assurance/security reviewer; project lead (roles/authorization TBD).

Modes: **offline analysis** (dataset import); **replay** (time-ordered data); **read-only live mirror** (future optional integration, explicitly gated); **engineering/training** (synthetic or labeled scenarios). The baseline supports offline/replay; live mirror is not approved or assumed implemented.

## 3. Nominal flow

1. Select controlled dataset and its metadata/configuration.
2. Validate schema, units, timestamps, quality flags, and provenance.
3. Normalize telemetry and compute physics residuals where model applicability holds.
4. Run configured anomaly detectors; attach evidence and uncertainty.
5. Correlate findings across subsystems and produce ranked fault hypotheses.
6. Generate health state/trend and conditional prognostic output or “not estimable.”
7. Analyst inspects source evidence and limitations; exports a versioned advisory report.
8. Archive the run manifest and verification/review evidence.

## 4. Off-nominal cases

Missing/stale telemetry, clock discontinuity, invalid units, unsupported XTCE features, out-of-domain physics models, conflicting detectors, low confidence, and service failure must be visible. The system shall degrade to explicit unknown/unresolved states rather than infer nominal health from absent evidence. Recovery requires corrected input/configuration and a reproducible rerun.

## 5. Operational constraints and measures

Ground-first and advisory-only operation are binding baseline constraints. Human authority remains external and explicit. No automated command generation or uplink path is permitted. Operational latency, service availability, retention, access roles, and acceptable alert burden are TBD and require workload study. CONOPS verification is scenario walkthrough and inspection against SYS-TC cases; detailed scenarios appear in the test specification.

## 6. M0 scope decision

The approved M0 scope is recorded in `AVION-SCP-001-approved-scope.md`. EPS/BIRDS
is the initial reference vertical slice; it does not limit the mission or subsystem
scope of the common AVION core.
