from datetime import datetime, timezone

import pytest

from avion.core.models import DataQuality
from avion.plugins.yamcs import YamcsArchiveAdapter


class FakeParameterValue:
    def __init__(
        self,
        *,
        name="/EPS/BatteryVoltage",
        generation_time=None,
        reception_time=None,
        raw_value=4120,
        eng_value=12.4,
        validity_status="ACQUIRED",
        monitoring_result="DISABLED",
        range_condition=None,
    ) -> None:
        self.name = name
        self.generation_time = generation_time or datetime(2025, 1, 2, 12, 30, tzinfo=timezone.utc)
        self.reception_time = reception_time
        self.raw_value = raw_value
        self.eng_value = eng_value
        self.validity_status = validity_status
        self.monitoring_result = monitoring_result
        self.range_condition = range_condition


class FakeArchive:
    def __init__(self, values) -> None:
        self.values = values
        self.calls = []

    def list_parameter_values(self, parameter, **kwargs):
        self.calls.append((parameter, kwargs))
        return iter(self.values)


def test_yamcs_adapter_maps_engineering_and_raw_values() -> None:
    archive = FakeArchive([FakeParameterValue(reception_time=datetime(2025, 1, 2, 12, 31))])
    adapter = YamcsArchiveAdapter(
        archive,
        host="yamcs.example",
        instance="birds",
        parameters=["/EPS/BatteryVoltage"],
        start=datetime(2025, 1, 2, tzinfo=timezone.utc),
        stop=datetime(2025, 1, 3, tzinfo=timezone.utc),
        mdb_revision="xtce-abc",
    )

    observations = adapter.read()

    assert len(observations) == 2
    engineering, raw = observations
    assert engineering.parameter_id == "/EPS/BatteryVoltage.ENG"
    assert engineering.value == 12.4
    assert engineering.event_time.absolute.tzinfo is not None
    assert engineering.source_reference.commit == "xtce-abc"
    assert engineering.source_reference.file_name == "yamcs://yamcs.example/birds/archive"
    assert engineering.receive_time.tzinfo is not None
    assert raw.parameter_id == "/EPS/BatteryVoltage.RAW"
    assert raw.value == 4120
    assert raw.unit == "raw"
    assert raw.raw_reference == "/EPS/BatteryVoltage.ENG"
    assert archive.calls == [
        (
            "/EPS/BatteryVoltage",
            {
                "start": adapter.start,
                "stop": adapter.stop,
                "source": "ParameterArchive",
            },
        )
    ]


def test_yamcs_adapter_maps_out_of_range_and_unknown_quality() -> None:
    archive = FakeArchive(
        [
            FakeParameterValue(
                monitoring_result="OUT_OF_LIMITS",
                range_condition="HIGH",
                validity_status="UNAVAILABLE",
            )
        ]
    )
    adapter = YamcsArchiveAdapter(
        archive,
        host="localhost",
        instance="simulator",
        parameters=["/EPS/BatteryVoltage"],
        start=datetime(2025, 1, 2, tzinfo=timezone.utc),
        stop=datetime(2025, 1, 3, tzinfo=timezone.utc),
    )

    observations = adapter.read()

    assert observations
    assert all(observation.quality == DataQuality.INVALID for observation in observations)
    assert all(observation.quality_reason for observation in observations)


def test_yamcs_adapter_requires_parameters_and_valid_interval() -> None:
    archive = FakeArchive([])
    start = datetime(2025, 1, 2, tzinfo=timezone.utc)

    with pytest.raises(ValueError, match="at least one"):
        YamcsArchiveAdapter(
            archive,
            host="localhost",
            instance="simulator",
            parameters=[],
            start=start,
            stop=start,
        )

    with pytest.raises(ValueError, match="stop"):
        YamcsArchiveAdapter(
            archive,
            host="localhost",
            instance="simulator",
            parameters=["parameter"],
            start=start,
            stop=datetime(2025, 1, 1, tzinfo=timezone.utc),
        )
