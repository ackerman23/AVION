"""Protocols separating reusable orchestration from mission implementations."""

from typing import Iterable, Protocol

from avion.core.models import AdvisoryResult, TelemetryObservation


class TelemetryAdapter(Protocol):
    """Read-only source adapter. No command or transmit interface is exposed."""

    source_id: str

    def read(self) -> Iterable[TelemetryObservation]:
        """Yield normalized observations from an approved data source."""


class EvidenceAnalyzer(Protocol):
    """Plugin boundary for physics, anomaly, diagnosis, and health analysis."""

    plugin_id: str
    version: str

    def analyze(
        self,
        observations: Iterable[TelemetryObservation],
        *,
        run_id: str,
        configuration_id: str,
        dataset_id: str,
    ) -> Iterable[AdvisoryResult]:
        """Produce advisory results without initiating operational actions."""

