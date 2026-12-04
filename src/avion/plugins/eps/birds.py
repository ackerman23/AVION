"""Read-only adapter for the BIRDS EPS XLSX datasets."""

from __future__ import annotations

import hashlib
from collections import Counter
from dataclasses import dataclass, replace
from pathlib import Path
from typing import Iterable, Optional

import openpyxl

from avion.core.models import (
    DataQuality,
    ObservationTime,
    SourceReference,
    TelemetryObservation,
)


BIRDS_COMMIT = "67ad4435c5329abde65afc16e30d725cd5f2653c"


@dataclass(frozen=True)
class BirdsQualityReport:
    satellite: str
    sheet: str
    data_rows: int
    blank_cells: int
    blank_timestamp_rows: tuple[int, ...] = ()
    duplicate_timestamp_rows: tuple[int, ...] = ()
    irregular_timestamp_rows: tuple[int, ...] = ()
    header_warnings: tuple[str, ...] = ()


@dataclass(frozen=True)
class BirdsImportResult:
    observations: tuple[TelemetryObservation, ...]
    quality: BirdsQualityReport


def _parameter_mapping() -> dict[str, tuple[str, str, str]]:
    mapping: dict[str, tuple[str, str, str]] = {}
    for face in ("py", "px", "mz", "mx", "pz"):
        upper = face.upper()
        mapping[f"T{face} (raw)"] = (f"EPS.PANEL.T{upper}.RAW", "encoded", "")
        mapping[f"T{face} (\u00b0C)"] = (f"EPS.PANEL.T{upper}.DEGC", "degC", f"T{face} (raw)")
        mapping[f"V{face} (raw)"] = (f"EPS.PANEL.V{upper}.RAW", "encoded", "")
        mapping[f"V{face} (mV)"] = (f"EPS.PANEL.V{upper}.MV", "mV", f"V{face} (raw)")
        mapping[f"I{face} (raw)"] = (f"EPS.PANEL.I{upper}.RAW", "encoded", "")
        mapping[f"I{face} (mA)"] = (f"EPS.PANEL.I{upper}.MA", "mA", f"I{face} (raw)")

    mapping["Vbat (raw)"] = ("EPS.BATTERY.VOLTAGE.RAW", "encoded", "")
    mapping["Vbat (V)"] = ("EPS.BATTERY.VOLTAGE.V", "V", "Vbat (raw)")
    mapping["Ibatt(raw)"] = ("EPS.BATTERY.CURRENT.RAW", "encoded", "")
    mapping["Ibatt(mA)"] = ("EPS.BATTERY.CURRENT.MA", "mA", "Ibatt(raw)")
    mapping["Tbatt raw)"] = ("EPS.BATTERY.TEMPERATURE.RAW", "encoded", "")
    mapping["Tbatt (\u2103)"] = ("EPS.BATTERY.TEMPERATURE.DEGC", "degC", "Tbatt raw)")
    return mapping


PARAMETER_MAPPING = _parameter_mapping()


