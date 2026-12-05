"""Thermal subsystem stub.

This package proves the subsystem extension boundary. It contains no thermal
model, values, limits or health conclusions.
"""

from typing import Iterable

from avion.core.models import AdvisoryResult, TelemetryObservation
PLUGIN_ID = "thermal"
PLUGIN_VERSION = "0.1.0"


class ThermalStub:
    plugin_id = PLUGIN_ID
    version = PLUGIN_VERSION

    def analyze(
        self,
        observations: Iterable[TelemetryObservation],
        *,
        run_id: str,
        configuration_id: str,
        dataset_id: str,
    ) -> Iterable[AdvisoryResult]:
        return ()
