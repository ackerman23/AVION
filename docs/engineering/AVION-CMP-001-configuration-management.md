> **Document control**  
> Document ID: AVION-CMP-001 | Revision: 0.1 | Status: Baseline / Draft for project review  
> Owner: AVION Systems Engineering | Effective date: 2026-12-03  
> Change authority: Project Lead (TBD) | Classification: Internal project engineering

# Configuration Management Plan

## 1. Purpose

Control engineering baselines, source, requirements, data, models, dependencies, tests, and releases so results remain identifiable and reproducible.

## 2. Configuration items

Controlled items include this documentation set; application source when introduced; interface schemas and XTCE/MDB; datasets and labeling metadata; model equations, weights and preprocessing; build/deployment configuration; third-party dependency lockfiles/SBOM; test procedures/results; release manifests. Each item has owner, immutable identifier/version, status, and change history.

## 3. Identification and change control

Documents use `AVION-{DISCIPLINE}-{NNN}` with revision `0.x` draft and `1.0+` approved. Requirements use immutable AV-SYS/AV-SW IDs. Software builds use semantic versioning plus commit hash; datasets/models have independent versions and content hashes. Change requests state rationale, affected requirements/interfaces/tests/risks, compatibility and rollback impact, reviewers, and disposition. Accepted changes update RTM and affected records together.

## 4. Baselines and audits

Proposed baselines: requirements (M1), architecture/interfaces (M2), algorithm/model (M4/M5), integrated system (M6), accepted ground advisory release (M7). Conduct configuration status accounting and audit at each baseline. Release manifest captures source commit, dependency versions, data/model/config identifiers, test evidence, known anomalies, and approval record.

## 5. Repository conventions

Keep engineering docs in `docs/engineering`, reusable forms in `docs/templates`, and index in root README. Do not silently overwrite a released baseline; use reviewable revision history. Repository access control, branch protection, CI requirements, backup/retention, and approval authorities are TBD and require project setup.
