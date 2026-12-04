"""Canonical, mission-agnostic AVION records.

These records are deliberately transport-neutral. Mission adapters are
responsible for assigning their source parameters to these contracts.
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional, Tuple, Union

ScalarOrVector = Union[int, float, str, bool, List[float]]


class DataQuality(str, Enum):
    VALID = "valid"
    INVALID = "invalid"
    STALE = "stale"
    MISSING = "missing"
    DUPLICATE = "duplicate"
    TIME_MISALIGNED = "time-misaligned"
    UNKNOWN = "unknown"


@dataclass(frozen=True)
class ObservationTime:
    """Absolute or source-relative event time.

    Relative observations are not converted to UTC. A source epoch may be
    attached later, when and only when the mission evidence supports one.
    """

    absolute: Optional[datetime] = None
    relative_seconds: Optional[float] = None
    source_epoch_id: Optional[str] = None
    source_sheet: Optional[str] = None
    source_row: Optional[int] = None
    unresolved: bool = False

    def __post_init__(self) -> None:
        absolute_set = self.absolute is not None
        relative_set = self.relative_seconds is not None
        unresolved_set = self.unresolved
        defined_states = sum((absolute_set, relative_set, unresolved_set))

        if defined_states != 1:
            raise ValueError("set exactly one of absolute, relative_seconds, or unresolved")
        if unresolved_set:
            if not self.source_sheet:
                raise ValueError("unresolved time requires source_sheet")
            if self.source_row is None or self.source_row < 1:
                raise ValueError("unresolved time requires source_row")
            return
        if absolute_set:
            if self.absolute is not None and self.absolute.tzinfo is None:
                raise ValueError("absolute time must be timezone-aware")
            return
        if self.relative_seconds is not None and not (
            0 <= self.relative_seconds < float("inf")
        ):
            raise ValueError("relative_seconds must be finite and non-negative")
        if not self.source_epoch_id:
            raise ValueError("relative time requires source_epoch_id")
        if not self.source_sheet:
            raise ValueError("relative time requires source_sheet")
        if self.source_row is not None and self.source_row < 1:
            raise ValueError("source_row must be positive")


@dataclass(frozen=True)
class SourceReference:
    """Immutable provenance for one source record."""

    source_id: str
    commit: Optional[str] = None
    file_name: Optional[str] = None
    file_sha256: Optional[str] = None
    sheet: Optional[str] = None
    row: Optional[int] = None
    license_id: Optional[str] = None

    def __post_init__(self) -> None:
        if not self.source_id:
            raise ValueError("source_id must not be empty")
        if self.file_sha256 is not None:
            digest = self.file_sha256.lower()
            if len(digest) != 64 or any(c not in "0123456789abcdef" for c in digest):
                raise ValueError("file_sha256 must be 64 hexadecimal characters")
        if self.row is not None and self.row < 1:
            raise ValueError("row must be positive")


class HealthState(str, Enum):
    NOMINAL = "nominal"
    DEGRADED = "degraded"
    CRITICAL_INDICATION = "critical-indication"
    UNKNOWN = "unknown"
    CONFLICTING = "conflicting"
    UNRESOLVED = "unresolved"
    NOT_ESTIMABLE = "not_estimable"


@dataclass(frozen=True)
class TelemetryObservation:
    parameter_id: str
    value: ScalarOrVector
    unit: str
    event_time: Union[datetime, ObservationTime]
    quality: DataQuality
    source_id: str
    source_reference: SourceReference
    quality_reason: Optional[str] = None
    receive_time: Optional[datetime] = None
    packet_id: Optional[str] = None
    sequence: Optional[int] = None
    subsystem: Optional[str] = None
    calibration_id: Optional[str] = None
    raw_reference: Optional[str] = None
    metadata: Dict[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        if not self.parameter_id:
            raise ValueError("parameter_id must not be empty")
        if not self.unit:
            raise ValueError("unit must not be empty")
        if not self.source_id:
            raise ValueError("source_id must not be empty")
        if isinstance(self.event_time, datetime) and self.event_time.tzinfo is None:
            raise ValueError("absolute event_time must be timezone-aware")
        if self.source_reference.source_id != self.source_id:
            raise ValueError("source_reference.source_id must match source_id")
        if isinstance(self.event_time, ObservationTime):
            if self.event_time.relative_seconds is not None:
                if self.event_time.source_sheet != self.source_reference.sheet:
                    raise ValueError("relative time source_sheet must match source_reference.sheet")
                if (
                    self.event_time.source_row is not None
                    and self.source_reference.row is not None
                    and self.event_time.source_row != self.source_reference.row
                ):
                    raise ValueError("relative time source_row must match source_reference.row")
            if self.event_time.unresolved:
                if self.event_time.source_sheet != self.source_reference.sheet:
                    raise ValueError("unresolved time source_sheet must match source_reference.sheet")
                if (
                    self.event_time.source_row is not None
                    and self.source_reference.row is not None
                    and self.event_time.source_row != self.source_reference.row
                ):
                    raise ValueError("unresolved time source_row must match source_reference.row")


@dataclass(frozen=True)
class EvidenceReference:
    kind: str
    identifier: str
    description: Optional[str] = None


@dataclass(frozen=True)
class AdvisoryResult:
    run_id: str
    result_id: str
    time_window: Tuple[datetime, datetime]
    status: HealthState
    evidence_refs: List[EvidenceReference]
    algorithm_id: str
    algorithm_version: str
    configuration_id: str
    dataset_id: str
    data_quality: List[DataQuality]
    limitations: List[str] = field(default_factory=list)
    confidence_or_uncertainty: Optional[Dict[str, float]] = None

    def __post_init__(self) -> None:
        start, end = self.time_window
        if end < start:
            raise ValueError("time_window end must not precede start")
        if not self.run_id or not self.result_id:
            raise ValueError("run_id and result_id must not be empty")
