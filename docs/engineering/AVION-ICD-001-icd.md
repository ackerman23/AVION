> **Document control**  
> Document ID: AVION-ICD-001 | Revision: 0.1 | Status: Baseline / Draft for project review  
> Owner: AVION Systems Engineering | Effective date: 2026-12-03  
> Change authority: Project Lead (TBD) | Classification: Internal project engineering

# Interface Control Document (ICD)

## 1. Interface policy

This ICD establishes interface boundaries; message schemas and mission details remain TBD until a reference telemetry dataset and target integration are selected. Versioned schemas and backward compatibility policy shall be reviewed before interface changes.

## 2. External interfaces

| Interface | Direction | Format/standard | Baseline constraints |
|---|---|---|---|
| Telemetry source to Yamcs | Inbound | Mission-specific packets/transport; CCSDS packet standards and PUS profile where applicable | Local verification harness uses 18-byte CCSDS Space Packets over UDP (`10015`) into `GenericPacketPreprocessor`; no telecommand link is configured. |
| MDB to Yamcs/AVION | Definitions | XTCE 1.2 | Reference EPS definition in `yamcs/mdb/avion-eps.xml` (`TelemetryMetaData` only, no `MetaCommandSet`); engineering units resolved via Yamcs MDB API. |
| Yamcs to AVION analytics | Inbound | Yamcs HTTP Parameter Archive API (`yamcs-client==2.2.0` against `yamcs-5.14.2`) | Strictly read-only (`ParameterArchive`, `parameter_cache=None`); `.ENG` and `.RAW` emitted as distinct observations; `AcquisitionStatus` maps to `DataQuality` while `MonitoringResult`/`RangeCondition` map to `limit_violation` metadata. |
| AVION to analyst tools | Outbound | Versioned advisory result schema/API | No command-capable payloads; include evidence, uncertainty, quality, model/config/data versions. |
| AVION to OpenC3/Open MCT | Optional outbound/integration | Product-supported interfaces, to be evaluated | No assumption of specific protocol; no duplicated capability without gap approval. |
| Training to inference | Artifact handoff | PyTorch training artifact to ONNX where supported | Versioned model, preprocessing, labels, validation and parity evidence required. |
| Future cFS integration | TBD | cFS interfaces / simulation adapter | Future scope only; no flight interface approved. |

## 3. Canonical observation contract (proposed)

Required: `parameter_id` (string), `value` (typed scalar/vector), `event_time` (UTC/mission time with declared basis), `unit` (UCUM or agreed registry), `quality` (valid/invalid/stale/missing/unknown), `source_id`. Optional: `receive_time`, `packet_id`, `sequence`, `subsystem`, `calibration_id`, `raw_reference`. Missing required fields are rejected or explicitly degraded, never silently defaulted. Exact serialization and timestamp precision are TBD.

## 4. Advisory result contract (proposed)

Required: `run_id`, `result_id`, `time_window`, `status`, `evidence_refs`, `confidence_or_uncertainty`, `algorithm_id/version`, `configuration_id`, `dataset_id`, `data_quality`, and `limitations`. Health and fault states must support `unknown`, `unresolved`, and `not_estimable`. Schema format is TBD; JSON is a candidate.

## 5. Command isolation

AVION baseline interfaces are receive-only for spacecraft data. Any mission command interface is out of scope and prohibited. Network diagrams, deployment configuration, and credential inventories must demonstrate absence of a command uplink route before release (SYS-TC-009).

## 6. Interface TBDs

Transport/API versions, XTCE version, PUS profile, packet services, time correlation, unit registry, data retention and export format require interface owner agreement. Compatibility tests are defined by TST-003 and TST-014.
