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


def test_ui_does_not_simulate_operational_results() -> None:
    response = client.get("/")

    assert response.status_code == 200
    assert "Not selected" in response.text
    assert "0" in response.text
    assert "Mission data" in response.text
    assert "Not loaded" in response.text
    assert "sparkle" not in response.text.lower()


def test_ui_preserves_operational_empty_states() -> None:
    for path in ("/datasets", "/runs", "/advisories"):
        response = client.get(path)

        assert response.status_code == 200
        assert "Not configured" in response.text
        assert "No mission data, analysis run, or health claim is simulated" in response.text
