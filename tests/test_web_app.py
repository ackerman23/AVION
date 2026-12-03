from fastapi.testclient import TestClient

from avion.web.app import app

client = TestClient(app)


def test_health_is_explicitly_advisory_only() -> None:
    response = client.get("/api/health")

    assert response.status_code == 200
    assert response.json()["status"] == "ok"
    assert response.json()["commanding"] is False


def test_ui_shell_lists_primary_workspaces() -> None:
    response = client.get("/")

    assert response.status_code == 200
    assert "Mission overview" in response.text
    assert "Datasets" in response.text
    assert "Analysis runs" in response.text
    assert "Advisories" in response.text

