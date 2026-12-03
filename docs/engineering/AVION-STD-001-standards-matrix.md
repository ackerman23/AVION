> **Document control**  
> Document ID: AVION-STD-001 | Revision: 0.1 | Status: Baseline / Draft for project review  
> Owner: AVION Systems Engineering | Effective date: 2026-12-03  
> Change authority: Project Lead (TBD) | Classification: Internal project engineering

# Standards Tailoring and Compliance Matrix

## 1. Tailoring statement

This project uses selected standards and concepts as engineering references. This matrix is a tailoring proposal, not a declaration of full compliance, certification, or formal assessment. Applicability must be approved against mission, criticality, customer, and contractual context.

## 2. Standards and practices

| Reference | Applicability / planned use | Tailoring / evidence | Status |
|---|---|---|---|
| [ECSS-E-ST-40C Rev.1, Software (30 Apr 2025)](https://ecss.nl/standard/ecss-e-st-40c-rev-1-software-30-april-2025/) | Lifecycle software engineering reference: requirements, design, implementation, verification, maintenance and reviews. | Tailor processes to ground advisory prototype; maintain plans, traceability, review and V&V evidence. No formal compliance claim. | Proposed |
| [ECSS-Q-ST-80C Rev.2, Software product assurance (30 Apr 2025)](https://ecss.nl/standard/ecss-q-st-80c-rev-2-software-product-assurance-30-april-2025/) | Software product assurance reference, including assurance planning and evidence. | Apply proportionate assurance, configuration, anomaly, supplier and release controls; mission classification TBD. | Proposed |
| CCSDS Space Packet Protocol (applicable edition TBD) | Packet framing/identification when source mission uses it. | Conformance depends on mission packet profile and interface test set. | Conditional |
| CCSDS/OMG XTCE (version TBD) | Exchange telemetry/command database definitions. | Specify version and supported subset; note XTCE is not a wire transport. | Conditional |
| PUS (mission-selected edition/profile TBD) | Packet service semantics where applicable. | Mission profile and service usage must be agreed; AVION will preserve rather than invent profile semantics. | Conditional |
| ISO/IEC/IEEE 15288 or 12207 | Candidate lifecycle reference for system/software processes. | Consider only if customer/project governance requires; tailoring TBD. | To assess |
| OWASP / secure development guidance | Candidate software security practices for ground service. | Select baseline threat model and checks during M1/M2. | To assess |

## 3. Compliance evidence policy

For each applicable clause/requirement, maintain status (implemented, planned, not applicable, gap), rationale, evidence reference, and approver. Any customer-mandated standards supersede this proposal after change review. No compliance statement may be made solely because these documents exist.
