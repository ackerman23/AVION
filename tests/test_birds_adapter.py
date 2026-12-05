from pathlib import Path

import openpyxl
import pytest

from avion.core.models import DataQuality, ObservationTime
from avion.core.replay import ReplayRequest, replay_bounded
from avion.plugins.eps.birds import BIRDSWorkbookAdapter, PARAMETER_MAPPING


def write_workbook(path: Path, timestamp_values: list[object]) -> None:
    workbook = openpyxl.Workbook()
    sheet = workbook.active
    sheet.title = "23 October 2020"
    sheet.append(("Time Stamp", *PARAMETER_MAPPING))

    for row_number, timestamp in enumerate(timestamp_values, start=2):
        row: list[object] = [timestamp]
        for header in tuple(PARAMETER_MAPPING):
            if header in ("Tpy (raw)", "Vbat (raw)", "Ibatt(raw)", "Tbatt raw)"):
                row.append("06AD")
            elif header == "Tpy (\u00b0C)":
                row.append(-1.47)
            elif header.endswith("(raw)") or "(raw)" in header:
                row.append("06AD")
            elif "(V)" in header or "(mV)" in header or "(mA)" in header or "\u2103" in header:
                row.append(1.0)
            else:
                row.append("06AD")
        sheet.append(row)

    workbook.save(path)


def test_birds_adapter_maps_raw_and_converted_observations(tmp_path: Path) -> None:
    workbook_path = tmp_path / "UGUISU.xlsx"
    write_workbook(workbook_path, [0])

    result = BIRDSWorkbookAdapter(
        workbook_path,
        satellite="UGUISU",
        sheet_name="23 October 2020",
    ).import_sheet()

    raw = next(
        item for item in result.observations
        if item.parameter_id == "EPS.PANEL.TPY.RAW"
    )
    converted = next(
        item for item in result.observations
        if item.parameter_id == "EPS.PANEL.TPY.DEGC"
    )

    assert raw.value == "06AD"
    assert raw.unit == "encoded"
    assert converted.value == -1.47
    assert converted.unit == "degC"
    assert converted.raw_reference == "EPS.PANEL.TPY.RAW"
    assert raw.source_reference.sheet == "23 October 2020"
    assert raw.source_reference.row == 2
    assert raw.source_reference.file_sha256
    assert isinstance(raw.event_time, ObservationTime)
    assert raw.event_time.relative_seconds == 0.0


def test_birds_adapter_reports_blank_timestamp_as_unresolved(tmp_path: Path) -> None:
    workbook_path = tmp_path / "UGUISU.xlsx"
    write_workbook(workbook_path, [None])

    result = BIRDSWorkbookAdapter(
        workbook_path,
        satellite="UGUISU",
        sheet_name="23 October 2020",
    ).import_sheet()

    observation = result.observations[0]
    assert observation.quality is DataQuality.MISSING
    assert observation.quality_reason == "source timestamp cell was blank"
    assert isinstance(observation.event_time, ObservationTime)
    assert observation.event_time.unresolved is True
    assert observation.event_time.source_row == 2
    assert result.quality.blank_timestamp_rows == (2,)


def test_birds_adapter_reports_duplicate_and_irregular_timestamps(tmp_path: Path) -> None:
    workbook_path = tmp_path / "UGUISU.xlsx"
    write_workbook(workbook_path, [0, 0, 10])

    result = BIRDSWorkbookAdapter(
        workbook_path,
        satellite="UGUISU",
        sheet_name="23 October 2020",
    ).import_sheet()

    assert result.quality.duplicate_timestamp_rows == (3,)
    assert result.quality.irregular_timestamp_rows == (4,)


def test_birds_adapter_rejects_expected_hash_mismatch(tmp_path: Path) -> None:
    workbook_path = tmp_path / "UGUISU.xlsx"
    write_workbook(workbook_path, [0])

    adapter = BIRDSWorkbookAdapter(
        workbook_path,
        satellite="UGUISU",
        sheet_name="23 October 2020",
        expected_sha256="0" * 64,
    )

    with pytest.raises(ValueError, match="SHA-256 mismatch"):
        adapter.import_sheet()


def test_bounded_birds_replay_writes_deterministic_manifest(tmp_path: Path) -> None:
    workbook_path = tmp_path / "UGUISU.xlsx"
    write_workbook(workbook_path, [0, 5, 10])
    adapter = BIRDSWorkbookAdapter(
        workbook_path,
        satellite="UGUISU",
        sheet_name="23 October 2020",
    )
    request = ReplayRequest(
        source_id="birds:eps",
        satellite="UGUISU",
        sheet="23 October 2020",
        first_row=2,
        last_row=3,
    )

    first = replay_bounded(
        adapter,
        request,
        destination=tmp_path / "runs",
    )
    second = replay_bounded(
        adapter,
        request,
        destination=tmp_path / "runs-second",
    )

    assert first.manifest.identity_sha256 == second.manifest.identity_sha256
    assert first.manifest.run_id == second.manifest.run_id
    assert first.manifest.source_row_count == 2
    assert first.manifest.observation_count > 0
    assert first.manifest.configuration_id == "default"
    assert first.manifest.mapping_version == "source-mapping/1"
    assert first.manifest_path.read_text(encoding="utf-8")
