> **Document control**  
> Document ID: AVION-RSK-001 | Revision: 0.1 | Status: Baseline / Draft for project review  
> Owner: AVION Systems Engineering | Effective date: 2026-12-03  
> Change authority: Project Lead (TBD) | Classification: Internal project engineering

# Risk Register

## 1. Scoring

Initial qualitative likelihood and consequence: Low / Medium / High. Ratings are provisional and reviewed each milestone. Mitigations reduce likelihood or consequence; residual ratings require owner acceptance.

## 2. Risks

| ID | Risk | L/C | Mitigation / trigger | Owner | Residual / status |
|---|---|---|---|---|---|
| R-01 | No representative mission telemetry or labels prevents credible performance validation. | H/H | Secure approved data and domain labeling protocol by M1; trigger: M1 dataset unavailable. | Project Lead | H / Open |
| R-02 | Physics models are inaccurate or outside operating envelope. | M/H | Model authority, uncertainty, domain checks, independent verification; abstain outside envelope. | Systems/Algorithm Lead | M / Open |
| R-03 | False alerts or misdiagnosis create operator over-trust or alert fatigue. | M/H | Advisory wording, evidence and uncertainty, held-out evaluation, human review; monitor false alert burden. | Product/Operations Lead | M / Open |
| R-04 | XTCE, PUS, or Yamcs feature mismatch loses or misinterprets data. | M/H | Representative MDB conformance and explicit unsupported-field report by M2. | Interface Owner | M / Open |
| R-05 | Model export changes behavior across PyTorch and ONNX Runtime. | M/M | Frozen parity suite and approved numeric tolerance before release. | ML Lead | L-M / Open |
| R-06 | Scope expands into command or flight software without assurance basis. | L/H | Architecture isolation, no uplink endpoint/credentials, formal change approval; trigger: command-path request. | Project Lead/Security | L-M / Open |
| R-07 | Third-party version/license/security changes affect deliverability. | M/M | Pin versions, maintain SBOM/license register, monitor advisories, review alternatives. | Software Lead | M / Open |
| R-08 | “Edge compatible” target remains undefined and drives rework. | H/M | Define hardware/OS/resource profile before M8; keep interfaces bounded meanwhile. | Software Lead | M / Open |
| R-09 | Unclear operational user and workflow weakens validation. | M/H | Approve CONOPS and include representative analyst reviews by M1/M7. | Product Lead | M / Open |
| R-10 | Documentation baseline is mistaken for approved or certified engineering evidence. | M/H | Mark draft status and explicit non-certification scope; approval record before release. | Project Lead/PA | L-M / Open |

## 3. Review cadence

Review at each milestone and after material data, architecture, algorithm, or deployment changes. Track owner, due date, mitigation evidence, and residual acceptance in controlled project records. No named owners or due dates have yet been approved.
