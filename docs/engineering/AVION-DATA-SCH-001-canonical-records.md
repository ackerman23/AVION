> **Document control**
>
> Document ID: AVION-DATA-SCH-001 | Revision: 0.1 | Status: Draft
> Owner: AVION Software Lead | Effective date: 2026-12-04
> Change authority: Project Lead | Classification: Internal project engineering

# Canonical telemetry record schema

This schema describes one measurement. A workbook, packet or database adapter
must normalize each source value into this shape. The record is not a fault,
health status or advisory.

## 1. SourceReference

| Field | Type | Required | Meaning |
|---|---|---|---|
| `source_id` | string | yes | Stable source identity |
| `commit` | string | no | Source repository commit |
| `file_name` | string | no | Source file name |
| `file_sha256` | string(64) | no | SHA-256 of the source file |
| `sheet` | string | no | Source sheet or section |
| `row` | integer >= 1 | no | Source row or record number |
| `license_id` | string | no | Source license identifier |

## 2. ObservationTime

Exactly one is required:

- `absolute`: timezone-aware UTC datetime.
- `relative_seconds`: non-negative source-relative number plus epoch ID, sheet and row.
- `unresolved`: true with source sheet and row; no timestamp is invented.

## 3. TelemetryObservation

| Field | Type | Required | Meaning |
|---|---|---|---|
| `parameter_id` | string | yes | Canonical channel identifier |
| `value` | number, string, boolean or vector | yes | Measurement or encoded source value |
| `unit` | string | yes | Engineering or source encoding unit |
| `event_time` | ObservationTime or aware datetime | yes | Absolute or relative time |
| `quality` | enum | yes | valid, missing, stale, invalid, duplicate, time-misaligned or unknown |
| `source_id` | string | yes | Source identity |
| `source_reference` | SourceReference | yes | Exact source provenance |
| `quality_reason` | string | no | Why quality differs from valid |
| `raw_reference` | string | no | Parameter ID of the paired raw value |
| `metadata` | object | no | Adapter-specific evidence |

## 4. Relative BIRDS example

```json
{
  "parameter_id": "EPS.PANEL.TPY.DEGC",
  "value": -1.47,
  "unit": "degC",
  "event_time": {
    "relative_seconds": 0,
    "source_epoch_id": "birds:UGUISU:23 October 2020",
    "source_sheet": "23 October 2020",
    "source_row": 2
  },
  "quality": "valid",
  "source_id": "birds:eps:UGUISU",
  "source_reference": {
    "source_id": "birds:eps:UGUISU",
    "commit": "67ad4435c5329abde65afc16e30d725cd5f2653c",
    "file_name": "UGUISU.xlsx",
    "file_sha256": "4eac4d50e584ac96ba94936b6cd6fe6140b3ab862153b87408bd6911ca88c140",
    "sheet": "23 October 2020",
    "row": 2,
    "license_id": "MIT"
  },
  "quality_reason": null,
  "raw_reference": "EPS.PANEL.TPY.RAW",
  "metadata": {"source_header": "Tpy (\u00b0C)"}
}
```

The paired raw observation is:

```json
{
  "parameter_id": "EPS.PANEL.TPY.RAW",
  "value": "06AD",
  "unit": "encoded",
  "quality": "valid",
  "source_reference": {"sheet": "23 October 2020", "row": 2},
  "metadata": {"source_header": "Tpy (raw)"}
}
```

This example omits implementation fields in the abbreviated raw record but
preserves the required source, time and provenance meaning.
