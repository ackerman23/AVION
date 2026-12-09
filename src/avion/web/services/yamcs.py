"""Read-only Yamcs archive service for the AVION web workspace."""

from __future__ import annotations

import json
import math
import os
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Optional
from urllib.error import URLError
from urllib.request import urlopen

from avion.core.interval_replay import IntervalReplayRequest, replay_interval
from avion.core.models import DataQuality
from avion.plugins.yamcs import ADAPTER_VERSION, YamcsArchiveAdapter
from avion.web.services import birds as birds_service

DEFAULT_YAMCS_HOST = "localhost:8090"
DEFAULT_YAMCS_INSTANCE = "avion-eps"
DEFAULT_PARAMETERS = (
    "/AVION/EPS/BatteryVoltage",
    "/AVION/EPS/BatteryCurrent",
    "/AVION/EPS/BatteryTemperature",
)
ALL_EPS_PARAMETERS: tuple[dict[str, str], ...] = (
    {"name": "/AVION/EPS/BatteryVoltage", "unit": "V"},
    {"name": "/AVION/EPS/BatteryCurrent", "unit": "mA"},
    {"name": "/AVION/EPS/BatteryTemperature", "unit": "degC"},
    {"name": "/AVION/EPS/PanelPyTemperature", "unit": "degC"},
    {"name": "/AVION/EPS/PanelPyVoltage", "unit": "mV"},
    {"name": "/AVION/EPS/PanelPyCurrent", "unit": "mA"},
)
WINDOW_PRESETS: tuple[tuple[str, str, int], ...] = (
    ("latest_10", "Latest 10 archived samples", 10),
    ("latest_25", "Latest 25 archived samples", 25),
    ("latest_50", "Latest 50 archived samples", 50),
    ("latest_100", "Latest 100 archived samples", 100),
)
PRESET_COUNTS: dict[str, int] = {key: count for key, _label, count in WINDOW_PRESETS}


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


def parse_picker_utc(value: str) -> datetime:
    """Parse either ISO-8601 with offset or HTML datetime-local (interpreted as UTC)."""

    cleaned = value.strip().replace("Z", "+00:00")
    parsed = datetime.fromisoformat(cleaned)
    if parsed.tzinfo is None:
        return parsed.replace(tzinfo=timezone.utc)
    return parsed.astimezone(timezone.utc)


def _default_client_factory():
    try:
        from yamcs.client import YamcsClient
    except ImportError as exc:
        raise RuntimeError("Yamcs support is not installed. Run: uv sync --extra yamcs") from exc
    return YamcsClient


def resolve_archive_window(
    *,
    plot_parameter: str,
    sample_limit: int = 25,
    instance: Optional[str] = None,
    host: Optional[str] = None,
    client_factory=None,
) -> tuple[str, str]:
    """Resolve exact [start, stop) UTC timestamps for the latest N archived samples."""

    if client_factory is None:
        client_factory = _default_client_factory()

    target_host = host or yamcs_host()
    target_instance = instance or yamcs_instance()
    client = client_factory(target_host)
    archive = client.get_archive(instance=target_instance)

    batch = list(
        archive.list_parameter_values(
            plot_parameter,
            descending=True,
            page_size=sample_limit,
            source="ParameterArchive",
            parameter_cache=None,
        )
    )[:sample_limit]
    if not batch:
        raise ValueError(
            "No archived samples in Yamcs yet. Click 'Start sending' above for a few seconds, then 'Stop sending'."
        )

    timestamps = sorted(
        (
            v.generation_time.replace(tzinfo=timezone.utc)
            if v.generation_time.tzinfo is None
            else v.generation_time.astimezone(timezone.utc)
        )
        for v in batch
    )
    start_dt = timestamps[0]
    stop_dt = timestamps[-1] + timedelta(milliseconds=1)
    return start_dt.isoformat(), stop_dt.isoformat()


def _format_yamcs_status(metadata: dict[str, Any]) -> str:
    validity = metadata.get("validity_status") or "UNKNOWN"
    monitoring = metadata.get("monitoring_result")
    range_cond = metadata.get("range_condition")
    if monitoring and range_cond:
        return f"{validity} \u00b7 {monitoring} ({range_cond})"
    if monitoring:
        return f"{validity} \u00b7 {monitoring}"
    return str(validity)


def _obs_utc(observation) -> datetime:
    event_time = observation.event_time
    absolute = getattr(event_time, "absolute", event_time)
    return absolute.astimezone(timezone.utc)


