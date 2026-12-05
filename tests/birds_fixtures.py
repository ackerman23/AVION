"""Synthetic BIRDS workbook builder shared by tests."""

from pathlib import Path

import openpyxl

from avion.plugins.eps.birds import PARAMETER_MAPPING


def write_workbook(path: Path, timestamp_values: list[object]) -> None:
    workbook = openpyxl.Workbook()
    sheet = workbook.active
    sheet.title = "23 October 2020"
    sheet.append(("Time Stamp", *PARAMETER_MAPPING))

    for timestamp in timestamp_values:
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
