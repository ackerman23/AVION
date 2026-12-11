"""Read-only Yamcs Parameter Archive adapter.

Requires the optional ``yamcs`` dependency group::

    uv sync --extra yamcs

The adapter only calls ``list_parameter_values`` on a Yamcs archive client.
It never sends telecommands, edits links, sets parameter values or uses any
other Yamcs write API. ``tests/test_yamcs_boundary.py`` enforces this.

Mapping rules (AVION-ICD-001, Yamcs archive interface):

* Engineering and raw values become separate canonical observations
  (``<parameter>.ENG`` and ``<parameter>.RAW``). The engineering observation
  references its raw counterpart through ``raw_reference``.
* A value with neither an engineering nor a raw value is emitted as one
  ``MISSING`` observation; it is never dropped.
* Yamcs acquisition status maps to AVION data quality. Alarm/limit state is
  *not* data quality: it is preserved in metadata (``monitoring_result``,
  ``range_condition``, ``limit_violation``) so it stays visible without
  turning a measurement into an invalid one.
* All times are normalised to UTC so run identities do not depend on the
  timezone of the machine that performed the replay.
"""

from __future__ import annotations

from datetime import datetime, timezone
import math
from typing import Any, Iterable, Mapping, Optional

from avion.core.models import (
    DataQuality,
    ObservationTime,
    SourceReference,
    TelemetryObservation,
)

ADAPTER_VERSION = "yamcs-archive/2"
DEFAULT_ARCHIVE_SOURCE = "ParameterArchive"
UNSPECIFIED_UNIT = "unspecified"
RAW_UNIT = "raw"

# Yamcs AcquisitionStatus -> AVION DataQuality (yamcs pvalue.proto).
_ACQUISITION_QUALITY: dict[str, tuple[DataQuality, Optional[str]]] = {
    "ACQUIRED": (DataQuality.VALID, None),
    "NOT_RECEIVED": (DataQuality.MISSING, "Yamcs acquisition_status=NOT_RECEIVED"),
    "INVALID": (DataQuality.INVALID, "Yamcs acquisition_status=INVALID"),
    "EXPIRED": (DataQuality.STALE, "Yamcs acquisition_status=EXPIRED"),
}

# Yamcs MonitoringResult values that indicate a limit/alarm violation.
_LIMIT_VIOLATIONS = frozenset({"WATCH", "WARNING", "DISTRESS", "CRITICAL", "SEVERE"})


def map_quality(validity_status: Optional[str]) -> tuple[DataQuality, Optional[str]]:
    """Map a Yamcs acquisition status to AVION quality and a reason."""

    if validity_status is None:
        return DataQuality.UNKNOWN, "Yamcs acquisition_status not provided"
    if validity_status in _ACQUISITION_QUALITY:
        return _ACQUISITION_QUALITY[validity_status]
    return DataQuality.UNKNOWN, f"unrecognised Yamcs acquisition_status={validity_status}"


def is_limit_violation(monitoring_result: Optional[str], range_condition: Optional[str]) -> bool:
    return monitoring_result in _LIMIT_VIOLATIONS or range_condition is not None


def _utc(value: datetime) -> datetime:
    if value.tzinfo is None:
        return value.replace(tzinfo=timezone.utc)
    return value.astimezone(timezone.utc)


def normalise_value(value: Any) -> tuple[Any, Optional[str]]:
    """Return a JSON-safe canonical value and an optional encoding note.

    Returns ``(None, reason)`` when the Yamcs value type is not supported by the
    canonical observation contract (including non-finite IEEE-754 floats).
    """

    if value is None or isinstance(value, (bool, str)):
        return value, None
    if isinstance(value, float):
        if not math.isfinite(value):
            return None, "unsupported non-finite float value"
        return value, None
    if isinstance(value, int):
        return value, None
    if isinstance(value, (bytes, bytearray)):
        return bytes(value).hex(), "hex"
    if isinstance(value, datetime):
        return _utc(value).isoformat(), "iso8601-utc"
    if isinstance(value, (list, tuple)) and all(
        isinstance(item, (int, float)) and not isinstance(item, bool) for item in value
    ):
        floats = [float(item) for item in value]
        if not all(math.isfinite(item) for item in floats):
            return None, "unsupported non-finite float value in array"
        return floats, None
    return None, f"unsupported Yamcs value type: {type(value).__name__}"