class BIRDSWorkbookAdapter:
    source_id = "birds:eps"

    def __init__(
        self,
        workbook_path: str | Path,
        satellite: str,
        sheet_name: str,
        commit: str = BIRDS_COMMIT,
        license_id: str = "MIT",
        expected_sha256: Optional[str] = None,
    ) -> None:
        self.workbook_path = Path(workbook_path)
        self.satellite = satellite
        self.sheet_name = sheet_name
        self.commit = commit
        self.license_id = license_id
        self.expected_sha256 = expected_sha256

    def _sha256(self) -> str:
        digest = hashlib.sha256()
        with self.workbook_path.open("rb") as source:
            for chunk in iter(lambda: source.read(1024 * 1024), b""):
                digest.update(chunk)
        return digest.hexdigest()

    def read(self) -> Iterable[TelemetryObservation]:
        return self.import_sheet().observations

    def import_sheet(self) -> BirdsImportResult:
        if not self.workbook_path.is_file():
            raise FileNotFoundError(self.workbook_path)

        file_sha256 = self._sha256()
        if self.expected_sha256 is not None:
            expected = self.expected_sha256.lower()
            if file_sha256 != expected:
                raise ValueError(
                    f"workbook SHA-256 mismatch: expected {expected}, got {file_sha256}"
                )
        workbook = openpyxl.load_workbook(
            self.workbook_path,
            read_only=True,
            data_only=True,
        )
        if self.sheet_name not in workbook.sheetnames:
            workbook.close()
            raise ValueError(f"sheet not found: {self.sheet_name}")

        worksheet = workbook[self.sheet_name]
        sheet_rows = list(worksheet.iter_rows(values_only=True))
        headers = tuple(sheet_rows[0])
        rows = sheet_rows[1:]
        header_warnings: list[str] = []

        for header in headers:
            if header not in PARAMETER_MAPPING and header != "Time Stamp":
                header_warnings.append(f"unmapped header: {header}")
        for header in ("Tbatt raw)", "Tbatt (\u2103)"):
            if header not in headers:
                continue
            if header == "Tbatt raw)":
                header_warnings.append("source header typo preserved: Tbatt raw)")

        blank_timestamp_rows: list[int] = []
        numeric_times: list[tuple[int, float]] = []
        for row_offset, row in enumerate(rows, start=2):
            timestamp = row[0]
            if timestamp is None:
                blank_timestamp_rows.append(row_offset)
            elif isinstance(timestamp, (int, float)):
                numeric_times.append((row_offset, float(timestamp)))
            else:
                blank_timestamp_rows.append(row_offset)

        duplicate_timestamp_rows = _duplicate_timestamp_rows(numeric_times)
        irregular_timestamp_rows = _irregular_timestamp_rows(numeric_times)

        observations: list[TelemetryObservation] = []
        blank_cells = 0
        data_rows = 0

        for row_offset, row in enumerate(rows, start=2):
            data_rows += 1
            timestamp = row[0]
            relative_seconds: Optional[float] = None

            if timestamp is None:
                blank_cells += 1
                event_time = ObservationTime(
                    unresolved=True,
                    source_sheet=self.sheet_name,
                    source_row=row_offset,
                )
            elif isinstance(timestamp, (int, float)):
                relative_seconds = float(timestamp)
                event_time = ObservationTime(
                    relative_seconds=relative_seconds,
                    source_epoch_id=f"birds:{self.satellite}:{self.sheet_name}",
                    source_sheet=self.sheet_name,
                    source_row=row_offset,
                )
            else:
                blank_cells += 1
                event_time = ObservationTime(
                    unresolved=True,
                    source_sheet=self.sheet_name,
                    source_row=row_offset,
                )

            row_quality = DataQuality.VALID
            row_quality_reason: Optional[str] = None
            if row_offset in blank_timestamp_rows:
                row_quality = DataQuality.MISSING
                row_quality_reason = "source timestamp cell was blank"
            elif row_offset in duplicate_timestamp_rows:
                row_quality = DataQuality.DUPLICATE
                row_quality_reason = "source timestamp was duplicated"
            elif row_offset in irregular_timestamp_rows:
                row_quality = DataQuality.TIME_MISALIGNED
                row_quality_reason = "source timestamp step differs from the sheet pattern"

            source_id = f"{self.source_id}:{self.satellite}"
            for column_index, header in enumerate(headers):
                if header == "Time Stamp":
                    continue
                if header not in PARAMETER_MAPPING:
                    continue

                value = row[column_index] if column_index < len(row) else None
                parameter_id, unit, raw_header = PARAMETER_MAPPING[header]
                quality = row_quality
                quality_reason = row_quality_reason

                if value is None:
                    blank_cells += 1
                    quality = DataQuality.MISSING
                    quality_reason = "source workbook cell was blank"

                source = SourceReference(
                    source_id=source_id,
                    commit=self.commit,
                    file_name=self.workbook_path.name,
                    file_sha256=file_sha256,
                    sheet=self.sheet_name,
                    row=row_offset,
                    license_id=self.license_id,
                )

                observations.append(
                    TelemetryObservation(
                        parameter_id=parameter_id,
                        value=value if value is not None else "",
                        unit=unit,
                        event_time=event_time,
                        quality=quality,
                        source_id=source_id,
                        source_reference=source,
                        quality_reason=quality_reason,
                        raw_reference=(
                            PARAMETER_MAPPING[raw_header][0] if raw_header else None
                        ),
                        metadata={"source_header": header},
                        subsystem="eps",
                    )
                )

        workbook.close()

        quality = BirdsQualityReport(
            satellite=self.satellite,
            sheet=self.sheet_name,
            data_rows=data_rows,
            blank_cells=blank_cells,
            blank_timestamp_rows=tuple(blank_timestamp_rows),
            duplicate_timestamp_rows=tuple(duplicate_timestamp_rows),
            irregular_timestamp_rows=tuple(irregular_timestamp_rows),
            header_warnings=tuple(header_warnings),
        )
        return BirdsImportResult(tuple(observations), quality)


def _duplicate_timestamp_rows(numeric_times: list[tuple[int, float]]) -> list[int]:
    seen: set[float] = set()
    duplicates: list[int] = []
    for row_offset, timestamp in numeric_times:
        if timestamp in seen:
            duplicates.append(row_offset)
        seen.add(timestamp)
    return duplicates


def _irregular_timestamp_rows(numeric_times: list[tuple[int, float]]) -> list[int]:
    if len(numeric_times) < 2:
        return []

    steps = Counter(
        round(current - previous, 6)
        for (_, previous), (_, current) in zip(numeric_times, numeric_times[1:])
    )
    normal_step = steps.most_common(1)[0][0]
    irregular: list[int] = []
    for (current_row, current), (_, previous) in zip(
        numeric_times[1:], numeric_times
    ):
        if round(current - previous, 6) != normal_step:
            irregular.append(current_row)
    return irregular
