"""AVION read-only replay command-line interface."""

import sys
from typing import List, Optional
import argparse
from datetime import datetime
from pathlib import Path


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


def _parse_iso_datetime(value: str) -> datetime:
    parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if parsed.tzinfo is None:
        raise argparse.ArgumentTypeError("timestamp must include a UTC offset")
    return parsed


def _replay_yamcs(arguments: List[str]) -> int:
    try:
        from yamcs.client import YamcsClient
    except ImportError:
        print(
            "Yamcs support is not installed. Run: uv sync --extra yamcs",
            file=sys.stderr,
        )
        return 2

    from avion.plugins.yamcs import YamcsArchiveAdapter

    parser = argparse.ArgumentParser(prog="avion replay-yamcs")
    parser.add_argument("--host", default="localhost:8090")
    parser.add_argument("--instance", required=True)
    parser.add_argument("--parameter", action="append", required=True)
    parser.add_argument("--start", required=True, type=_parse_iso_datetime)
    parser.add_argument("--stop", required=True, type=_parse_iso_datetime)
    parser.add_argument("--source", default="ParameterArchive")
    parser.add_argument("--mdb-revision")
    parser.add_argument("--destination", default="data/runs")
    options = parser.parse_args(arguments)

    client = YamcsClient(options.host)
    archive = client.get_archive(instance=options.instance)
    adapter = YamcsArchiveAdapter(
        archive,
        host=options.host,
        instance=options.instance,
        parameters=options.parameter,
        start=options.start,
        stop=options.stop,
        source=options.source,
        mdb_revision=options.mdb_revision,
    )
    observations = adapter.read()
    if not observations:
        print(
            "No parameter values found in the bounded interval.",
            file=sys.stderr,
        )
        return 1

    import hashlib
    import json

    payload_observations = []
    for observation in observations:
        event_time = observation.event_time
        payload_observations.append(
            {
                "parameter_id": observation.parameter_id,
                "value": observation.value,
                "unit": observation.unit,
                "event_time": event_time.absolute.isoformat(),
                "quality": observation.quality.value,
                "quality_reason": observation.quality_reason,
                "source_id": observation.source_id,
                "source_reference": {
                    "file_name": observation.source_reference.file_name,
                    "commit": observation.source_reference.commit,
                },
                "metadata": observation.metadata,
                "raw_reference": observation.raw_reference,
            }
        )

    payload = {
        "schema_version": "avion-yamcs-replay/1",
        "source": "yamcs",
        "host": options.host,
        "instance": options.instance,
        "parameters": options.parameter,
        "start": options.start.isoformat(),
        "stop": options.stop.isoformat(),
        "source_cache": options.source,
        "mdb_revision": options.mdb_revision,
        "observation_count": len(payload_observations),
        "observations": payload_observations,
    }
    identity = hashlib.sha256(
        json.dumps(
            payload,
            sort_keys=True,
            separators=(",", ":"),
            ensure_ascii=True,
        ).encode("utf-8")
    ).hexdigest()
    run_id = f"replay-yamcs-{identity[:16]}"

    destination = Path(options.destination)
    destination.mkdir(parents=True, exist_ok=True)
    run_dir = destination / run_id
    run_dir.mkdir(parents=True, exist_ok=True)
    manifest_path = run_dir / "manifest.json"
    payload["run_id"] = run_id
    payload["identity_sha256"] = identity
    manifest_path.write_text(
        json.dumps(payload, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )

    print(run_id)
    print(manifest_path)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
