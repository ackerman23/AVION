"""Jinja workspace routes."""

from pathlib import Path
from urllib.parse import parse_qs, urlencode

from fastapi import APIRouter, HTTPException, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates

from avion.web.context import page_context
from avion.web.services.birds import (
    BIRDS_COMMIT,
    BIRDS_WORKBOOKS,
    RUN_ROOT,
    VALIDATED_SATELLITES,
    birds_workbook,
    replay_context,
    workbook_sheets,
)
from avion.web.services.yamcs import (
    ALL_EPS_PARAMETERS,
    PRESET_COUNTS,
    WINDOW_PRESETS,
    parse_picker_utc,
    recent_yamcs_runs,
    resolve_archive_window,
    yamcs_replay_context,
    yamcs_status,
)
from avion.web.services.yamcs_harness import harness

router = APIRouter()
BASE_DIR = Path(__file__).resolve().parents[1]
templates = Jinja2Templates(directory=BASE_DIR / "templates")

REPLAY_SOURCES: tuple[dict[str, str], ...] = (
    {"id": "birds", "label": "BIRDS EPS workbook (offline XLSX)"},
    {"id": "yamcs", "label": "Yamcs Parameter Archive (avion-eps)"},
)
VALID_SOURCES = frozenset(item["id"] for item in REPLAY_SOURCES)


def render(request: Request, path: str, **context) -> HTMLResponse:
    return templates.TemplateResponse(
        request=request,
        name="page.html",
        context=page_context(request, path, **context),
    )


def _parameter_options(yamcs_info: dict) -> list[dict[str, str]]:
    raw = yamcs_info.get("parameters") or list(ALL_EPS_PARAMETERS)
    return [
        {
            "name": item["name"],
            "unit": item["unit"],
            "short_name": item["name"].rsplit("/", 1)[-1],
        }
        for item in raw
    ]


def _resolve_active_source(request: Request) -> str:
    explicit = (request.query_params.get("source") or "").strip().lower()
    if explicit in VALID_SOURCES:
        return explicit
    yamcs_keys = ("yamcs_window", "yamcs_start", "yamcs_stop", "yamcs_parameter", "start", "stop")
    if any(request.query_params.get(key) for key in yamcs_keys):
        return "yamcs"
    return "birds"


@router.get("/", response_class=HTMLResponse)
def overview(request: Request) -> HTMLResponse:
    registered = sum(
        birds_workbook(satellite) is not None
        for satellite in BIRDS_WORKBOOKS
    )
    return render(
        request,
        "/",
        registered_datasets=registered,
        run_count=len(list(RUN_ROOT.glob("replay-*.json"))) if RUN_ROOT.exists() else 0,
    )


@router.get("/datasets", response_class=HTMLResponse)
def datasets(request: Request) -> HTMLResponse:
    active_source = _resolve_active_source(request)
    if active_source == "yamcs":
        return render(
            request,
            "/datasets",
            replay_sources=REPLAY_SOURCES,
            active_source="yamcs",
            yamcs_info=yamcs_status(),
        )

    available = [
        {"satellite": satellite, "file_name": name}
        for satellite, name in BIRDS_WORKBOOKS.items()
        if birds_workbook(satellite) is not None
    ]
    selected = request.query_params.get("satellite", "UGUISU")
    path = birds_workbook(selected)
    sheets = workbook_sheets(path) if path is not None else []
    return render(
        request,
        "/datasets",
        replay_sources=REPLAY_SOURCES,
        active_source="birds",
        available=available,
        selected_satellite=selected,
        sheets=sheets,
        commit=BIRDS_COMMIT,
    )


