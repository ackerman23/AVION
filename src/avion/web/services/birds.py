"""BIRDS data access used by web routes."""

import os
from pathlib import Path
from typing import Optional

import openpyxl

from avion.core.replay import ReplayRequest, replay_bounded
from avion.plugins.eps.birds import BIRDSWorkbookAdapter

BIRDS_COMMIT = "67ad4435c5329abde65afc16e30d725cd5f2653c"
BIRDS_WORKBOOKS = {
    "UGUISU": "UGUISU.xlsx",
    "RAAVANA": "RAAVANA.xlsx",
    "NEPALISAT": "NEPALISAT.xlsx",
    "TSURU": "TSURU.xlsx",
}
BIRDS_ROOT = Path(os.getenv("AVION_DATA_DIR", "data/raw/birds")) / BIRDS_COMMIT
RUN_ROOT = Path(os.getenv("AVION_RUN_DIR", "data/runs"))
UGUISU_SHA256 = "4eac4d50e584ac96ba94936b6cd6fe6140b3ab862153b87408bd6911ca88c140"
VALIDATED_SATELLITES = ("UGUISU",)


def birds_workbook(satellite: str) -> Optional[Path]:
    name = BIRDS_WORKBOOKS.get(satellite)
    if name is None:
        return None
    path = BIRDS_ROOT / name
    return path if path.is_file() else None


def workbook_sheets(path: Path) -> list[str]:
    workbook = openpyxl.load_workbook(path, read_only=True, data_only=True)
    try:
        return list(workbook.sheetnames)
    finally:
        workbook.close()


def replay_context(
    satellite: str,
    sheet: str,
    first_row: int,
    last_row: int,
) -> Optional[dict]:
    path = birds_workbook(satellite)
    if path is None:
        return None

    adapter = BIRDSWorkbookAdapter(
        path,
        satellite=satellite,
        sheet_name=sheet,
        expected_sha256=UGUISU_SHA256 if satellite == "UGUISU" else None,
    )
    result = replay_bounded(
        adapter,
        ReplayRequest(
            source_id="birds:eps",
            satellite=satellite,
            sheet=sheet,
            first_row=first_row,
            last_row=last_row,
            configuration_id="birds-eps-offline/1",
            mapping_version="birds-eps-header/1",
        ),
        destination=RUN_ROOT,
    )

    values = [
        observation
        for observation in result.observations
        if observation.parameter_id == "EPS.BATTERY.VOLTAGE.V"
    ]
    numeric_values = [
        float(value.value)
        for value in values
        if isinstance(value.value, (int, float))
    ]
    minimum = min(numeric_values) if numeric_values else 0.0
    maximum = max(numeric_values) if numeric_values else 0.0
    if maximum == minimum:
        maximum = minimum + 1.0

    plot_points = []
    for value in values:
        event_time = value.event_time
        if not hasattr(event_time, "relative_seconds"):
            continue
        if event_time.relative_seconds is None:
            continue
        if isinstance(value.value, (int, float)):
            plot_points.append({
                "time": event_time.relative_seconds,
                "value": float(value.value),
                "row": value.source_reference.row,
            })

    x_min = plot_points[0]["time"] if plot_points else 0.0
    x_max = plot_points[-1]["time"] if plot_points else 0.0
    plot_y_ticks = [
        minimum + (maximum - minimum) * index / 4
        for index in range(5)
    ]
    plot_x_ticks = [
        x_min + (x_max - x_min) * index / 4
        for index in range(5)
    ]
    plot_latest = numeric_values[-1] if numeric_values else None

    return {
        "manifest": result.manifest,
        "manifest_path": str(result.manifest_path),
        "observations": result.observations,
        "plot_points": plot_points,
        "plot_min": minimum,
        "plot_max": maximum,
        "plot_minimum": minimum,
        "plot_maximum": maximum,
        "plot_latest": plot_latest,
        "plot_sample_count": len(plot_points),
        "plot_y_ticks": plot_y_ticks,
        "plot_x_ticks": plot_x_ticks,
        "satellite": satellite,
        "sheet": sheet,
        "first_row": first_row,
        "last_row": last_row,
    }
