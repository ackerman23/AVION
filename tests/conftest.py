import pytest

from avion.web.routes import pages as pages_routes
from avion.web.services import birds as birds_service
from avion.web.services.yamcs_harness import harness
from birds_fixtures import write_workbook


@pytest.fixture(autouse=True)
def isolate_web_runtime(tmp_path, monkeypatch):
    """Prevent unit tests from touching live localhost:8090 or polluting data/runs."""
    isolated_runs = tmp_path / "isolated-runs"
    monkeypatch.setattr(birds_service, "RUN_ROOT", isolated_runs)
    monkeypatch.setattr(pages_routes, "RUN_ROOT", isolated_runs)
    monkeypatch.setenv("AVION_YAMCS_HOST", "127.0.0.1:1")
    yield
    if harness.status()["running"]:
        monkeypatch.setenv("AVION_ENABLE_TEST_HARNESS", "true")
        harness.stop()


@pytest.fixture
def synthetic_birds(tmp_path, monkeypatch):
    """Serve a small synthetic UGUISU workbook so web tests need no downloaded data."""
    root = tmp_path / "birds"
    root.mkdir()
    write_workbook(root / "UGUISU.xlsx", [0, 5, 10, 15])

    monkeypatch.setattr(birds_service, "BIRDS_ROOT", root)
    monkeypatch.setattr(birds_service, "RUN_ROOT", tmp_path / "runs")
    monkeypatch.setattr(pages_routes, "RUN_ROOT", tmp_path / "runs")
    monkeypatch.setattr(birds_service, "UGUISU_SHA256", None)
    return root
