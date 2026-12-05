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

    plot_points = []
    plot_excluded = []
    for value in values:
        row = value.source_reference.row
        relative_seconds = getattr(value.event_time, "relative_seconds", None)
        if relative_seconds is None:
            plot_excluded.append({"row": row, "reason": "timestamp unresolved"})
        elif not isinstance(value.value, (int, float)):
            plot_excluded.append({"row": row, "reason": "value blank"})
        else:
            plot_points.append({
                "time": relative_seconds,
                "value": float(value.value),
                "row": row,
            })

    # Statistics describe only what is drawn, never rows left out of the plot.
    plotted_values = [point["value"] for point in plot_points]
    minimum = min(plotted_values) if plotted_values else 0.0
    maximum = max(plotted_values) if plotted_values else 0.0
    plot_latest = plotted_values[-1] if plotted_values else None

    # The axis is widened for a flat series; the displayed statistics are not.
    axis_min, axis_max = minimum, maximum
    if axis_max == axis_min:
        axis_min -= 0.5
        axis_max += 0.5

    x_min = plot_points[0]["time"] if plot_points else 0.0
    x_max = plot_points[-1]["time"] if plot_points else 0.0
    plot_y_ticks = [
        axis_min + (axis_max - axis_min) * index / 4
        for index in range(5)
    ]
    plot_x_ticks = [
        x_min + (x_max - x_min) * index / 4
        for index in range(5)
    ]

    return {
        "manifest": result.manifest,
        "manifest_path": str(result.manifest_path),
        "observations": result.observations,
        "plot_points": plot_points,
        "plot_min": axis_min,
        "plot_max": axis_max,
        "plot_minimum": minimum,
        "plot_maximum": maximum,
        "plot_latest": plot_latest,
        "plot_sample_count": len(plot_points),
        "plot_excluded": plot_excluded,
        "plot_excluded_rows": _row_ranges([item["row"] for item in plot_excluded]),
        "evidence_refs": sorted(result.manifest.evidence_refs, key=_evidence_row),
        "plot_y_ticks": plot_y_ticks,
        "plot_x_ticks": plot_x_ticks,
        "satellite": satellite,
        "sheet": sheet,
        "first_row": first_row,
        "last_row": last_row,
    }


def _row_ranges(rows: list[int]) -> str:
    """Compact sorted rows, e.g. [4, 5, 6, 9] -> '4–6, 9'."""
    ordered = sorted(set(rows))
    if not ordered:
        return ""
    groups = []
    start = previous = ordered[0]
    for row in ordered[1:]:
        if row == previous + 1:
            previous = row
            continue
        groups.append((start, previous))
        start = previous = row
    groups.append((start, previous))
    return ", ".join(
        str(first) if first == last else f"{first}\u2013{last}"
        for first, last in groups
    )


def _evidence_row(reference: str) -> int:
    """Numeric row of '<file>#<sheet>:row-N' so rows display in source order.

    The manifest keeps its own text ordering so existing run identities are unchanged.
    """
    return int(reference.rsplit("row-", 1)[1])
