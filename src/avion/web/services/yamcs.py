"""Read-only Yamcs archive service for the AVION web workspace."""

from __future__ import annotations

import json
import os
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Optional
from urllib.error import URLError
from urllib.request import urlopen

from avion.core.interval_replay import IntervalReplayRequest, replay_interval
from avion.plugins.yamcs import ADAPTER_VERSION, YamcsArchiveAdapter
from avion.web.services import birds as birds_service

DEFAULT_YAMCS_HOST = "localhost:8090"
DEFAULT_YAMCS_INSTANCE = "avion-eps"
DEFAULT_PARAMETERS = (
    "/AVION/EPS/BatteryVoltage",
    "/AVION/EPS/BatteryCurrent",
    "/AVION/EPS/BatteryTemperature",
)


def yamcs_host() -> str:
    return os.getenv("AVION_YAMCS_HOST", DEFAULT_YAMCS_HOST).strip() or DEFAULT_YAMCS_HOST


def yamcs_instance() -> str:
    return os.getenv("AVION_YAMCS_INSTANCE", DEFAULT_YAMCS_INSTANCE).strip() or DEFAULT_YAMCS_INSTANCE


def _get_json(url: str, timeout: float = 1.5) -> dict[str, Any]:
    with urlopen(url, timeout=timeout) as response:
        return json.loads(response.read().decode("utf-8"))


def yamcs_status(
    host: Optional[str] = None,
    instance: Optional[str] = None,
) -> dict[str, Any]:
    """Probe Yamcs sysinfo and MDB parameter list (read-only, short timeout)."""

    target_host = host or yamcs_host()
    target_instance = instance or yamcs_instance()
    base = target_host if target_host.startswith(("http://", "https://")) else f"http://{target_host}"

    try:
        sysinfo = _get_json(f"{base}/api/sysinfo")
        mdb = _get_json(f"{base}/api/mdb/{target_instance}/parameters?limit=50")
    except (URLError, OSError, ValueError) as exc:
        return {
            "available": False,
            "host": target_host,
            "instance": target_instance,
            "version": None,
            "parameters": [],
            "error": str(exc),
        }

    parameters = []
    for item in mdb.get("parameters", []):
        if item.get("dataSource") != "TELEMETERED":
            continue
        qname = item.get("qualifiedName", "")
        if qname.startswith("/AVION/EPS/CCSDS_"):
            continue
        unit_set = item.get("type", {}).get("unitSet") or []
        unit = unit_set[0].get("unit", "unspecified") if unit_set else "unspecified"
        parameters.append({"name": qname, "unit": unit})

    return {
        "available": True,
        "host": target_host,
        "instance": target_instance,
        "version": sysinfo.get("yamcsVersion"),
        "parameters": parameters,
        "error": None,
    }


def parse_utc(value: str) -> datetime:
    parsed = datetime.fromisoformat(value.strip().replace("Z", "+00:00"))
    if parsed.tzinfo is None:
        raise ValueError("timestamp must include a UTC offset")
    return parsed.astimezone(timezone.utc)


def run_yamcs_replay(
    *,
    parameters: list[str],
    start: str,
    stop: str,
    instance: Optional[str] = None,
    host: Optional[str] = None,
    mdb_revision: Optional[str] = None,
    client_factory=None,
) -> dict[str, Any]:
    """Execute a bounded read-only Yamcs replay and write its manifest."""

    start_dt = parse_utc(start)
    stop_dt = parse_utc(stop)
    if stop_dt <= start_dt:
        raise ValueError("stop must be after start")
    if not parameters:
        raise ValueError("at least one parameter must be selected")

    if client_factory is None:
        from yamcs.client import YamcsClient

        client_factory = YamcsClient

    target_host = host or yamcs_host()
    target_instance = instance or yamcs_instance()
    client = client_factory(target_host)
    server_info = client.get_server_info()
    mdb = client.get_mdb(instance=target_instance)
    units: dict[str, str] = {}
    for name in parameters:
        param = mdb.get_parameter(name)
        if param.units:
            units[name] = param.units[0]

    archive = client.get_archive(instance=target_instance)
    adapter = YamcsArchiveAdapter(
        archive,
        instance=target_instance,
        parameters=parameters,
        start=start_dt,
        stop=stop_dt,
        mdb_revision=mdb_revision or None,
        parameter_units=units,
    )
    request = IntervalReplayRequest(
        source_id=adapter.source_id,
        parameters=adapter.parameters,
        start=adapter.start,
        stop=adapter.stop,
        configuration_id="yamcs-ParameterArchive/1",
        mapping_version=ADAPTER_VERSION,
        source_revision=mdb_revision or None,
        access={
            "host": target_host,
            "yamcs_version": getattr(server_info, "version", None),
            "archive_source": "ParameterArchive",
        },
    )
    result = replay_interval(
        adapter,
        request,
        destination=birds_service.RUN_ROOT,
    )
    return {
        "status": "ok",
        "run_id": result.run_id,
        "manifest_path": str(result.manifest_path),
        "manifest": result.manifest,
    }


def recent_yamcs_runs(limit: int = 8) -> list[dict[str, Any]]:
    """Return recent Yamcs replay manifests stored in RUN_ROOT."""

    root: Path = birds_service.RUN_ROOT
    if not root.exists():
        return []
    files = sorted(
        root.glob("replay-yamcs-*.json"),
        key=lambda path: path.stat().st_mtime,
        reverse=True,
    )
    runs: list[dict[str, Any]] = []
    for path in files[:limit]:
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        runs.append(
            {
                "run_id": data.get("run_id", path.stem),
                "observation_count": data.get("observation_count", 0),
                "limit_violation_count": data.get("limit_violation_count", 0),
                "start": data.get("replay", {}).get("start", ""),
                "stop": data.get("replay", {}).get("stop", ""),
                "parameters": data.get("replay", {}).get("parameters", []),
                "quality_counts": data.get("quality_counts", {}),
                "source_revision": data.get("source_revision"),
                "yamcs_version": data.get("access", {}).get("yamcs_version"),
            }
        )
    return runs
