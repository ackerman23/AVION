> **Document control**  
> Document ID: AVION-3P-001 | Revision: 0.1 | Status: Baseline / Draft for project review  
> Owner: AVION Systems Engineering | Effective date: 2026-12-03  
> Change authority: Project Lead (TBD) | Classification: Internal project engineering

# Third-Party Software and License Register

## 1. Register policy

Record product, purpose, version, source, license, transitive dependencies, modifications, vulnerabilities, support status, and approval. Versions and exact licenses are unverified at this baseline; verify authoritative project notices before adoption and each release. This register is not legal advice.

## 2. Candidate register

| Product | Intended use | Candidate license / source | Status and checks |
|---|---|---|---|
| Yamcs | Telemetry, MDB, archive/replay | Open source (GPLv3 server / LGPLv3 client); verify selected release notices | Read-only client pinned as `yamcs-client==2.2.0`; local test-harness server pinned as `yamcs-5.14.2`. No command or uplink path is enabled. |
| OpenC3 COSMOS | Existing telemetry/command operations capabilities | Verify edition-specific license and terms | Evaluate; AVION remains read-only and does not enable command use. |
| Open MCT | Visualization and mission operations displays | Verify current release license and notices | Evaluate reuse; version and extension terms TBD. |
| NASA cFS | Future flight-software integration/simulation | Verify release-specific NASA/open-source licensing and third-party notices | Future environment only; not flight qualification. |
| PyTorch | Model training | Verify selected distribution and bundled component licenses | Candidate; pin version and CUDA/runtime dependencies if used. |
| ONNX Runtime | Model inference/export target | Verify selected package license and execution provider dependencies | Candidate; parity and hardware support must be verified. |
| CCSDS/OMG XTCE schemas/specifications | Interface definitions | Apply publication terms and relevant specification notices | Version and schema set TBD; standard itself is not a software dependency. |

## 3. Release controls

Before adoption/release, record exact version, repository URL, SPDX expression, license text/notice path, direct/transitive dependency inventory, SBOM reference, known vulnerabilities, modifications, and legal/engineering approval. Re-evaluate licenses for optional products and separately licensed plugins or cloud services.
