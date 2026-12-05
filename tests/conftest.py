import pytest

from avion.web.services import birds as birds_service
from birds_fixtures import write_workbook


@pytest.fixture
def synthetic_birds(tmp_path, monkeypatch):
    """Serve a small synthetic UGUISU workbook so web tests need no downloaded data."""
    root = tmp_path / "birds"
    root.mkdir()
    write_workbook(root / "UGUISU.xlsx", [0, 5, 10, 15])

    monkeypatch.setattr(birds_service, "BIRDS_ROOT", root)
    monkeypatch.setattr(birds_service, "RUN_ROOT", tmp_path / "runs")
    monkeypatch.setattr(birds_service, "UGUISU_SHA256", None)
    return root
