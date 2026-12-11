"""Unit and recorded-fixture contract tests for the Yamcs archive adapter.

Covers SW-TC-002 (quality mapping), SW-TC-003 (Yamcs archive fixture replay),
SW-TC-010 (provenance and manifest identity), and SYS-TC-013 (reproducibility).
"""

from __future__ import annotations

from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest

from avion.core.interval_replay import IntervalReplayRequest, replay_interval
from avion.core.models import DataQuality
from avion.plugins.yamcs import (
    ADAPTER_VERSION,
    YamcsArchiveAdapter,
    is_limit_violation,
    map_quality,
    normalise_value,
)
from yamcs_fixtures import FixtureArchive, fixture_values, load_fixture, parameter_value, utc


@pytest.mark.parametrize(
    ("status", "expected_quality"),
    [
        ("ACQUIRED", DataQuality.VALID),
        ("NOT_RECEIVED", DataQuality.MISSING),
        ("INVALID", DataQuality.INVALID),
        ("EXPIRED", DataQuality.STALE),
        (None, DataQuality.UNKNOWN),
        ("FUTURE_STATUS", DataQuality.UNKNOWN),
    ],
)
def test_map_quality_covers_all_acquisition_statuses(
    status: str | None, expected_quality: DataQuality
) -> None:
    quality, reason = map_quality(status)
    assert quality is expected_quality
    if expected_quality is DataQuality.VALID:
        assert reason is None
    else:
        assert reason


@pytest.mark.parametrize(
    ("monitoring", "range_cond", "expected"),
    [
        (None, None, False),
        ("DISABLED", None, False),
        ("IN_LIMITS", None, False),
        ("WATCH", "LOW", True),
        ("WARNING", "HIGH", True),
        ("DISTRESS", "LOW", True),
        ("CRITICAL", "HIGH", True),
        ("SEVERE", "HIGH", True),
        (None, "LOW", True),
    ],
)
def test_limit_violation_detection(
    monitoring: str | None, range_cond: str | None, expected: bool
) -> None:
    assert is_limit_violation(monitoring, range_cond) is expected


def test_normalise_value_handles_json_safe_and_unsupported_types() -> None:
    assert normalise_value(12.4) == (12.4, None)
    assert normalise_value(b"\x01\x02") == ("0102", "hex")
    dt = datetime(2025, 1, 2, 14, 0, tzinfo=timezone(timedelta(hours=2)))
    assert normalise_value(dt) == ("2025-01-02T12:00:00+00:00", "iso8601-utc")
    assert normalise_value([1, 2.5]) == ([1.0, 2.5], None)
    val, note = normalise_value({"nested": 1})
    assert val is None
    assert note and note.startswith("unsupported")


def test_yamcs_fixture_known_answer_table() -> None:
    """SW-TC-003: every fixture case reproduces its expected canonical observations."""

    fixture = load_fixture()
    start = utc("2025-01-02T12:00:00Z")
    stop = utc("2025-01-02T12:01:00Z")

    for case in fixture["cases"]:
        pv = parameter_value(case["yamcs"])
        archive = FixtureArchive([pv])
        adapter = YamcsArchiveAdapter(
            archive,
            instance=fixture["instance"],
            parameters=[pv.name],
            start=start,
            stop=stop,
            mdb_revision=fixture["mdb_revision"],
            parameter_units=fixture["units"],
        )

        observations = adapter.read()
        actual = [
            {
                "parameter_id": obs.parameter_id,
                "value": obs.value,
                "unit": obs.unit,
                "quality": obs.quality.value,
                "limit_violation": obs.metadata["limit_violation"],
                "raw_reference": obs.raw_reference,
            }
            for obs in observations
        ]
        assert actual == case["expected"], f"case {case['id']} mismatch"
        assert all(obs.event_time.absolute.tzinfo == timezone.utc for obs in observations)
        assert all(obs.source_reference.commit == fixture["mdb_revision"] for obs in observations)
        assert all(
            obs.source_reference.file_name == "yamcs://avion-eps/ParameterArchive"
            for obs in observations
        )


def test_yamcs_adapter_disables_realtime_cache_for_reproducibility() -> None:
    fixture = load_fixture()
    archive = FixtureArchive(fixture_values())
    adapter = YamcsArchiveAdapter(
        archive,
        instance=fixture["instance"],
        parameters=["/AVION/EPS/BatteryVoltage"],
        start=utc("2025-01-02T12:00:00Z"),
        stop=utc("2025-01-02T12:01:00Z"),
        parameter_units=fixture["units"],
    )

    adapter.read()

    assert len(archive.calls) == 1
    method, param, kwargs = archive.calls[0]
    assert method == "list_parameter_values"
    assert param == "/AVION/EPS/BatteryVoltage"
    assert kwargs["source"] == "ParameterArchive"
    assert kwargs["parameter_cache"] is None


