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
    assert response.json()["status"] == "invalid"
    assert response.json()["reason"] == "unknown satellite"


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


def test_blank_timestamp_rows_are_reported_not_silently_dropped(synthetic_birds) -> None:
    from birds_fixtures import write_workbook

    write_workbook(synthetic_birds / "UGUISU.xlsx", [0, 5, None, None, 20])

    response = client.get(
        "/runs",
        params={
            "satellite": "UGUISU",
            "sheet": "23 October 2020",
            "first_row": 2,
            "last_row": 6,
        },
    )

    assert response.status_code == 200
    assert response.text.count('class="plot-point"') == 3
    assert "2 of 5 source rows not plotted." in response.text
    assert "Source rows 4\u20135" in response.text
    assert "not estimated" in response.text


def test_complete_interval_shows_no_exclusion_notice(synthetic_birds) -> None:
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
    assert "not plotted" not in response.text


def test_row_ranges_are_compact() -> None:
    from avion.web.services.birds import _row_ranges

    assert _row_ranges([]) == ""
    assert _row_ranges([4, 5, 6, 9]) == "4\u20136, 9"
    assert _row_ranges([7, 7]) == "7"


def test_plot_statistics_describe_only_plotted_rows(synthetic_birds) -> None:
    import openpyxl
    from birds_fixtures import write_workbook

    from avion.plugins.eps.birds import PARAMETER_MAPPING
    from avion.web.services.birds import replay_context

    path = synthetic_birds / "UGUISU.xlsx"
    write_workbook(path, [0, 5, None, 15])

    # Row 4 has no timestamp, so its extreme voltage must not reach the statistics.
    workbook = openpyxl.load_workbook(path)
    column = list(PARAMETER_MAPPING).index("Vbat (V)") + 2
    workbook.active.cell(row=4, column=column, value=9.9)
    workbook.save(path)

    context = replay_context("UGUISU", "23 October 2020", 2, 5)

    assert context["plot_sample_count"] == 3
    assert context["plot_maximum"] == 1.0
    assert context["plot_latest"] == 1.0
    assert [item["row"] for item in context["plot_excluded"]] == [4]


def test_flat_series_reports_true_min_and_max_not_axis_padding(synthetic_birds) -> None:
    from avion.web.services.birds import replay_context

    context = replay_context("UGUISU", "23 October 2020", 2, 5)

    assert context["plot_minimum"] == context["plot_maximum"] == 1.0
    assert context["plot_min"] < 1.0 < context["plot_max"]


def test_evidence_references_are_in_source_order_and_never_silently_truncated(
    synthetic_birds,
) -> None:
    from birds_fixtures import write_workbook

    write_workbook(synthetic_birds / "UGUISU.xlsx", list(range(0, 75, 5)))

    response = client.get(
        "/runs",
        params={
            "satellite": "UGUISU",
            "sheet": "23 October 2020",
            "first_row": 2,
            "last_row": 16,
        },
    )

    assert response.status_code == 200
    assert "Show remaining 3 of 15 references" in response.text
    assert response.text.index("row-2<") < response.text.index("row-10<")
    assert response.text.index("row-10<") < response.text.index("row-16<")


def test_short_evidence_list_has_no_expander(synthetic_birds) -> None:
    response = client.get(
        "/runs",
        params={
            "satellite": "UGUISU",
            "sheet": "23 October 2020",
            "first_row": 2,
            "last_row": 5,
        },
    )

    assert "Show remaining" not in response.text


def test_api_replay_rejects_unknown_sheet(synthetic_birds) -> None:
    response = client.post(
        "/api/runs/replay",
        json={
            "satellite": "UGUISU",
            "sheet": "Not a source sheet",
            "first_row": 2,
            "last_row": 5,
        },
    )

    assert response.status_code == 200
    assert response.json()["status"] == "invalid"
    assert response.json()["reason"] == "unknown sheet"


def test_api_replay_rejects_reversed_row_range(synthetic_birds) -> None:
    response = client.post(
        "/api/runs/replay",
        json={
            "satellite": "UGUISU",
            "sheet": "23 October 2020",
            "first_row": 10,
            "last_row": 5,
        },
    )

    assert response.status_code == 200
    assert response.json()["status"] == "invalid"
    assert response.json()["reason"] == "last_row must not precede first_row"


def test_yamcs_harness_is_disabled_by_default(monkeypatch) -> None:
    monkeypatch.delenv("AVION_ENABLE_TEST_HARNESS", raising=False)

    status = client.get("/api/yamcs/harness/status")
    assert status.status_code == 200
    assert status.json()["enabled"] is False

    start = client.post("/api/yamcs/harness/start", json={"mode": "golden"})
    assert start.status_code == 403

    stop = client.post("/api/yamcs/harness/stop")
    assert stop.status_code == 403

    runs_page = client.get("/runs", params={"source": "yamcs"})
    assert runs_page.status_code == 200
    assert "Bounded Yamcs archive replay" in runs_page.text
    assert "Bounded source interval" not in runs_page.text
    assert "Start sending" not in runs_page.text


