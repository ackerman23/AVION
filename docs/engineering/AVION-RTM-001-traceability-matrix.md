> **Document control**  
> Document ID: AVION-RTM-001 | Revision: 0.1 | Status: Baseline / Draft for project review  
> Owner: AVION Systems Engineering | Effective date: 2026-12-03  
> Change authority: Project Lead (TBD) | Classification: Internal project engineering

# Requirements Traceability Matrix

## 1. Traceability rules

This matrix provides bidirectional links between system requirements, software allocation, architecture components, and verification cases. A requirement without an implementation allocation or verification case is a baseline defect. Test cases without requirements must be marked support tests. Update this matrix with any ID, allocation, or verification change.

## 2. Matrix

| System requirement | Software allocation | Architecture component | Verification case | Status |
|---|---|---|---|---|
| AV-SYS-001 | AV-SW-001 | Ingest Adapter | SYS-TC-001; SW-TC-001 | Draft |
| AV-SYS-002 | AV-SW-001 | Schema Normalizer | SYS-TC-002 | Draft |
| AV-SYS-003 | AV-SW-003 | Yamcs Connector | SYS-TC-003; SW-TC-003 | Draft |
| AV-SYS-004 | AV-SW-004 | Physics Service | SYS-TC-004; SW-TC-004 | Draft |
| AV-SYS-005 | AV-SW-005 | Anomaly Service | SYS-TC-005; SW-TC-005 | Draft |
| AV-SYS-006 | AV-SW-006 | Diagnosis Service | SYS-TC-006; SW-TC-006 | Draft |
| AV-SYS-007 | AV-SW-007 | Health Service | SYS-TC-007; SW-TC-007 | Draft |
| AV-SYS-008 | AV-SW-008 | Prognostics Service | SYS-TC-008; SW-TC-008 | Draft |
| AV-SYS-009 | AV-SW-009 | Deployment Boundary | SYS-TC-009; SW-TC-009 | Draft |
| AV-SYS-010 | AV-SW-010 | Provenance/Audit | SYS-TC-010; SW-TC-010 | Draft |
| AV-SYS-011 | AV-SW-011 | Runtime/Packaging | SYS-TC-011; SW-TC-011 | Draft |
| AV-SYS-012 | AV-SW-002 | Data Quality Monitor | SYS-TC-012; SW-TC-002 | Draft |
| AV-SYS-013 | AV-SW-010 | Replay Orchestrator | SYS-TC-013 | Draft |
| AV-SYS-014 | AV-SW-003 | Protocol Adapter | SYS-TC-014 | Draft |
| AV-SYS-015 | Engineering Data / process control | Configuration Management | SYS-TC-015 | Draft |

## 3. Reverse checks

| Software requirement | System parent | Architecture component | Verification case | Status |
|---|---|---|---|---|
| AV-SW-001 | AV-SYS-001, AV-SYS-002 | Ingest Adapter / Schema Normalizer | SW-TC-001 | Draft |
| AV-SW-002 | AV-SYS-012 | Data Quality Monitor | SW-TC-002 | Draft |
| AV-SW-003 | AV-SYS-003, AV-SYS-014 | Yamcs Connector / Protocol Adapter | SW-TC-003 | Draft |
| AV-SW-004 | AV-SYS-004 | Physics Service | SW-TC-004 | Draft |
| AV-SW-005 | AV-SYS-005 | Anomaly Service | SW-TC-005 | Draft |
| AV-SW-006 | AV-SYS-006 | Diagnosis Service | SW-TC-006 | Draft |
| AV-SW-007 | AV-SYS-007 | Health Service | SW-TC-007 | Draft |
| AV-SW-008 | AV-SYS-008 | Prognostics Service | SW-TC-008 | Draft |
| AV-SW-009 | AV-SYS-009 | Deployment Boundary | SW-TC-009 | Draft |
| AV-SW-010 | AV-SYS-010, AV-SYS-013 | Provenance / Replay | SW-TC-010 | Draft |
| AV-SW-011 | AV-SYS-011 | Runtime / Model Packaging | SW-TC-011 | Draft |
| AV-SW-012 | AV-SYS-007 | Presentation / Advisory API | SW-TC-012 | Draft |

SYS-TC-001…015 map one-to-one to AV-SYS-001…015. Architecture component names must remain consistent with AVION-SAD-001. Status remains Draft until requirements, allocations, and tests are reviewed and baselined.
