"""Explicit plugin registration for mission and analysis adapters."""

from typing import Dict

from avion.core.ports import EvidenceAnalyzer, TelemetryAdapter


class PluginNotRegisteredError(LookupError):
    """Raised when a caller requests an unregistered adapter or analyzer."""

    def __init__(self, kind: str, identifier: str) -> None:
        super().__init__(f"{kind} not registered: {identifier}")
        self.kind = kind
        self.identifier = identifier


class PluginRegistry:
    def __init__(self) -> None:
        self._telemetry_adapters: Dict[str, TelemetryAdapter] = {}
        self._analyzers: Dict[str, EvidenceAnalyzer] = {}

    def register_telemetry_adapter(self, adapter: TelemetryAdapter) -> None:
        if not getattr(adapter, "source_id", ""):
            raise ValueError("telemetry adapter source_id must not be empty")
        if adapter.source_id in self._telemetry_adapters:
            raise ValueError(
                f"telemetry adapter already registered: {adapter.source_id}"
            )
        self._telemetry_adapters[adapter.source_id] = adapter

    def register_analyzer(self, analyzer: EvidenceAnalyzer) -> None:
        if not getattr(analyzer, "plugin_id", ""):
            raise ValueError("analyzer plugin_id must not be empty")
        if analyzer.plugin_id in self._analyzers:
            raise ValueError(f"analyzer already registered: {analyzer.plugin_id}")
        self._analyzers[analyzer.plugin_id] = analyzer

    def telemetry_adapter(self, source_id: str) -> TelemetryAdapter:
        if source_id not in self._telemetry_adapters:
            raise PluginNotRegisteredError("telemetry adapter", source_id)
        return self._telemetry_adapters[source_id]

    def analyzer(self, plugin_id: str) -> EvidenceAnalyzer:
        if plugin_id not in self._analyzers:
            raise PluginNotRegisteredError("analyzer", plugin_id)
        return self._analyzers[plugin_id]

    def telemetry_adapter_ids(self) -> tuple[str, ...]:
        return tuple(sorted(self._telemetry_adapters))

    def analyzer_ids(self) -> tuple[str, ...]:
        return tuple(sorted(self._analyzers))
