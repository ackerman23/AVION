from pathlib import Path

from avion.core.ports import TelemetryAdapter
from avion.plugins.thermal import ThermalStub


def test_telemetry_adapter_has_no_command_interface() -> None:
    public_methods = {
        name
        for name in TelemetryAdapter.__dict__
        if not name.startswith("_") and callable(getattr(TelemetryAdapter, name, None))
    }

    assert public_methods == {"read"}


def test_core_does_not_import_subsystem_plugins() -> None:
    root = Path(__file__).resolve().parents[1]
    core_files = (root / "src" / "avion" / "core").glob("*.py")

    forbidden = (
        "avion.plugins.eps",
        "avion.plugins.thermal",
        "avion.plugins.yamcs",
        "yamcs",
        "BIRDS",
    )
    for path in core_files:
        text = path.read_text(encoding="utf-8")
        for term in forbidden:
            assert term not in text, f"{path.name} contains subsystem term {term}"


def test_thermal_stub_is_not_a_command_plugin() -> None:
    stub = ThermalStub()
    forbidden = ("command", "uplink", "actuate", "health", "fault")
    public_methods = {
        name for name in type(stub).__dict__
        if not name.startswith("_")
    }

    assert "analyze" in public_methods
    assert not any(term in name.lower() for name in public_methods for term in forbidden)
