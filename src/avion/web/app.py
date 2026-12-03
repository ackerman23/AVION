"""Minimal FastAPI application for the AVION ground-side web interface."""

import os
from pathlib import Path

import uvicorn
from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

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


def render_page(request: Request, path: str) -> HTMLResponse:
    return templates.TemplateResponse(
        request=request,
        name="page.html",
        context={
            "navigation": NAVIGATION,
            "active_path": path,
            "page": PAGES[path],
        },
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
    return render_page(request, "/")


@app.get("/datasets", response_class=HTMLResponse)
def datasets(request: Request) -> HTMLResponse:
    return render_page(request, "/datasets")


@app.get("/runs", response_class=HTMLResponse)
def runs(request: Request) -> HTMLResponse:
    return render_page(request, "/runs")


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

