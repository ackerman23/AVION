from datetime import datetime, timezone

import pytest

from avion.core.models import DataQuality, TelemetryObservation


def test_observation_preserves_canonical_fields() -> None:
    timestamp = datetime(2026, 1, 1, tzinfo=timezone.utc)

    observation = TelemetryObservation(
        parameter_id="EPS.BATTERY.VOLTAGE",
        value=7.4,
        unit="V",
        event_time=timestamp,
        quality=DataQuality.VALID,
        source_id="fixture:reference-eps",
    )

    assert observation.value == 7.4
    assert observation.event_time == timestamp
    assert observation.quality is DataQuality.VALID


def test_observation_rejects_missing_provenance() -> None:
    with pytest.raises(ValueError, match="source_id"):
        TelemetryObservation(
            parameter_id="EPS.BATTERY.VOLTAGE",
            value=7.4,
            unit="V",
            event_time=datetime.now(timezone.utc),
            quality=DataQuality.VALID,
            source_id="",
        )

