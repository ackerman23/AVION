"""Deterministic bounded replay and run-manifest primitives."""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from pathlib import Path

from avion.core.models import TelemetryObservation
from avion.core.ports import TelemetryAdapter


SCHEMA_VERSION = "avion-replay-manifest/1"


@dataclass(frozen=True)
class ReplayRequest:
    source_id: str
    satellite: str
    sheet: str
    first_row: int
    last_row: int
    configuration_id: str = "default"
    mapping_version: str = "source-mapping/1"

    def __post_init__(self) -> None:
        if not self.source_id or not self.satellite or not self.sheet:
            raise ValueError("source_id, satellite and sheet must not be empty")
        if self.first_row < 2:
            raise ValueError("first_row must refer to a workbook data row (>= 2)")
        if self.last_row < self.first_row:
            raise ValueError("last_row must not precede first_row")


@dataclass(frozen=True)
class ReplayManifest:
    run_id: str
    schema_version: str
    software_version: str
    replay: ReplayRequest
    source_commit: Optional[str]
    source_file: Optional[str]
    source_sha256: Optional[str]
    observation_count: int
    source_row_count: int
    quality_counts: dict[str, int]
    evidence_refs: tuple[str, ...]
    identity_sha256: str
    observation_identity_sha256: str
    configuration_id: str
    mapping_version: str


@dataclass(frozen=True)
class ReplayResult:
    observations: tuple[TelemetryObservation, ...]
    manifest: ReplayManifest
    manifest_path: Path


def _observation_identity(observation: TelemetryObservation) -> dict:
    event_time = observation.event_time
    if hasattr(event_time, "absolute"):
        if event_time.absolute is not None:
            time_value = {
                "absolute": event_time.absolute.isoformat(),
            }
        elif event_time.relative_seconds is not None:
            time_value = {
                "relative_seconds": event_time.relative_seconds,
                "source_epoch_id": event_time.source_epoch_id,
            }
        else:
            time_value = {
                "unresolved": True,
                "source_sheet": event_time.source_sheet,
                "source_row": event_time.source_row,
            }
    else:
        time_value = {"absolute": event_time.isoformat()}

    source = observation.source_reference
    return {
        "parameter_id": observation.parameter_id,
        "value": observation.value,
        "unit": observation.unit,
        "event_time": time_value,
        "quality": observation.quality.value,
        "quality_reason": observation.quality_reason,
        "source": {
            "source_id": source.source_id,
            "commit": source.commit,
            "file_name": source.file_name,
            "file_sha256": source.file_sha256,
            "sheet": source.sheet,
            "row": source.row,
            "license_id": source.license_id,
        },
        "metadata": observation.metadata,
        "raw_reference": observation.raw_reference,
    }


def replay_bounded(
    adapter: TelemetryAdapter,
    request: ReplayRequest,
    *,
    destination: str | Path,
    software_version: str = "0.1.0",
) -> ReplayResult:
    source_rows = set(range(request.first_row, request.last_row + 1))
    observations = tuple(
        observation
        for observation in adapter.read()
        if observation.source_reference.sheet == request.sheet
        and observation.source_reference.row in source_rows
    )

    if not observations:
        raise ValueError(
            f"no observations found for sheet {request.sheet} "
            f"rows {request.first_row}-{request.last_row}"
        )

    source = observations[0].source_reference
    quality_counts: dict[str, int] = {}
    evidence_refs: list[str] = []
    identities: list[dict] = []

    seen_refs: set[str] = set()
    for observation in observations:
        quality_counts[observation.quality.value] = (
            quality_counts.get(observation.quality.value, 0) + 1
        )
        identity = _observation_identity(observation)
        identities.append(identity)

        ref = (
            f"{observation.source_reference.file_name}#"
            f"{observation.source_reference.sheet}:"
            f"row-{observation.source_reference.row}"
        )
        if ref not in seen_refs:
            seen_refs.add(ref)
            evidence_refs.append(ref)

    replay_payload = {
        "schema_version": SCHEMA_VERSION,
        "software_version": software_version,
        "replay": {
            "source_id": request.source_id,
            "satellite": request.satellite,
            "sheet": request.sheet,
            "first_row": request.first_row,
            "last_row": request.last_row,
            "configuration_id": request.configuration_id,
            "mapping_version": request.mapping_version,
        },
        "source": {
            "commit": source.commit,
            "file_name": source.file_name,
            "file_sha256": source.file_sha256,
        },
        "observation_count": len(observations),
        "source_row_count": len(source_rows.intersection(
            observation.source_reference.row
            for observation in observations
            if observation.source_reference.row is not None
        )),
        "quality_counts": dict(sorted(quality_counts.items())),
        "evidence_refs": tuple(sorted(evidence_refs)),
        "observation_identity_sha256": hashlib.sha256(
            json.dumps(
                identities,
                sort_keys=True,
                separators=(",", ":"),
                ensure_ascii=True,
            ).encode("utf-8")
        ).hexdigest(),
    }
    identity_bytes = json.dumps(
        replay_payload,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=True,
    ).encode("utf-8")
    identity_sha256 = hashlib.sha256(identity_bytes).hexdigest()
    run_id = f"replay-{identity_sha256[:16]}"

    manifest = ReplayManifest(
        run_id=run_id,
        schema_version=SCHEMA_VERSION,
        software_version=software_version,
        replay=request,
        source_commit=source.commit,
        source_file=source.file_name,
        source_sha256=source.file_sha256,
        observation_count=len(observations),
        source_row_count=replay_payload["source_row_count"],
        quality_counts=replay_payload["quality_counts"],
        evidence_refs=replay_payload["evidence_refs"],
        identity_sha256=identity_sha256,
        observation_identity_sha256=replay_payload["observation_identity_sha256"],
        configuration_id=request.configuration_id,
        mapping_version=request.mapping_version,
    )

    manifest_payload = {
        "run_id": manifest.run_id,
        "schema_version": manifest.schema_version,
        "software_version": manifest.software_version,
        "replay": {
            "source_id": manifest.replay.source_id,
            "satellite": manifest.replay.satellite,
            "sheet": manifest.replay.sheet,
            "first_row": manifest.replay.first_row,
            "last_row": manifest.replay.last_row,
            "configuration_id": manifest.configuration_id,
            "mapping_version": manifest.mapping_version,
        },
        "source": {
            "commit": manifest.source_commit,
            "file_name": manifest.source_file,
            "file_sha256": manifest.source_sha256,
        },
        "observation_count": manifest.observation_count,
        "source_row_count": manifest.source_row_count,
        "quality_counts": manifest.quality_counts,
        "evidence_refs": list(manifest.evidence_refs),
        "identity_sha256": manifest.identity_sha256,
        "observation_identity_sha256": manifest.observation_identity_sha256,
        "configuration_id": manifest.configuration_id,
        "mapping_version": manifest.mapping_version,
    }

    destination_path = Path(destination)
    destination_path.mkdir(parents=True, exist_ok=True)
    manifest_path = destination_path / f"{run_id}.json"
    manifest_path.write_text(
        json.dumps(
            manifest_payload,
            sort_keys=True,
            indent=2,
            ensure_ascii=True,
        ) + "\n",
        encoding="utf-8",
    )

    return ReplayResult(
        observations=observations,
        manifest=manifest,
        manifest_path=manifest_path,
    )
