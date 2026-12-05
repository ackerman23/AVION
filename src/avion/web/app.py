"""Minimal FastAPI application for the AVION ground-side web interface."""

import os
from pathlib import Path
from typing import Optional

import uvicorn
import openpyxl
from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from avion.core.replay import ReplayRequest, replay_bounded
from avion.plugins.eps.birds import BIRDSWorkbookAdapter

BASE_DIR = Path(__file__).resolve().parent

app = FastAPI(
    title="AVION",
    version="0.1.0",
    description="Ground-first, advisory-only spacecraft health intelligence.",
)
app.mount("/static", StaticFiles(directory=BASE_DIR / "static"), name="static")
templates = Jinja2Templates(directory=BASE_DIR / "templates")

NAVIGATION = [
    {"label": "Overview", "path": "/", "icon": "overview"},
    {"label": "Datasets", "path": "/datasets", "icon": "datasets"},
    {"label": "Runs", "path": "/runs", "icon": "runs"},
    {"label": "Advisories", "path": "/advisories", "icon": "advisories"},
]

PAGES = {
    "/": {
        "title": "Mission overview",
        "description": "A controlled workspace for replaying and reviewing spacecraft telemetry.",
    },
    "/datasets": {
        "title": "Datasets",
        "description": "Register controlled telemetry sources with provenance and known limitations.",
    },
    "/runs": {
        "title": "Analysis runs",
        "description": "Follow reproducible processing runs and their data, model, and configuration versions.",
    },
    "/advisories": {
        "title": "Advisories",
        "description": "Review evidence, uncertainty, limitations, and analyst actions without command capability.",
    },
}

BIRDS_COMMIT = "67ad4435c5329abde65afc16e30d725cd5f2653c"
BIRDS_WORKBOOKS = {
    "UGUISU": "UGUISU.xlsx",
    "RAAVANA": "RAAVANA.xlsx",
    "NEPALISAT": "NEPALISAT.xlsx",
    "TSURU": "TSURU.xlsx",
}
BIRDS_ROOT = Path(os.getenv("AVION_DATA_DIR", "data/raw/birds")) / BIRDS_COMMIT
RUN_ROOT = Path(os.getenv("AVION_RUN_DIR", "data/runs"))


def birds_workbook(satellite: str) -> Optional[Path]:
    name = BIRDS_WORKBOOKS.get(satellite)
    if name is None:
        return None
    path = BIRDS_ROOT / name
    return path if path.is_file() else None


def workbook_sheets(path: Path) -> list[str]:
    workbook = openpyxl.load_workbook(path, read_only=True, data_only=True)
    try:
        return list(workbook.sheetnames)
    finally:
        workbook.close()


def replay_context(
    satellite: str,
    sheet: str,
    first_row: int,
    last_row: int,
) -> Optional[dict]:
    path = birds_workbook(satellite)
    if path is None:
        return None

    adapter = BIRDSWorkbookAdapter(
        path,
        satellite=satellite,
        sheet_name=sheet,
        expected_sha256={
            "UGUISU": "4eac4d50e584ac96ba94936b6cd6fe6140b3ab862153b87408bd6911ca88c140",
        }.get(satellite),
    )
    result = replay_bounded(
        adapter,
        ReplayRequest(
            source_id="birds:eps",
            satellite=satellite,
            sheet=sheet,
            first_row=first_row,
            last_row=last_row,
            configuration_id="birds-eps-offline/1",
            mapping_version="birds-eps-header/1",
        ),
        destination=RUN_ROOT,
    )
    values = [
        observation
        for observation in result.observations
        if observation.parameter_id == "EPS.BATTERY.VOLTAGE.V"
    ]

    plot_points: list[dict] = []
    numeric_values = [
        float(value.value)
        for value in values
        if isinstance(value.value, (int, float))
    ]
    minimum = min(numeric_values) if numeric_values else 0.0
    maximum = max(numeric_values) if numeric_values else 0.0
    if maximum == minimum:
        maximum = minimum + 1.0

    for value in values:
        event_time = value.event_time
        if not hasattr(event_time, "relative_seconds") or event_time.relative_seconds is None:
            continue
        if not isinstance(value.value, (int, float)):
            continue
        plot_points.append({
            "time": event_time.relative_seconds,
            "value": float(value.value),
            "row": value.source_reference.row,
        })

    return {
        "manifest": result.manifest,
        "manifest_path": str(result.manifest_path),
        "observations": result.observations,
        "plot_points": plot_points,
        "plot_min": minimum,
        "plot_max": maximum,
        "satellite": satellite,
        "sheet": sheet,
        "first_row": first_row,
        "last_row": last_row,
    }


def render_page(request: Request, path: str, **context) -> HTMLResponse:
    template_context = {
        "navigation": NAVIGATION,
        "active_path": path,
        "page": PAGES[path],
    }
    template_context.update(context)
    return templates.TemplateResponse(
        request=request,
        name="page.html",
        context=template_context,
    )


@app.get("/api/health")
def health() -> dict:
    return {
        "status": "ok",
        "service": "avion",
        "mode": "advisory-only",
        "commanding": False,
    }


@app.get("/", response_class=HTMLResponse)
def overview(request: Request) -> HTMLResponse:
    registered = sum(
        birds_workbook(satellite) is not None
        for satellite in BIRDS_WORKBOOKS
    )
    return render_page(
        request,
        "/",
        registered_datasets=registered,
        run_count=len(list(RUN_ROOT.glob("replay-*.json"))) if RUN_ROOT.exists() else 0,
    )


@app.get("/datasets", response_class=HTMLResponse)
def datasets(request: Request) -> HTMLResponse:
    available = [
        {"satellite": satellite, "file_name": name}
        for satellite, name in BIRDS_WORKBOOKS.items()
        if birds_workbook(satellite) is not None
    ]
    selected = request.query_params.get("satellite", "UGUISU")
    path = birds_workbook(selected)
    sheets = workbook_sheets(path) if path is not None else []
    return render_page(
        request,
        "/datasets",
        available=available,
        selected_satellite=selected,
        sheets=sheets,
        commit=BIRDS_COMMIT,
    )


@app.get("/runs", response_class=HTMLResponse)
def runs(
    request: Request,
    satellite: str = "UGUISU",
    sheet: str = "23 October 2020",
    first_row: int = 2,
    last_row: int = 101,
) -> HTMLResponse:
    replay = None
    error = None
    if birds_workbook(satellite) is None:
        error = "The pinned UGUISU workbook is not present. Run make populate-birds."
    elif sheet not in workbook_sheets(birds_workbook(satellite)):
        error = "The selected sheet is not present in the source workbook."
    else:
        try:
            replay = replay_context(satellite, sheet, first_row, last_row)
        except (ValueError, OSError) as exc:
            error = str(exc)

    return render_page(
        request,
        "/runs",
        replay=replay,
        error=error,
        satellite=satellite,
        sheet=sheet,
        first_row=first_row,
        last_row=last_row,
    )


@app.get("/advisories", response_class=HTMLResponse)
def advisories(request: Request) -> HTMLResponse:
    return render_page(request, "/advisories")


def run() -> None:
    uvicorn.run(
        "avion.web.app:app",
        host=os.getenv("AVION_HOST", "127.0.0.1"),
        port=int(os.getenv("AVION_PORT", "8000")),
        reload=os.getenv("AVION_ENVIRONMENT", "development") == "development",
    )