@router.get("/runs", response_class=HTMLResponse)
def runs(
    request: Request,
    satellite: str = "UGUISU",
    sheet: str = "23 October 2020",
    first_row: int = 2,
    last_row: int = 101,
) -> HTMLResponse:
    active_source = _resolve_active_source(request)

    if active_source == "birds":
        replay = None
        error = None
        path = birds_workbook(satellite)
        if path is None:
            error = "The pinned UGUISU workbook is not present. Run make populate-birds."
        elif sheet not in workbook_sheets(path):
            error = "The selected sheet is not present in the source workbook."
        else:
            try:
                replay = replay_context(satellite, sheet, first_row, last_row)
            except (ValueError, OSError) as exc:
                error = str(exc)

        return render(
            request,
            "/runs",
            replay_sources=REPLAY_SOURCES,
            active_source="birds",
            replay=replay,
            error=error,
            satellite=satellite,
            sheet=sheet,
            first_row=first_row,
            last_row=last_row,
            validated_satellites=VALIDATED_SATELLITES,
            available_sheets=workbook_sheets(path) if path is not None else [],
        )

    # Yamcs source workspace
    yamcs_info = yamcs_status()
    yamcs_options = _parameter_options(yamcs_info)
    harness_state = harness.status()

    legacy_params = request.query_params.getlist("parameters")
    yamcs_parameter = (
        request.query_params.get("yamcs_parameter")
        or (legacy_params[0] if legacy_params else "/AVION/EPS/BatteryVoltage")
    ).strip()
    yamcs_window = (request.query_params.get("yamcs_window") or "").strip()
    raw_start = (
        request.query_params.get("yamcs_start")
        or request.query_params.get("start")
        or ""
    ).strip()
    raw_stop = (
        request.query_params.get("yamcs_stop")
        or request.query_params.get("stop")
        or ""
    ).strip()

    if not yamcs_window:
        if raw_start and raw_stop:
            yamcs_window = "custom"
        elif harness_state.get("started_at") and harness_state.get("stopped_at"):
            yamcs_window = "last_session"
        else:
            yamcs_window = "latest_25"

    yamcs_replay = None
    yamcs_error = None
    resolved_start = ""
    resolved_stop = ""

    try:
        if yamcs_window == "last_session" and harness_state.get("started_at") and harness_state.get("stopped_at"):
            resolved_start = harness_state["started_at"]
            resolved_stop = harness_state["stopped_at"]
        elif yamcs_window in {"custom", "saved"} and raw_start and raw_stop:
            resolved_start = parse_picker_utc(raw_start).isoformat()
            resolved_stop = parse_picker_utc(raw_stop).isoformat()
        elif raw_start and raw_stop and yamcs_window not in PRESET_COUNTS:
            resolved_start = parse_picker_utc(raw_start).isoformat()
            resolved_stop = parse_picker_utc(raw_stop).isoformat()
        else:
            limit = PRESET_COUNTS.get(yamcs_window, 25)
            resolved_start, resolved_stop = resolve_archive_window(
                plot_parameter=yamcs_parameter,
                sample_limit=limit,
            )

        yamcs_replay = yamcs_replay_context(
            plot_parameter=yamcs_parameter,
            parameters=[opt["name"] for opt in yamcs_options],
            start=resolved_start,
            stop=resolved_stop,
            mdb_revision="xtce-1.0",
        )
    except Exception as exc:
        yamcs_error = str(exc)

    start_picker = yamcs_replay["start_picker"] if yamcs_replay else ""
    stop_picker = yamcs_replay["stop_picker"] if yamcs_replay else ""
    harness_error = (request.query_params.get("harness_error") or "").strip()

    return render(
        request,
        "/runs",
        replay_sources=REPLAY_SOURCES,
        active_source="yamcs",
        yamcs_info=yamcs_info,
        yamcs_parameter_options=yamcs_options,
        yamcs_window_presets=WINDOW_PRESETS,
        yamcs_parameter=yamcs_parameter,
        yamcs_window=yamcs_window,
        yamcs_exact_start=resolved_start,
        yamcs_exact_stop=resolved_stop,
        yamcs_start_picker=start_picker,
        yamcs_stop_picker=stop_picker,
        yamcs_replay=yamcs_replay,
        yamcs_error=yamcs_error,
        yamcs_runs=recent_yamcs_runs(),
        yamcs_harness=harness_state,
        harness_error=harness_error,
    )


@router.post("/runs/yamcs/harness/start")
async def runs_harness_start(request: Request) -> RedirectResponse:
    raw = (await request.body()).decode("utf-8", errors="replace")
    form = parse_qs(raw)
    mode = (form.get("mode") or ["golden"])[0]
    try:
        interval = float((form.get("interval") or ["1.0"])[0])
    except ValueError:
        interval = 1.0
    try:
        harness.start(mode=mode, interval=interval)
    except PermissionError as exc:
        raise HTTPException(status_code=403, detail=str(exc)) from exc
    except (ValueError, FileNotFoundError) as exc:
        query = urlencode({"source": "yamcs", "harness_error": str(exc)})
        return RedirectResponse(url=f"/runs?{query}", status_code=303)
    return RedirectResponse(url="/runs?source=yamcs", status_code=303)


@router.post("/runs/yamcs/harness/stop")
async def runs_harness_stop(request: Request) -> RedirectResponse:
    raw = (await request.body()).decode("utf-8", errors="replace")
    form = parse_qs(raw)
    param = (form.get("yamcs_parameter") or ["/AVION/EPS/BatteryVoltage"])[0]
    try:
        state = harness.stop()
    except PermissionError as exc:
        raise HTTPException(status_code=403, detail=str(exc)) from exc
    if state.get("started_at") and state.get("stopped_at"):
        query = urlencode(
            {
                "source": "yamcs",
                "yamcs_window": "last_session",
                "yamcs_parameter": param,
                "yamcs_start": state["started_at"],
                "yamcs_stop": state["stopped_at"],
            }
        )
        return RedirectResponse(url=f"/runs?{query}", status_code=303)
    return RedirectResponse(url="/runs?source=yamcs", status_code=303)


@router.get("/advisories", response_class=HTMLResponse)
def advisories(request: Request) -> HTMLResponse:
    return render(request, "/advisories")
