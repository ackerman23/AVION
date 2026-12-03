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
    UNKNOWN = "unknown"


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
    event_time: datetime
    quality: DataQuality
    source_id: str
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

