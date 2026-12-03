"""Explicit plugin registration for mission and analysis adapters."""

from typing import Dict

from avion.core.ports import EvidenceAnalyzer, TelemetryAdapter


class PluginRegistry:
    def __init__(self) -> None:
        self._telemetry_adapters: Dict[str, TelemetryAdapter] = {}
        self._analyzers: Dict[str, EvidenceAnalyzer] = {}

    def register_telemetry_adapter(self, adapter: TelemetryAdapter) -> None:
        self._telemetry_adapters[adapter.source_id] = adapter

    def register_analyzer(self, analyzer: EvidenceAnalyzer) -> None:
        self._analyzers[analyzer.plugin_id] = analyzer

    def telemetry_adapter(self, source_id: str) -> TelemetryAdapter:
        return self._telemetry_adapters[source_id]

    def analyzer(self, plugin_id: str) -> EvidenceAnalyzer:
        return self._analyzers[plugin_id]

