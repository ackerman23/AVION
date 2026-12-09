"""Golden guards: shared replay code must never change existing BIRDS run identities."""

from datetime import datetime, timezone
from pathlib import Path

import pytest

from avion.core.models import DataQuality, ObservationTime, SourceReference, TelemetryObservation
from avion.core.replay import ReplayRequest, replay_bounded

ROOT = Path(__file__).resolve().parents[1]
UGUISU = ROOT / "data/raw/birds/67ad4435c5329abde65afc16e30d725cd5f2653c/UGUISU.xlsx"
UGUISU_SHA256 = "4eac4d50e584ac96ba94936b6cd6fe6140b3ab862153b87408bd6911ca88c140"


class FixedAdapter:
    source_id = "golden:fixed"

    def read(self):
        source = SourceReference(
            source_id="golden:fixed",
            commit="0" * 40,
            file_name="golden.xlsx",
            file_sha256="a" * 64,
            sheet="S1",
            row=2,
            license_id="MIT",
        )
        return [
            TelemetryObservation(
                parameter_id="EPS.BATTERY.VOLTAGE.V",
                value=4.1,
                unit="V",
                event_time=ObservationTime(
                    relative_seconds=0.0,
                    source_epoch_id="golden:S1",
                    source_sheet="S1",
                    source_row=2,
                ),
                quality=DataQuality.VALID,
                source_id="golden:fixed",
                source_reference=source,
                raw_reference="EPS.BATTERY.VOLTAGE.RAW",
                metadata={"source_header": "Vbat (V)"},
            )
        ]


def test_row_replay_identity_algorithm_is_frozen(tmp_path: Path) -> None:
    """Pins the row-replay hashing algorithm independently of any workbook bytes."""

    result = replay_bounded(
        FixedAdapter(),
        ReplayRequest(source_id="golden:fixed", satellite="X", sheet="S1", first_row=2, last_row=2),
        destination=tmp_path,
    )

    assert result.manifest.observation_identity_sha256 == (
        "e3ce6aa7dc1fbf6bd62965ee8bf1aa9573678bac0238a3fccdde205da443552d"
    )
    assert result.manifest.run_id == "replay-53c8afec78a41b33"


@pytest.mark.skipif(not UGUISU.is_file(), reason="BIRDS UGUISU workbook not downloaded")
def test_reference_birds_replay_run_id_is_unchanged(tmp_path: Path) -> None:
    """`make replay-birds` must keep producing the published run identity."""

    from avion.plugins.eps.birds import BIRDSWorkbookAdapter

    adapter = BIRDSWorkbookAdapter(
        UGUISU,
        satellite="UGUISU",
        sheet_name="23 October 2020",
        expected_sha256=UGUISU_SHA256,
    )
    request = ReplayRequest(
        source_id="birds:eps",
        satellite="UGUISU",
        sheet="23 October 2020",
        first_row=2,
        last_row=101,
        configuration_id="birds-eps-offline/1",
        mapping_version="birds-eps-header/1",
    )

    result = replay_bounded(adapter, request, destination=tmp_path)

    assert result.manifest.run_id == "replay-8bbc5a84dd158c9a"
    assert result.manifest.identity_sha256 == (
        "8bbc5a84dd158c9a3ca63d37788bb84f437e0ca0454be9478ca7092bc06de1c1"
    )
    assert result.manifest.observation_identity_sha256 == (
        "f46d99226772c76c35d03bd3e3cbe5fcff95dbbf08bab0283ddb1d003236c629"
    )
    assert result.manifest.observation_count == 3600
