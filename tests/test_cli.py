"""CLI tests for info, sources, and read-only Yamcs replay."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from avion.cli import (
    EXIT_NO_DATA,
    EXIT_OK,
    EXIT_SOURCE_UNAVAILABLE,
    EXIT_USAGE,
    _replay_yamcs,
    main,
)
from yamcs_fixtures import FixtureClient, fixture_values, load_fixture


def test_cli_lists_read_only_sources(capsys) -> None:
    assert main(["sources"]) == 0
    output = capsys.readouterr().out
    assert "birds" in output
    assert "yamcs" in output


def test_cli_info_preserves_advisory_boundary(capsys) -> None:
    assert main(["info"]) == 0
    output = capsys.readouterr().out
    assert "advisory-only" in output
    assert "read-only data inputs" in output


def test_replay_yamcs_writes_manifest_and_warns_without_mdb_revision(
    tmp_path: Path, capsys
) -> None:
    fixture = load_fixture()
    client = FixtureClient("localhost:8090", values=fixture_values(), units=fixture["units"])

    code = _replay_yamcs(
        [
            "--instance",
            fixture["instance"],
            "--parameter",
            "/AVION/EPS/BatteryVoltage",
            "--start",
            "2025-01-02T12:00:00Z",
            "--stop",
            "2025-01-02T12:01:00Z",
            "--destination",
            str(tmp_path),
        ],
        client_factory=lambda _host: client,
    )

    captured = capsys.readouterr()
    assert code == EXIT_OK
    assert "missing provenance" in captured.err
    run_id, manifest_path_text = captured.out.strip().splitlines()
    manifest_path = Path(manifest_path_text)
    assert manifest_path.is_file()
    assert manifest_path.name == f"{run_id}.json"

    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    assert manifest["run_id"] == run_id
    assert manifest["missing_provenance"] == ["source_revision"]
    assert manifest["access"]["yamcs_version"] == "5.14.2"


def test_replay_yamcs_returns_no_data_on_empty_interval(tmp_path: Path, capsys) -> None:
    fixture = load_fixture()
    client = FixtureClient("localhost:8090", values=[], units=fixture["units"])

    code = _replay_yamcs(
        [
            "--instance",
            fixture["instance"],
            "--parameter",
            "/AVION/EPS/BatteryVoltage",
            "--start",
            "2025-01-02T12:00:00Z",
            "--stop",
            "2025-01-02T12:01:00Z",
            "--mdb-revision",
            fixture["mdb_revision"],
            "--destination",
            str(tmp_path),
        ],
        client_factory=lambda _host: client,
    )

    assert code == EXIT_NO_DATA
    assert "no observations found" in capsys.readouterr().err


def test_replay_yamcs_rejects_reversed_interval_and_naive_timestamps(capsys) -> None:
    code = _replay_yamcs(
        [
            "--instance",
            "avion-eps",
            "--parameter",
            "/AVION/EPS/BatteryVoltage",
            "--start",
            "2025-01-02T12:01:00Z",
            "--stop",
            "2025-01-02T12:00:00Z",
        ],
    )
    assert code == EXIT_USAGE
    assert "--stop must be after --start" in capsys.readouterr().err

    with pytest.raises(SystemExit) as exc:
        _replay_yamcs(
            [
                "--instance",
                "avion-eps",
                "--parameter",
                "/AVION/EPS/BatteryVoltage",
                "--start",
                "2025-01-02T12:00:00",
                "--stop",
                "2025-01-02T12:01:00Z",
            ],
        )
    assert exc.value.code == EXIT_USAGE


def test_replay_yamcs_reports_unreachable_server(tmp_path: Path, capsys) -> None:
    def failing_client(_host: str):
        raise ConnectionError("connection refused")

    code = _replay_yamcs(
        [
            "--instance",
            "avion-eps",
            "--parameter",
            "/AVION/EPS/BatteryVoltage",
            "--start",
            "2025-01-02T12:00:00Z",
            "--stop",
            "2025-01-02T12:01:00Z",
            "--destination",
            str(tmp_path),
        ],
        client_factory=failing_client,
    )

    assert code == EXIT_SOURCE_UNAVAILABLE
    assert "ConnectionError" in capsys.readouterr().err
