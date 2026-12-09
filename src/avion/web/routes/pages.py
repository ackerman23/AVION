"""Jinja workspace routes."""

from fastapi import APIRouter, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from pathlib import Path

from avion.web.context import page_context
from avion.web.services.birds import (
    BIRDS_COMMIT,
    BIRDS_ROOT,
    BIRDS_WORKBOOKS,
    RUN_ROOT,
    VALIDATED_SATELLITES,
    birds_workbook,
    replay_context,
    workbook_sheets,
)
from avion.web.services.yamcs import (
    DEFAULT_PARAMETERS,
    recent_yamcs_runs,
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
        yamcs_info=yamcs_status(),
        yamcs_default_parameters=DEFAULT_PARAMETERS,
        yamcs_runs=recent_yamcs_runs(),
        yamcs_harness=harness.status(),
    )


@router.get("/advisories", response_class=HTMLResponse)
def advisories(request: Request) -> HTMLResponse:
    return render(request, "/advisories")