def test_yamcs_adapter_validates_constructor_inputs() -> None:
    archive = FixtureArchive([])
    start = utc("2025-01-02T12:00:00Z")
    stop = utc("2025-01-02T12:01:00Z")

    with pytest.raises(ValueError, match="instance"):
        YamcsArchiveAdapter(archive, instance="", parameters=["/P"], start=start, stop=stop)

    with pytest.raises(ValueError, match="at least one"):
        YamcsArchiveAdapter(archive, instance="sim", parameters=[], start=start, stop=stop)

    with pytest.raises(ValueError, match="timezone-aware"):
        YamcsArchiveAdapter(
            archive,
            instance="sim",
            parameters=["/P"],
            start=datetime(2025, 1, 2, 12, 0),
            stop=stop,
        )

    with pytest.raises(ValueError, match="after start"):
        YamcsArchiveAdapter(archive, instance="sim", parameters=["/P"], start=start, stop=start)


def test_interval_replay_run_id_is_reproducible_across_timezones_and_hosts(tmp_path: Path) -> None:
    """SW-TC-010 / SYS-TC-013: same data gives identical run_id regardless of TZ or host."""

    fixture = load_fixture()
    values = fixture_values()
    params = ["/AVION/EPS/BatteryVoltage", "/AVION/EPS/BatteryCurrent"]

    adapter_utc = YamcsArchiveAdapter(
        FixtureArchive(values),
        instance=fixture["instance"],
        parameters=params,
        start=utc("2025-01-02T12:00:00Z"),
        stop=utc("2025-01-02T12:01:00Z"),
        mdb_revision=fixture["mdb_revision"],
        parameter_units=fixture["units"],
    )
    req_utc = IntervalReplayRequest(
        source_id=adapter_utc.source_id,
        parameters=adapter_utc.parameters,
        start=adapter_utc.start,
        stop=adapter_utc.stop,
        configuration_id="yamcs-ParameterArchive/1",
        mapping_version=ADAPTER_VERSION,
        source_revision=fixture["mdb_revision"],
        access={"host": "localhost:8090", "yamcs_version": "5.14.2"},
    )
    first = replay_interval(adapter_utc, req_utc, destination=tmp_path / "run1")

    cet = timezone(timedelta(hours=1))
    adapter_cet = YamcsArchiveAdapter(
        FixtureArchive(values),
        instance=fixture["instance"],
        parameters=list(reversed(params)),
        start=datetime(2025, 1, 2, 13, 0, tzinfo=cet),
        stop=datetime(2025, 1, 2, 13, 1, tzinfo=cet),
        mdb_revision=fixture["mdb_revision"],
        parameter_units=fixture["units"],
    )
    req_cet = IntervalReplayRequest(
        source_id=adapter_cet.source_id,
        parameters=adapter_cet.parameters,
        start=adapter_cet.start,
        stop=adapter_cet.stop,
        configuration_id="yamcs-ParameterArchive/1",
        mapping_version=ADAPTER_VERSION,
        source_revision=fixture["mdb_revision"],
        access={"host": "yamcs:8090", "yamcs_version": "5.14.2"},
    )
    second = replay_interval(adapter_cet, req_cet, destination=tmp_path / "run2")

    assert first.run_id == second.run_id
    assert first.identity_sha256 == second.identity_sha256
    assert first.observation_identity_sha256 == second.observation_identity_sha256
    assert first.manifest["limit_violation_count"] == 2
    assert first.manifest["missing_provenance"] == []
    assert first.manifest["quality_counts"] == {
        "invalid": 2,
        "missing": 1,
        "stale": 2,
        "unknown": 1,
        "valid": 6,
    }


def test_normalise_value_rejects_nan_and_infinity(tmp_path: Path) -> None:
    """Non-finite IEEE-754 floats must degrade to INVALID and never emit illegal JSON."""
    import json

    for bad in (float("nan"), float("inf"), float("-inf"), [1.0, float("nan")]):
        val, note = normalise_value(bad)
        assert val is None
        assert note and "non-finite" in note

    nan_pv = parameter_value(
        {
            "id": {"name": "/AVION/EPS/BatteryVoltage"},
            "rawValue": {"type": "UINT32", "uint32Value": 0},
            "engValue": {"type": "DOUBLE", "doubleValue": "NaN"},
            "generationTime": "2025-01-02T12:00:00Z",
            "acquisitionStatus": "ACQUIRED",
        }
    )
    adapter = YamcsArchiveAdapter(
        FixtureArchive([nan_pv]),
        instance="avion-eps",
        parameters=["/AVION/EPS/BatteryVoltage"],
        start=utc("2025-01-02T12:00:00Z"),
        stop=utc("2025-01-02T12:01:00Z"),
        mdb_revision="xtce-1.0",
        parameter_units={"/AVION/EPS/BatteryVoltage": "V"},
    )
    req = IntervalReplayRequest(
        source_id=adapter.source_id,
        parameters=adapter.parameters,
        start=adapter.start,
        stop=adapter.stop,
        source_revision="xtce-1.0",
    )
    result = replay_interval(adapter, req, destination=tmp_path)
    eng = next(o for o in result.observations if o.parameter_id.endswith(".ENG"))
    assert eng.quality is DataQuality.INVALID
    assert eng.value == ""
    parsed = json.loads(result.manifest_path.read_text(encoding="utf-8"))
    assert parsed["quality_counts"] == {"invalid": 1, "valid": 1}
