"""Read-only Yamcs archive adapter.

Requires the optional `yamcs` dependency:

    pip install .[yamcs]

This module never sends telecommands or exposes Yamcs write APIs.
"""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Iterable, Optional

from avion.core.models import (
    DataQuality,
    ObservationTime,
    SourceReference,
    TelemetryObservation,
)


def _quality(parameter_value) -> tuple[DataQuality, Optional[str]]:
    validity = getattr(parameter_value, "validity_status", None)
    monitoring = getattr(parameter_value, "monitoring_result", None)
    range_condition = getattr(parameter_value, "range_condition", None)

    if validity in {"INVALID", "ACQUISITION_ERROR"}:
        return DataQuality.INVALID, f"Yamcs validity_status={validity}"
    if validity in {"EXPIRED", "STALE"}:
        return DataQuality.STALE, f"Yamcs validity_status={validity}"
    if monitoring in {"OUT_OF_LIMITS", "LOW", "HIGH"} or range_condition:
        return DataQuality.INVALID, "Yamcs parameter is outside its configured range"
    if validity in {"UNAVAILABLE", "UNKNOWN"}:
        return DataQuality.UNKNOWN, f"Yamcs validity_status={validity}"
    return DataQuality.VALID, None


def _timezone_aware(value: datetime) -> datetime:
    if value.tzinfo is None:
        return value.replace(tzinfo=timezone.utc)
    return value


class YamcsArchiveAdapter:
    """Read parameter values from a Yamcs parameter archive.

    Raw and engineering values are separate canonical observations.
    """

    source_id: str

    def __init__(
        self,
        archive_client,
        *,
        host: str,
        instance: str,
        parameters: Iterable[str],
        start: datetime,
        stop: datetime,
        source: str = "ParameterArchive",
        mdb_revision: Optional[str] = None,
    ) -> None:
        self.archive = archive_client
        self.host = host
        self.instance = instance
        self.parameters = tuple(parameters)
        self.start = start
        self.stop = stop
        self.source = source
        self.mdb_revision = mdb_revision
        self.source_id = f"yamcs:{instance}"

        if not self.parameters:
            raise ValueError("at least one Yamcs parameter is required")
        if stop < start:
            raise ValueError("stop must not precede start")

    def read(self) -> list[TelemetryObservation]:
        observations: list[TelemetryObservation] = []

        for parameter_name in self.parameters:
            for parameter_value in self.archive.list_parameter_values(
                parameter_name,
                start=self.start,
                stop=self.stop,
                source=self.source,
            ):
                quality, quality_reason = _quality(parameter_value)
                generation_time = _timezone_aware(parameter_value.generation_time)
                reception_time = getattr(parameter_value, "reception_time", None)
                if reception_time is not None:
                    reception_time = _timezone_aware(reception_time)

                source_reference = SourceReference(
                    source_id=self.source_id,
                    commit=self.mdb_revision,
                    file_name=f"yamcs://{self.host}/{self.instance}/archive",
                    sheet=None,
                    row=None,
                    license_id=None,
                )
                parameter_name = getattr(parameter_value, "name", parameter_name)
                eng_reference = f"{parameter_name}.ENG"
                raw_reference = f"{parameter_name}.RAW"

                if parameter_value.eng_value is not None:
                    observations.append(
                        TelemetryObservation(
                            parameter_id=eng_reference,
                            value=parameter_value.eng_value,
                            unit="unknown",
                            event_time=ObservationTime(absolute=generation_time),
                            quality=quality,
                            source_id=self.source_id,
                            source_reference=source_reference,
                            quality_reason=quality_reason,
                            receive_time=reception_time,
                            metadata={
                                "yamcs_host": self.host,
                                "yamcs_instance": self.instance,
                                "yamcs_parameter": parameter_name,
                                "yamcs_source": self.source,
                                "validity_status": parameter_value.validity_status,
                                "monitoring_result": parameter_value.monitoring_result,
                                "range_condition": parameter_value.range_condition,
                            },
                        )
                    )

                if parameter_value.raw_value is not None:
                    observations.append(
                        TelemetryObservation(
                            parameter_id=raw_reference,
                            value=parameter_value.raw_value,
                            unit="raw",
                            event_time=ObservationTime(absolute=generation_time),
                            quality=quality,
                            source_id=self.source_id,
                            source_reference=source_reference,
                            quality_reason=quality_reason,
                            receive_time=reception_time,
                            raw_reference=eng_reference,
                            metadata={
                                "yamcs_host": self.host,
                                "yamcs_instance": self.instance,
                                "yamcs_parameter": parameter_name,
                                "yamcs_source": self.source,
                                "validity_status": parameter_value.validity_status,
                                "monitoring_result": parameter_value.monitoring_result,
                                "range_condition": parameter_value.range_condition,
                            },
                        )
                    )

        return observations
