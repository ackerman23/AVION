> **Document control**
>
> Document ID: AVION-EXT-001 | Revision: 0.1 | Status: Draft
> Owner: AVION Software Lead | Effective date: 2026-12-05
> Change authority: Project Lead | Classification: Internal project engineering

# Plugin Extension Guide

## 1. Purpose

Plugins extend AVION without changing shared replay, evidence or data contracts.
The guide covers two independent extension types:

- **Telemetry adapters** translate one source format into `TelemetryObservation`.
- **Evidence analyzers** consume normalized observations and may emit advisory evidence.

No plugin may command a spacecraft or act on an external system.

## 2. Data and subsystem boundaries

Core code may depend only on shared contracts:

- `TelemetryObservation`
- `SourceReference`
- `ObservationTime`
- `DataQuality`
- `EvidenceReference`
- replay and provenance types

Core code must not import `avion.plugins.eps`, `avion.plugins.thermal`, or
source-specific adapters.

## 3. Implementing a telemetry adapter

An adapter implements the read-only `TelemetryAdapter` protocol:

```python
class MyAdapter:
    source_id = "source:format"

    def read(self):
        return observations
```

The adapter is responsible for parameter names, unit conversion, source time,
quality, source provenance and a mapping version. Unsupported fields must be
reported, not silently discarded.

## 4. Implementing an evidence analyzer

An analyzer implements the read-only `EvidenceAnalyzer` protocol:

```python
class MyPlugin:
    plugin_id = "my-plugin"
    version = "0.1.0"

    def analyze(
        self,
        observations,
        *,
        run_id,
        configuration_id,
        dataset_id,
    ):
        return ()
```

The stub thermal plugin intentionally returns no results. Real models require
reviewed equations, a validation basis and explicit limitations.

## 5. Registration

Registration is explicit:

```python
registry = PluginRegistry()
registry.register_telemetry_adapter(my_adapter)
registry.register_analyzer(my_plugin)
```

Lookups are by stable source or plugin ID:

```python
registry.telemetry_adapter("source:format")
registry.analyzer("my-plugin")
```

Unknown IDs raise `PluginNotRegisteredError`. Callers must not guess or silently
fall back to a different implementation.

## 6. Extension sequence

1. Add canonical parameter IDs and units.
2. Implement source parsing and provenance.
3. Register the adapter.
4. Implement an analyzer only with reviewed logic.
5. Add replay and evidence tests.

## 7. Current boundary examples

- EPS: imports BIRDS EPS XLSX data and maps battery/panel channels.
- Yamcs: reads parameter values from a Yamcs Parameter Archive for a bounded
  absolute-time interval. Engineering and raw values become separate canonical
  observations with source provenance. Yamcs command, link and uplink APIs are
  out of scope and are not imported or exposed.
- Thermal: not implemented. It can consume temperature observations later.
- Core: generic replay, evidence and registry behavior only.