def yamcs_replay_context(
    *,
    plot_parameter: str,
    start: str,
    stop: str,
    parameters: Optional[list[str]] = None,
    instance: Optional[str] = None,
    host: Optional[str] = None,
    mdb_revision: Optional[str] = "xtce-1.0",
    client_factory=None,
) -> dict[str, Any]:
    """Execute a bounded read-only Yamcs replay and compute SVG plot geometry."""

    start_dt = parse_utc(start)
    stop_dt = parse_utc(stop)
    if stop_dt <= start_dt:
        raise ValueError("stop must be after start")
    if not plot_parameter:
        raise ValueError("at least one parameter must be selected")

    selected_params = list(parameters) if parameters else [item["name"] for item in ALL_EPS_PARAMETERS]
    if plot_parameter not in selected_params:
        selected_params.append(plot_parameter)

    if client_factory is None:
        client_factory = _default_client_factory()

    target_host = host or yamcs_host()
    target_instance = instance or yamcs_instance()
    client = client_factory(target_host)
    server_info = client.get_server_info()
    mdb = client.get_mdb(instance=target_instance)
    units: dict[str, str] = {}
    for name in selected_params:
        try:
            param = mdb.get_parameter(name)
            if param.units:
                units[name] = param.units[0]
        except Exception:
            continue

    archive = client.get_archive(instance=target_instance)
    adapter = YamcsArchiveAdapter(
        archive,
        instance=target_instance,
        parameters=selected_params,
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

    eng_id = f"{plot_parameter}.ENG"
    raw_id = f"{plot_parameter}.RAW"
    raw_by_ts = {
        _obs_utc(obs): obs.value
        for obs in result.observations
        if obs.parameter_id == raw_id
    }
    eng_observations = sorted(
        (obs for obs in result.observations if obs.parameter_id == eng_id),
        key=_obs_utc,
    )

    plot_unit = units.get(plot_parameter) or (
        eng_observations[0].unit if eng_observations else "unspecified"
    )
    plot_points: list[dict[str, Any]] = []
    plot_excluded: list[dict[str, Any]] = []

    t0: Optional[datetime] = None
    for obs in eng_observations:
        ts = _obs_utc(obs)
        if (
            obs.quality in {DataQuality.MISSING, DataQuality.INVALID}
            or not isinstance(obs.value, (int, float))
            or isinstance(obs.value, bool)
            or not math.isfinite(float(obs.value))
        ):
            plot_excluded.append(
                {
                    "utc": ts.isoformat(),
                    "reason": obs.quality_reason or obs.quality.value,
                }
            )
            continue
        if t0 is None:
            t0 = ts
        plot_points.append(
            {
                "time": round((ts - t0).total_seconds(), 6),
                "utc": ts.isoformat(),
                "value": float(obs.value),
                "unit": obs.unit,
                "raw_value": raw_by_ts.get(ts, "\u2014"),
                "status": _format_yamcs_status(obs.metadata),
                "limit_violation": bool(obs.metadata.get("limit_violation")),
            }
        )

    if plot_points:
        plotted_values = [pt["value"] for pt in plot_points]
        minimum: Optional[float] = min(plotted_values)
        maximum: Optional[float] = max(plotted_values)
        plot_latest: Optional[float] = plotted_values[-1]

        axis_min = float(minimum)
        axis_max = float(maximum)
        if axis_max == axis_min:
            axis_min -= 0.5
            axis_max += 0.5

        x_min = plot_points[0]["time"]
        x_max = plot_points[-1]["time"]
        x_axis_min = 0.0 if x_max == x_min else x_min
        x_axis_max = 1.0 if x_max == x_min else x_max
        plot_y_ticks = [axis_min + (axis_max - axis_min) * index / 4 for index in range(5)]
        plot_x_ticks = [x_axis_min + (x_axis_max - x_axis_min) * index / 4 for index in range(5)]

        for pt in plot_points:
            pt["svg_x"] = round(
                48.0 + ((pt["time"] - x_axis_min) / (x_axis_max - x_axis_min)) * 642.0,
                2,
            )
            pt["svg_y"] = round(
                190.0 - ((pt["value"] - axis_min) / (axis_max - axis_min)) * 170.0,
                2,
            )
        polyline_points = " ".join(f"{pt['svg_x']},{pt['svg_y']}" for pt in plot_points)
    else:
        minimum = None
        maximum = None
        plot_latest = None
        plot_y_ticks = []
        plot_x_ticks = []
        polyline_points = ""

    short_name = plot_parameter.rsplit("/", 1)[-1]
    window_start_label = (
        t0.strftime("%Y-%m-%d %H:%M:%S UTC") if t0 is not None else start_dt.strftime("%Y-%m-%d %H:%M:%S UTC")
    )
    if start_dt.date() == stop_dt.date():
        window_range_label = f"{start_dt.strftime('%H:%M:%S')} \u2192 {stop_dt.strftime('%H:%M:%S')} UTC"
    else:
        window_range_label = f"{start_dt.strftime('%m-%d %H:%M:%S')} \u2192 {stop_dt.strftime('%m-%d %H:%M:%S')} UTC"

    start_floor = start_dt.replace(microsecond=0)
    stop_ceil = stop_dt.replace(microsecond=0) + (
        timedelta(seconds=1) if stop_dt.microsecond > 0 else timedelta(0)
    )
    if stop_ceil <= start_floor:
        stop_ceil = start_floor + timedelta(seconds=1)

    return {
        "status": "ok",
        "run_id": result.run_id,
        "manifest_path": str(result.manifest_path),
        "manifest": result.manifest,
        "instance": target_instance,
        "plot_parameter": plot_parameter,
        "plot_label": f"{short_name} ({plot_parameter})",
        "plot_unit": plot_unit,
        "window_start_label": window_start_label,
        "window_range_label": window_range_label,
        "resolved_start": start_dt.isoformat(),
        "resolved_stop": stop_dt.isoformat(),
        "start_picker": start_floor.strftime("%Y-%m-%dT%H:%M:%S"),
        "stop_picker": stop_ceil.strftime("%Y-%m-%dT%H:%M:%S"),
        "plot_points": plot_points,
        "plot_excluded": plot_excluded,
        "plot_sample_count": len(plot_points),
        "plot_limit_violations": sum(1 for pt in plot_points if pt["limit_violation"]),
        "plot_minimum": minimum,
        "plot_maximum": maximum,
        "plot_latest": plot_latest,
        "plot_y_ticks": plot_y_ticks,
        "plot_x_ticks": plot_x_ticks,
        "polyline_points": polyline_points,
    }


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

    if not parameters:
        raise ValueError("at least one parameter must be selected")
    return yamcs_replay_context(
        plot_parameter=parameters[0],
        parameters=parameters,
        start=start,
        stop=stop,
        instance=instance,
        host=host,
        mdb_revision=mdb_revision,
        client_factory=client_factory,
    )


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
