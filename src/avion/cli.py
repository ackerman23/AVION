"""AVION command-line smoke path."""

import sys
from typing import List, Optional
import argparse


def main(argv: Optional[List[str]] = None) -> int:
    arguments = list(sys.argv[1:] if argv is None else argv)
    if not arguments:
        print("Usage: avion [info|replay-birds]")
        return 2
    if arguments == ["info"]:
        print("AVION 0.1.0")
        print("Mode: ground-first, advisory-only, read-only data inputs")
        print("Core: mission-agnostic")
        print("Reference plugin slot: EPS")
        return 0
    if arguments[0] == "replay-birds":
        return _replay_birds(arguments[1:])

    print("Usage: avion [info|replay-birds]")
    return 2


def _replay_birds(arguments: List[str]) -> int:
    from avion.core.replay import ReplayRequest, replay_bounded
    from avion.plugins.eps.birds import BIRDSWorkbookAdapter

    parser = argparse.ArgumentParser(prog="avion replay-birds")
    parser.add_argument("workbook")
    parser.add_argument("--satellite", default="UGUISU")
    parser.add_argument("--sheet", default="23 October 2020")
    parser.add_argument("--first-row", type=int, default=2)
    parser.add_argument("--last-row", type=int, default=101)
    parser.add_argument("--destination", default="data/runs")
    options = parser.parse_args(arguments)

    adapter = BIRDSWorkbookAdapter(
        options.workbook,
        satellite=options.satellite,
        sheet_name=options.sheet,
    )
    request = ReplayRequest(
        source_id="birds:eps",
        satellite=options.satellite,
        sheet=options.sheet,
        first_row=options.first_row,
        last_row=options.last_row,
        configuration_id="birds-eps-offline/1",
        mapping_version="birds-eps-header/1",
    )
    result = replay_bounded(
        adapter,
        request,
        destination=options.destination,
    )
    print(result.manifest.run_id)
    print(result.manifest_path)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
