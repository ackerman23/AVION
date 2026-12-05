import pytest

from avion.core.registry import PluginNotRegisteredError, PluginRegistry
from avion.plugins.thermal import ThermalStub


class StubTelemetryAdapter:
    source_id = "stub:source"

    def read(self):
        return ()


class StubEPSAnalyzer:
    plugin_id = "eps"
    version = "0.0.0"

    def analyze(
        self,
        observations,
        *,
        run_id,
        configuration_id,
        dataset_id,
    ):
        return ()


def test_registry_registers_eps_and_thermal_analyzers_together() -> None:
    registry = PluginRegistry()
    registry.register_telemetry_adapter(StubTelemetryAdapter())
    registry.register_analyzer(StubEPSAnalyzer())
    registry.register_analyzer(ThermalStub())

    assert registry.telemetry_adapter_ids() == ("stub:source",)
    assert registry.analyzer_ids() == ("eps", "thermal")
    assert registry.analyzer("eps").plugin_id == "eps"
    assert registry.analyzer("thermal").plugin_id == "thermal"


def test_missing_plugin_has_explicit_error() -> None:
    registry = PluginRegistry()

    with pytest.raises(PluginNotRegisteredError, match="thermal"):
        registry.analyzer("thermal")


def test_missing_telemetry_adapter_has_explicit_error() -> None:
    registry = PluginRegistry()

    with pytest.raises(PluginNotRegisteredError, match="stub:missing"):
        registry.telemetry_adapter("stub:missing")


def test_empty_plugin_ids_are_rejected() -> None:
    registry = PluginRegistry()

    class NoSource:
        def read(self):
            return ()

    class NoPlugin:
        def analyze(self, *args, **kwargs):
            return ()

    with pytest.raises(ValueError, match="source_id"):
        registry.register_telemetry_adapter(NoSource())

    with pytest.raises(ValueError, match="plugin_id"):
        registry.register_analyzer(NoPlugin())


def test_duplicate_plugin_ids_are_rejected() -> None:
    registry = PluginRegistry()
    registry.register_telemetry_adapter(StubTelemetryAdapter())
    registry.register_analyzer(StubEPSAnalyzer())

    with pytest.raises(ValueError, match="already registered"):
        registry.register_telemetry_adapter(StubTelemetryAdapter())

    with pytest.raises(ValueError, match="already registered"):
        registry.register_analyzer(StubEPSAnalyzer())


def test_thermal_stub_returns_no_advisories() -> None:
    result = ThermalStub().analyze(
        (),
        run_id="run-1",
        configuration_id="default",
        dataset_id="fixture",
    )

    assert tuple(result) == ()
