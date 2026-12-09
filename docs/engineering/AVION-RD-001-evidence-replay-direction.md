> **Document control**
>
> Document ID: AVION-RD-001 | Revision: 1.0 | Status: Proposed
> Owner: AVION Project Lead | Effective date: 2026-12-09
> Change authority: Project Owner | Classification: Internal project engineering

# Evidence Replay Delivery Direction

## 1. Decision

AVION shall proceed only as a replay and evidence product until a structured operator
review demonstrates a concrete need for automated fault or health analysis.

The first deliverable is one source, one bounded interval and one reviewable evidence
workflow. Detection, diagnosis and health synthesis remain deferred.

## 2. Reference sequence

| Priority | Deliverable | Source | Exit decision |
|---|---|---|---|
| P1 | Complete BIRDS/EPS replay | Public BIRDS workbook | Reproducible bounded replay, quality and provenance |
| P1 | Implement and verify the Yamcs boundary | Yamcs archive or simulator | One XTCE/MDB fixture, one interval, no command path |
| P1 | Operator usefulness review | 2-3 structured reviews | Accept, revise or stop based on observed value |
| P2 | Generic CSV adapter | Approved CSV export fixture | Explicit mapping, units, time basis and row provenance |
| P2 | Select one second public mission | OPS-SAT re-entry or another licensed source | Owner approval plus immutable source assessment |
| P2 | Cross-source replay demonstration | BIRDS plus selected source | Same manifest and evidence workflow across both |
| P3 | Thermal/ADCS and live snapshot plugins | Only after data and validation bases exist | No implementation before a reviewed model exists |

## 3. Mission packet source model

A mission packet source is the upstream producer or capture of spacecraft telemetry.
It can be a ground-station decoder, packet file, CCSDS gateway, simulator or mission
control archive.

```text
Satellite or simulator
  -> RF/transport capture
  -> CCSDS/PUS packet framing
  -> XTCE or mission-database decoding
  -> Yamcs archive/replay
  -> AVION read-only adapter
  -> canonical observations
  -> bounded run manifest and evidence UI
```

For offline replay, the source may instead be a workbook or CSV. The source adapter
is responsible for translating source time, units, quality and provenance.

## 4. P1 implementation wrapper

AVION provides source-specific wrappers beneath one CLI namespace:

```text
avion replay-birds
avion replay-yamcs
avion sources
```

The wrappers preserve:

- read-only access
- bounded intervals
- source hashes or immutable source identities
- canonical parameter IDs and units
- explicit quality states
- reproducible run identity
- source-row or archive-origin evidence references

Yamcs command, link, telecommand and uplink APIs are not part of the wrapper.

## 5. Yamcs P1 definition

P1 requires a fixed local or fixture Yamcs instance with:

- one representative XTCE/MDB parameter set
- one synthetic packet or parameter update set
- a bounded absolute-time interval
- expected raw and engineering values
- missing, invalid and out-of-range cases
- a test server or fully offline client fixtures
- a no-command-route review

The first Yamcs implementation shall consume `ParameterArchive` values only.
Streaming and packet APIs may be added later only if they meet the same provenance
and replay requirements.

## 6. Operator stop/go gate

The product should continue if at least two operators or mission engineers confirm
that it reduces reconstruction time or makes evidence review more reliable than
their existing process.

The project may revise or stop if reviewers find that Yamcs/COSMOS already provides
the required replay and that the evidence layer adds no durable value.

## 7. Exclusions

The P1/P2 plan does not promise:

- confirmed fault labels
- anomaly detection
- cross-subsystem diagnosis
- health or prognostic scoring
- live spacecraft commanding
- flight qualification
