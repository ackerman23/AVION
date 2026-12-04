from datetime import datetime, timezone

import pytest

from avion.core.models import (
    DataQuality,
    ObservationTime,
    SourceReference,
    TelemetryObservation,
)


def test_observation_preserves_canonical_fields() -> None:
    timestamp = datetime(2026, 1, 1, tzinfo=timezone.utc)
    source = SourceReference(source_id="fixture:reference-eps")

    observation = TelemetryObservation(
        parameter_id="EPS.BATTERY.VOLTAGE",
        value=7.4,
        unit="V",
        event_time=timestamp,
        quality=DataQuality.VALID,
        source_id="fixture:reference-eps",
        source_reference=source,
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
            source_reference=SourceReference(source_id="fixture"),
        )


def test_relative_observation_preserves_birds_source_context() -> None:
    source = SourceReference(
        source_id="birds:eps:UGUISU",
        commit="67ad4435c5329abde65afc16e30d725cd5f2653c",
        file_name="UGUISU.xlsx",
        file_sha256="a" * 64,
        sheet="10 April 2021",
        row=42,
        license_id="MIT",
    )
    observation = TelemetryObservation(
        parameter_id="EPS.BATTERY.VOLTAGE",
        value=7.4,
        unit="V",
        event_time=ObservationTime(
            relative_seconds=205.0,
            source_epoch_id="birds:UGUISU:10-April-2021",
            source_sheet="10 April 2021",
            source_row=42,
        ),
        quality=DataQuality.MISSING,
        source_id=source.source_id,
        source_reference=source,
        quality_reason="source workbook cell was blank",
    )

    assert observation.event_time.relative_seconds == 205.0
    assert observation.event_time.absolute is None
    assert observation.source_reference == source
    assert observation.quality_reason == "source workbook cell was blank"


def test_relative_observation_requires_source_context() -> None:
    with pytest.raises(ValueError, match="source_epoch_id"):
        ObservationTime(relative_seconds=0.0)


def test_absolute_observation_rejects_naive_datetime() -> None:
    with pytest.raises(ValueError, match="timezone-aware"):
        TelemetryObservation(
            parameter_id="EPS.BATTERY.VOLTAGE",
            value=7.4,
            unit="V",
            event_time=datetime(2026, 1, 1),
            quality=DataQuality.VALID,
            source_id="fixture",
            source_reference=SourceReference(source_id="fixture"),
        )


def test_source_reference_validates_sha256_and_row() -> None:
    with pytest.raises(ValueError, match="64 hexadecimal"):
        SourceReference(source_id="birds", file_sha256="bad")

    with pytest.raises(ValueError, match="row must be positive"):
        SourceReference(source_id="birds", row=0)


def test_relative_time_must_match_source_reference_location() -> None:
    source = SourceReference(
        source_id="birds:eps:UGUISU",
        sheet="10 April 2021",
        row=42,
    )

    with pytest.raises(ValueError, match="source_row must match"):
        TelemetryObservation(
            parameter_id="EPS.BATTERY.VOLTAGE",
            value=7.4,
            unit="V",
            event_time=ObservationTime(
                relative_seconds=205.0,
                source_epoch_id="birds:UGUISU:10-April-2021",
                source_sheet="10 April 2021",
                source_row=43,
            ),
            quality=DataQuality.MISSING,
            source_id=source.source_id,
            source_reference=source,
        )


def test_unresolved_relative_time_requires_source_location() -> None:
    time = ObservationTime(
        unresolved=True,
        source_sheet="10 April 2021",
        source_row=1104,
    )

    assert time.unresolved is True
    assert time.absolute is None
    assert time.relative_seconds is None

    with pytest.raises(ValueError, match="source_row"):
        ObservationTime(unresolved=True, source_sheet="10 April 2021")


def test_unresolved_time_must_match_source_reference_location() -> None:
    source = SourceReference(
        source_id="birds:eps:UGUISU",
        sheet="10 April 2021",
        row=1104,
    )

    with pytest.raises(ValueError, match="source_row must match"):
        TelemetryObservation(
            parameter_id="EPS.BATTERY.VOLTAGE",
            value=7.4,
            unit="V",
            event_time=ObservationTime(
                unresolved=True,
                source_sheet="10 April 2021",
                source_row=1105,
            ),
            quality=DataQuality.MISSING,
            source_id=source.source_id,
            source_reference=source,
        )
