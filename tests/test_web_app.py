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
    response = client.get("/runs")
    assert response.status_code == 200
    assert "Bounded source interval" in response.text
    advisories = client.get("/advisories")
    assert advisories.status_code == 200
    assert "No advisory method configured" in advisories.text


def test_dataset_page_never_simulates_satellite_data() -> None:
    response = client.get("/datasets")

    assert response.status_code == 200
    assert "BIRDS EPS workbooks" in response.text
    assert "Data not populated" in response.text or "UGUISU" in response.text


def test_runs_page_is_source_bound_or_honestly_unavailable() -> None:
    response = client.get(
        "/runs",
        params={
            "satellite": "UGUISU",
            "sheet": "23 October 2020",
            "first_row": 2,
            "last_row": 101,
        },
    )

    assert response.status_code == 200
    assert "Bounded source interval" in response.text
    assert "Replay unavailable" in response.text or "EPS battery voltage" in response.text
    assert "validated" in response.text
    assert "<select" in response.text


def test_api_replay_route_returns_explicit_unavailable_state() -> None:
    response = client.post(
        "/api/runs/replay",
        json={
            "satellite": "UNKNOWN",
            "sheet": "not present",
            "first_row": 2,
            "last_row": 101,
        },
    )

    assert response.status_code == 200
    assert response.json()["status"] == "unavailable"


def test_plot_points_expose_clickable_source_evidence(synthetic_birds) -> None:
    response = client.get(
        "/runs",
        params={
            "satellite": "UGUISU",
            "sheet": "23 October 2020",
            "first_row": 2,
            "last_row": 5,
        },
    )

    assert response.status_code == 200
    assert response.text.count('class="plot-point"') == 4
    assert 'data-row="2"' in response.text
    assert 'data-row="5"' in response.text
    assert 'data-time="15.0"' in response.text
    assert "data-point-detail" in response.text
    assert "Select a point" in response.text


def test_runs_page_reports_missing_workbook_without_inventing_data(
    tmp_path, monkeypatch
) -> None:
    from avion.web.services import birds as birds_service

    monkeypatch.setattr(birds_service, "BIRDS_ROOT", tmp_path)

    response = client.get("/runs")

    assert response.status_code == 200
    assert "Replay unavailable" in response.text
    assert 'class="plot-point"' not in response.text
