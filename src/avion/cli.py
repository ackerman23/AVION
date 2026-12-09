"""AVION read-only replay command-line interface."""

import os
import sys
from typing import List, Optional
import argparse
from datetime import datetime


def main(argv: Optional[List[str]] = None) -> int:
    arguments = list(sys.argv[1:] if argv is None else argv)
    if not arguments:
        print("Usage: avion [info|sources|replay-birds|replay-yamcs]")
        return 2
    if arguments == ["info"]:
        print("AVION 0.1.0")
        print("Mode: ground-first, advisory-only, read-only data inputs")
        print("Core: mission-agnostic")
        print("Reference plugin slot: EPS")
        return 0
    if arguments == ["sources"]:
        print("birds")
        print("yamcs")
        return 0
    if arguments[0] == "replay-birds":
        return _replay_birds(arguments[1:])
    if arguments[0] == "replay-yamcs":
        return _replay_yamcs(arguments[1:])

    print("Usage: avion [info|sources|replay-birds|replay-yamcs]")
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


EXIT_OK = 0
EXIT_NO_DATA = 1
EXIT_USAGE = 2
EXIT_SOURCE_UNAVAILABLE = 3


def _parse_iso_datetime(value: str) -> datetime:
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError as error:
        raise argparse.ArgumentTypeError(f"invalid ISO 8601 timestamp: {value}") from error
    if parsed.tzinfo is None:
        raise argparse.ArgumentTypeError("timestamp must include a UTC offset")
    return parsed


def _yamcs_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="avion replay-yamcs",
        description="Read a bounded interval from a Yamcs Parameter Archive (read-only).",
    )
    parser.add_argument("--host", default=os.getenv("AVION_YAMCS_HOST", "localhost:8090"))
    parser.add_argument("--instance", required=True)
    parser.add_argument("--parameter", action="append", required=True)
    parser.add_argument("--start", required=True, type=_parse_iso_datetime,
                        help="inclusive start, ISO 8601 with UTC offset")
    parser.add_argument("--stop", required=True, type=_parse_iso_datetime,
                        help="exclusive stop, ISO 8601 with UTC offset")
    parser.add_argument("--source", default="ParameterArchive")
    parser.add_argument("--mdb-revision",
                        help="immutable identifier (e.g. git commit or SHA-256) of the XTCE MDB")
    parser.add_argument("--destination", default="data/runs")
    return parser


def _resolve_units(client, instance: str, parameters: List[str]) -> dict:
    """Read engineering units from the Yamcs MDB (read-only)."""

    mdb = client.get_mdb(instance=instance)
    units = {}
    for name in parameters:
        parameter = mdb.get_parameter(name)
        if parameter.units:
            units[name] = parameter.units[0]
    return units


def _replay_yamcs(arguments: List[str], client_factory=None) -> int:
    options = _yamcs_parser().parse_args(arguments)
    if options.stop <= options.start:
        print("--stop must be after --start", file=sys.stderr)
        return EXIT_USAGE

    if client_factory is None:
        try:
            from yamcs.client import YamcsClient
        except ImportError:
            print(
                "Yamcs support is not installed. Run: uv sync --extra yamcs",
                file=sys.stderr,
            )
            return EXIT_USAGE
        client_factory = YamcsClient

    from avion.core.interval_replay import IntervalReplayRequest, replay_interval
    from avion.plugins.yamcs import ADAPTER_VERSION, YamcsArchiveAdapter

    try:
        client = client_factory(options.host)
        server_info = client.get_server_info()
        units = _resolve_units(client, options.instance, options.parameter)
        archive = client.get_archive(instance=options.instance)
        adapter = YamcsArchiveAdapter(
            archive,
            instance=options.instance,
            parameters=options.parameter,
            start=options.start,
            stop=options.stop,
            source=options.source,
            mdb_revision=options.mdb_revision,
            parameter_units=units,
        )
        request = IntervalReplayRequest(
            source_id=adapter.source_id,
            parameters=adapter.parameters,
            start=adapter.start,
            stop=adapter.stop,
            configuration_id=f"yamcs-{options.source}/1",
            mapping_version=ADAPTER_VERSION,
            source_revision=options.mdb_revision,
            access={
                "host": options.host,
                "yamcs_version": getattr(server_info, "version", None),
                "archive_source": options.source,
            },
        )
        result = replay_interval(adapter, request, destination=options.destination)
    except ValueError as error:
        print(str(error), file=sys.stderr)
        return EXIT_NO_DATA
    except Exception as error:  # network, authentication, unknown parameter
        print(
            f"Yamcs request failed ({type(error).__name__}): {error}",
            file=sys.stderr,
        )
        return EXIT_SOURCE_UNAVAILABLE

    if result.manifest["missing_provenance"]:
        print(
            "warning: manifest is missing provenance: "
            + ", ".join(result.manifest["missing_provenance"])
            + " (pass --mdb-revision)",
            file=sys.stderr,
        )
    print(result.run_id)
    print(result.manifest_path)
    return EXIT_OK


if __name__ == "__main__":
    raise SystemExit(main())
