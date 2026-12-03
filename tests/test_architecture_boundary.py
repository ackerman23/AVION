from avion.core.ports import TelemetryAdapter


def test_telemetry_adapter_has_no_command_interface() -> None:
    public_methods = {
        name
        for name in TelemetryAdapter.__dict__
        if not name.startswith("_") and callable(getattr(TelemetryAdapter, name, None))
    }

    assert public_methods == {"read"}

