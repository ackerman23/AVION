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
    recent_yamcs_runs,
    yamcs_replay_context,
    yamcs_status,
)
from avion.web.services.yamcs_harness import harness

router = APIRouter()
BASE_DIR = Path(__file__).resolve().parents[1]
templates = Jinja2Templates(directory=BASE_DIR / "templates")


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
        available=available,
        selected_satellite=selected,
        sheets=sheets,
        commit=BIRDS_COMMIT,
        yamcs_info=yamcs_status(),
    )


@router.get("/runs", response_class=HTMLResponse)
def runs(
    request: Request,
    satellite: str = "UGUISU",
    sheet: str = "23 October 2020",
    first_row: int = 2,
    last_row: int = 101,
) -> HTMLResponse:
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

    yamcs_info = yamcs_status()
    yamcs_options = _parameter_options(yamcs_info)
    legacy_params = request.query_params.getlist("parameters")
    yamcs_parameter = (
        request.query_params.get("yamcs_parameter")
        or (legacy_params[0] if legacy_params else "/AVION/EPS/BatteryVoltage")
    ).strip()
    yamcs_start = (
        request.query_params.get("yamcs_start")
        or request.query_params.get("start")
        or ""
    ).strip()
    yamcs_stop = (
        request.query_params.get("yamcs_stop")
        or request.query_params.get("stop")
        or ""
    ).strip()
    yamcs_mdb = (
        request.query_params.get("yamcs_mdb")
        or request.query_params.get("mdb_revision")
        or "xtce-1.0"
    ).strip()

    yamcs_replay = None
    yamcs_error = None
    if yamcs_start and yamcs_stop:
        try:
            yamcs_replay = yamcs_replay_context(
                plot_parameter=yamcs_parameter,
                parameters=[opt["name"] for opt in yamcs_options],
                start=yamcs_start,
                stop=yamcs_stop,
                mdb_revision=yamcs_mdb or None,
            )
        except Exception as exc:
            yamcs_error = str(exc)

    return render(
        request,
        "/runs",
        replay=replay,
        error=error,
        satellite=satellite,
        sheet=sheet,
        first_row=first_row,
        last_row=last_row,
        validated_satellites=VALIDATED_SATELLITES,
        available_sheets=workbook_sheets(path) if path is not None else [],
        yamcs_info=yamcs_info,
        yamcs_parameter_options=yamcs_options,
        yamcs_parameter=yamcs_parameter,
        yamcs_start=yamcs_start,
        yamcs_stop=yamcs_stop,
        yamcs_mdb=yamcs_mdb,
        yamcs_replay=yamcs_replay,
        yamcs_error=yamcs_error,
        yamcs_runs=recent_yamcs_runs(),
        yamcs_harness=harness.status(),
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
    return RedirectResponse(url="/runs#yamcs-replay-title", status_code=303)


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
                "yamcs_parameter": param,
                "yamcs_start": state["started_at"],
                "yamcs_stop": state["stopped_at"],
                "yamcs_mdb": "xtce-1.0",
            }
        )
        return RedirectResponse(url=f"/runs?{query}#yamcs-replay-title", status_code=303)
    return RedirectResponse(url="/runs#yamcs-replay-title", status_code=303)


@router.get("/advisories", response_class=HTMLResponse)
def advisories(request: Request) -> HTMLResponse:
    return render(request, "/advisories")
