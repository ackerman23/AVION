> **Document control**
> Document ID: AVION-SCP-001 | Revision: 1.0 | Status: Approved baseline
> Owner: AVION Project Lead | Effective date: 2026-12-04
> Change authority: Project Owner | Classification: Internal project engineering

# M0 Approved Scope

## 1. Scope decision

AVION is approved as a mission-generic, subsystem-generic, ground-first spacecraft
telemetry evidence and advisory framework.

The BIRDS EPS constellation dataset is approved as the first reference vertical slice.
EPS-specific parameters, equations, layouts, and domain knowledge shall remain in a
plugin; they shall not become assumptions in the common core.

## 2. Approved capabilities

- Recorded-file ingest and offline replay.
- Canonical telemetry observations with units, quality, provenance, and time metadata.
- Mission-neutral plugin boundaries for ingest, physics, anomaly, diagnosis, health,
  and prognostic components.
- Evidence-backed, explainable advisory records.
- Read-only Yamcs or equivalent integration where a mission interface is later selected.
- Reproducible run manifests for source data, configuration, code, model, and schema.
- Future thermal, ADCS, propulsion, payload, and multi-spacecraft adapters that reuse
  the common core.

## 2.1 Evidence-replay delivery gate

The next implementation gate is one BIRDS/EPS replay and one Yamcs archive replay,
followed by structured review with 2-3 operators or mission engineers.

P2/P3 source and analysis work shall not begin in place of the operator stop/go gate.
Detection, diagnosis, health and prognostic capabilities remain excluded until the
project has approved data, independent validation and a demonstrated operator need.

## 3. Explicit exclusions

- Spacecraft command generation or uplink.
- Live spacecraft integration as an M0/M1 dependency.
- Hardware-in-the-loop as an M0/M1 MVP dependency.
- Flight software qualification or deployment.
- Formal ECSS certification claims.
- Replacement of mission-control procedures or operator authority.
- Claims that BIRDS data alone establishes confirmed fault ground truth.

## 4. EPS vertical-slice boundary

EPS is the first implementation vertical slice, not a permanent scope limitation.
The EPS plugin may define BIRDS parameter names and EPS models, but the core shall
remain capable of loading other telemetry parameter identities and subsystem plugins.

## 5. M1 entry conditions

M1 may proceed when it has:

- An approved stakeholder/user set and representative operator workflow.
- A selected first mission-use-case scenario and data source.
- A BIRDS or other approved dataset revision with immutable identity and license review.
- Measured or agreed workload and performance targets.
- A data-labeling protocol and explicit synthetic/fault-injection approach.
- Owners and target dates for all open M1 decisions.

## 6. Approval

- Decision: Approved.
- Project-owner approval: recorded in chat by the repository/project owner on
  2026-12-04.
- Scope decision supersedes the prior "ASSUMPTION" wording in the baseline where they
  conflict: mission-generic ground advisory scope is the accepted M0 boundary.