def test_yamcs_harness_start_and_stop_when_opted_in(monkeypatch) -> None:
    monkeypatch.setenv("AVION_ENABLE_TEST_HARNESS", "true")
    monkeypatch.setenv("AVION_YAMCS_TM_HOST", "127.0.0.1")
    monkeypatch.setenv("AVION_YAMCS_TM_PORT", "19999")

    runs_page = client.get("/runs", params={"source": "yamcs"})
    assert runs_page.status_code == 200
    assert "Start sending" in runs_page.text
    assert "Stop sending" in runs_page.text

    started = client.post("/api/yamcs/harness/start", json={"mode": "golden", "interval": 0.1})
    assert started.status_code == 200
    assert started.json()["running"] is True

    stopped = client.post("/api/yamcs/harness/stop")
    assert stopped.status_code == 200
    assert stopped.json()["running"] is False
    assert stopped.json()["stopped_at"] is not None


def test_api_yamcs_replay_rejects_reversed_interval() -> None:
    response = client.post(
        "/api/yamcs/replay",
        json={
            "parameters": ["/AVION/EPS/BatteryVoltage"],
            "start": "2026-12-09T18:05:00Z",
            "stop": "2026-12-09T18:00:00Z",
        },
    )
    assert response.status_code == 200
    assert response.json()["status"] == "invalid"


def test_static_assets_carry_cache_busting_version() -> None:
    response = client.get("/runs")
    assert response.status_code == 200
    assert "app.css?v=" in response.text
    assert "app.js?v=" in response.text


def test_source_switcher_separates_birds_and_yamcs_workspaces(synthetic_birds) -> None:
    birds_page = client.get("/runs")
    assert birds_page.status_code == 200
    assert "Telemetry source" in birds_page.text
    assert "Bounded source interval" in birds_page.text
    assert "Bounded Yamcs archive replay" not in birds_page.text

    yamcs_page = client.get("/runs", params={"source": "yamcs"})
    assert yamcs_page.status_code == 200
    assert "Bounded Yamcs archive replay" in yamcs_page.text
    assert "Bounded source interval" not in yamcs_page.text


def test_runs_page_renders_yamcs_svg_plot_via_archive_preset(
    tmp_path, monkeypatch
) -> None:
    from avion.web.services import birds as birds_service
    from avion.web.services import yamcs as yamcs_service
    from yamcs_fixtures import FixtureClient, fixture_values, load_fixture

    monkeypatch.setattr(birds_service, "RUN_ROOT", tmp_path / "runs")
    fixture = load_fixture()
    fake_client = FixtureClient(
        "localhost:8090",
        values=fixture_values(),
        units=fixture["units"],
    )
    orig_resolve = yamcs_service.resolve_archive_window
    orig_context = yamcs_service.yamcs_replay_context

    monkeypatch.setattr(
        "avion.web.routes.pages.resolve_archive_window",
        lambda **kw: orig_resolve(**kw, client_factory=lambda _host: fake_client),
    )
    monkeypatch.setattr(
        "avion.web.routes.pages.yamcs_replay_context",
        lambda **kw: orig_context(**kw, client_factory=lambda _host: fake_client),
    )

    # Zero manual timestamps typed — uses default latest_25 archive preset
    response = client.get(
        "/runs",
        params={"source": "yamcs", "yamcs_window": "latest_25"},
    )

    assert response.status_code == 200
    assert "data-yamcs-plot" in response.text
    assert 'class="yamcs-point' in response.text
    assert "yamcs-point is-violation" in response.text
    assert "data-yamcs-point-detail" in response.text
    assert "4.41 V" in response.text
    assert "1 plotted sample exceeded XTCE alarm limits." in response.text


def test_yamcs_harness_double_start_does_not_deadlock(monkeypatch) -> None:
    monkeypatch.setenv("AVION_ENABLE_TEST_HARNESS", "true")
    monkeypatch.setenv("AVION_YAMCS_TM_HOST", "127.0.0.1")
    monkeypatch.setenv("AVION_YAMCS_TM_PORT", "19999")

    first = client.post("/api/yamcs/harness/start", json={"mode": "golden", "interval": 0.2})
    second = client.post("/api/yamcs/harness/start", json={"mode": "golden", "interval": 0.2})
    assert first.status_code == 200
    assert second.status_code == 200
    assert second.json()["running"] is True

    stopped = client.post("/api/yamcs/harness/stop")
    assert stopped.status_code == 200
    assert stopped.json()["running"] is False


def test_single_sample_yamcs_plot_and_subsecond_picker_rounding(
    tmp_path, monkeypatch
) -> None:
    from avion.web.services import yamcs as yamcs_service
    from yamcs_fixtures import FixtureClient, load_fixture, parameter_value

    fixture = load_fixture()
    single = [parameter_value(fixture["cases"][0]["yamcs"])]
    fake_client = FixtureClient("localhost:8090", values=single, units=fixture["units"])

    ctx = yamcs_service.yamcs_replay_context(
        plot_parameter="/AVION/EPS/BatteryVoltage",
        parameters=["/AVION/EPS/BatteryVoltage"],
        start="2025-01-02T12:00:00Z",
        stop="2025-01-02T12:00:00.400Z",
        client_factory=lambda _host: fake_client,
    )

    assert ctx["plot_sample_count"] == 1
    assert len(set(ctx["plot_x_ticks"])) == 5
    assert ctx["start_picker"] == "2025-01-02T12:00:00"
    assert ctx["stop_picker"] == "2025-01-02T12:00:01"
