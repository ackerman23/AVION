"""Deterministic replay of an absolute-time interval and its run manifest.

Row-bounded workbook replay lives in ``avion.core.replay``. This module covers
sources that are addressed by an absolute UTC interval, such as ground-segment
archives. It reuses the same observation identity function so that both
manifest kinds hash observations identically.
"""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Optional

from avion.core.models import TelemetryObservation
from avion.core.ports import TelemetryAdapter
from avion.core.replay import _observation_identity

SCHEMA_VERSION = "avion-interval-replay-manifest/1"


def _canonical_json(payload: Any) -> bytes:
    return json.dumps(
        payload,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=True,
        allow_nan=False,
    ).encode("utf-8")


def _utc_iso(value: datetime) -> str:
    return value.astimezone(timezone.utc).isoformat()


@dataclass(frozen=True)
class IntervalReplayRequest:
    source_id: str
    parameters: tuple[str, ...]
    start: datetime
    stop: datetime
    configuration_id: str = "default"
    mapping_version: str = "source-mapping/1"
    source_revision: Optional[str] = None
    # Provenance that is recorded but deliberately excluded from run identity
    # (for example the server address used to reach an archive).
    access: dict[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        if not self.source_id:
            raise ValueError("source_id must not be empty")
        if not self.parameters:
            raise ValueError("at least one parameter is required")
        if self.start.tzinfo is None or self.stop.tzinfo is None:
            raise ValueError("start and stop must be timezone-aware")
        if self.stop <= self.start:
            raise ValueError("stop must be after start")


@dataclass(frozen=True)
class IntervalReplayResult:
    run_id: str
    identity_sha256: str
    observation_identity_sha256: str
    observations: tuple[TelemetryObservation, ...]
    manifest: dict[str, Any]
    manifest_path: Path


def _evidence_ref(observation: TelemetryObservation) -> str:
    event_time = observation.event_time
    absolute = getattr(event_time, "absolute", event_time)
    return (
        f"{observation.source_reference.file_name}#"
        f"{observation.parameter_id}@{_utc_iso(absolute)}"
    )


def replay_interval(
    adapter: TelemetryAdapter,
    request: IntervalReplayRequest,
    *,
    destination: str | Path,
    software_version: str = "0.1.0",
) -> IntervalReplayResult:
    """Read ``adapter`` once, hash the result and write a manifest.

    The run identity covers the request, the source revision and every
    observation. ``request.access`` is recorded but not hashed.
    """

    observations = tuple(adapter.read())
    if not observations:
        raise ValueError(
            f"no observations found for {request.source_id} between "
            f"{_utc_iso(request.start)} and {_utc_iso(request.stop)}"
        )

    quality_counts: dict[str, int] = {}
    limit_violations = 0
    identities: list[dict] = []
    evidence_refs: list[str] = []
    for observation in observations:
        quality_counts[observation.quality.value] = (
            quality_counts.get(observation.quality.value, 0) + 1
        )
        if observation.metadata.get("limit_violation"):
            limit_violations += 1
        identities.append(_observation_identity(observation))
        evidence_refs.append(_evidence_ref(observation))

    observation_identity_sha256 = hashlib.sha256(_canonical_json(identities)).hexdigest()
    missing_provenance = [] if request.source_revision else ["source_revision"]

    identity_payload = {
        "schema_version": SCHEMA_VERSION,
        "software_version": software_version,
        "replay": {
            "source_id": request.source_id,
            "parameters": sorted(request.parameters),
            "start": _utc_iso(request.start),
            "stop": _utc_iso(request.stop),
            "configuration_id": request.configuration_id,
            "mapping_version": request.mapping_version,
        },
        "source_revision": request.source_revision,
        "observation_count": len(observations),
        "quality_counts": dict(sorted(quality_counts.items())),
        "observation_identity_sha256": observation_identity_sha256,
    }
    identity_sha256 = hashlib.sha256(_canonical_json(identity_payload)).hexdigest()
    run_id = f"replay-{request.source_id.split(':', 1)[0]}-{identity_sha256[:16]}"

    manifest = {
        **identity_payload,
        "run_id": run_id,
        "identity_sha256": identity_sha256,
        "limit_violation_count": limit_violations,
        "missing_provenance": missing_provenance,
        "access": dict(sorted(request.access.items())),
        "evidence_refs": evidence_refs,
    }

    destination_path = Path(destination)
    destination_path.mkdir(parents=True, exist_ok=True)
    manifest_path = destination_path / f"{run_id}.json"
    manifest_path.write_text(
        json.dumps(manifest, sort_keys=True, indent=2, ensure_ascii=True, allow_nan=False) + "\n",
        encoding="utf-8",
    )

    return IntervalReplayResult(
        run_id=run_id,
        identity_sha256=identity_sha256,
        observation_identity_sha256=observation_identity_sha256,
        observations=observations,
        manifest=manifest,
        manifest_path=manifest_path,
    )