class YamcsArchiveAdapter:
    """Read a bounded interval of parameter values from a Yamcs archive.

    ``archive_client`` is a ``yamcs.client.ArchiveClient`` (or any object with
    the same ``list_parameter_values`` signature).
    """

    source_id: str

    def __init__(
        self,
        archive_client: Any,
        *,
        instance: str,
        parameters: Iterable[str],
        start: datetime,
        stop: datetime,
        source: str = DEFAULT_ARCHIVE_SOURCE,
        mdb_revision: Optional[str] = None,
        parameter_units: Optional[Mapping[str, str]] = None,
    ) -> None:
        if not instance:
            raise ValueError("Yamcs instance must not be empty")
        unique_parameters = tuple(sorted(set(parameters)))
        if not unique_parameters:
            raise ValueError("at least one Yamcs parameter is required")
        if start.tzinfo is None or stop.tzinfo is None:
            raise ValueError("start and stop must be timezone-aware")
        if stop <= start:
            raise ValueError("stop must be after start")

        self.archive = archive_client
        self.instance = instance
        self.parameters = unique_parameters
        self.start = _utc(start)
        self.stop = _utc(stop)
        self.source = source
        self.mdb_revision = mdb_revision
        self.parameter_units = dict(parameter_units or {})
        self.source_id = f"yamcs:{instance}"

    @property
    def archive_uri(self) -> str:
        return f"yamcs://{self.instance}/{self.source}"

    def read(self) -> list[TelemetryObservation]:
        observations: list[TelemetryObservation] = []
        source_reference = SourceReference(
            source_id=self.source_id,
            commit=self.mdb_revision,
            file_name=self.archive_uri,
        )

        for requested in self.parameters:
            values = self.archive.list_parameter_values(
                requested,
                start=self.start,
                stop=self.stop,
                source=self.source,
                parameter_cache=None,
            )
            for parameter_value in values:
                observations.extend(
                    self._map_value(requested, parameter_value, source_reference)
                )

        return observations

    def _map_value(
        self,
        requested: str,
        parameter_value: Any,
        source_reference: SourceReference,
    ) -> list[TelemetryObservation]:
        name = getattr(parameter_value, "name", None) or requested
        generation_time = _utc(parameter_value.generation_time)
        reception_time = getattr(parameter_value, "reception_time", None)
        if reception_time is not None:
            reception_time = _utc(reception_time)

        validity_status = getattr(parameter_value, "validity_status", None)
        monitoring_result = getattr(parameter_value, "monitoring_result", None)
        range_condition = getattr(parameter_value, "range_condition", None)
        base_quality, base_reason = map_quality(validity_status)

        metadata = {
            "yamcs_parameter": name,
            "yamcs_archive_source": self.source,
            "validity_status": validity_status,
            "monitoring_result": monitoring_result,
            "range_condition": range_condition,
            "limit_violation": is_limit_violation(monitoring_result, range_condition),
            "adapter_version": ADAPTER_VERSION,
        }
        eng_unit = self.parameter_units.get(name) or self.parameter_units.get(requested)
        event_time = ObservationTime(absolute=generation_time)
        eng_id = f"{name}.ENG"
        raw_id = f"{name}.RAW"

        eng_value, eng_note = normalise_value(parameter_value.eng_value)
        raw_value, raw_note = normalise_value(parameter_value.raw_value)
        eng_present = parameter_value.eng_value is not None
        raw_present = parameter_value.raw_value is not None

        def build(
            parameter_id: str,
            value: Any,
            unit: str,
            note: Optional[str],
            value_kind: str,
            raw_reference: Optional[str],
        ) -> TelemetryObservation:
            quality, reason = base_quality, base_reason
            extra: dict[str, Any] = {"value_kind": value_kind}
            if note and note.startswith("unsupported"):
                quality, reason, value = DataQuality.INVALID, note, ""
            elif note:
                extra["value_encoding"] = note
            if value_kind == "eng":
                extra["unit_source"] = "mdb" if eng_unit else "mdb-unset"
            return TelemetryObservation(
                parameter_id=parameter_id,
                value=value,
                unit=unit,
                event_time=event_time,
                quality=quality,
                source_id=self.source_id,
                source_reference=source_reference,
                quality_reason=reason,
                receive_time=reception_time,
                raw_reference=raw_reference,
                metadata={**metadata, **extra},
            )

        if not eng_present and not raw_present:
            return [
                TelemetryObservation(
                    parameter_id=eng_id,
                    value="",
                    unit=eng_unit or UNSPECIFIED_UNIT,
                    event_time=event_time,
                    quality=DataQuality.MISSING,
                    source_id=self.source_id,
                    source_reference=source_reference,
                    quality_reason="Yamcs value has neither engineering nor raw value",
                    receive_time=reception_time,
                    metadata={**metadata, "value_kind": "eng", "unit_source": "mdb" if eng_unit else "mdb-unset"},
                )
            ]

        mapped: list[TelemetryObservation] = []
        if eng_present:
            mapped.append(
                build(
                    eng_id,
                    eng_value,
                    eng_unit or UNSPECIFIED_UNIT,
                    eng_note,
                    "eng",
                    raw_id if raw_present else None,
                )
            )
        if raw_present:
            mapped.append(build(raw_id, raw_value, RAW_UNIT, raw_note, "raw", None))
        return mapped
