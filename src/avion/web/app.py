"""Minimal FastAPI application for the AVION ground-side web interface."""

import os
from pathlib import Path

import uvicorn
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from avion.web.routes.api import router as api_router
from avion.web.routes.pages import router as pages_router

BASE_DIR = Path(__file__).resolve().parent

app = FastAPI(
    title="AVION",
    version="0.1.0",
    description="Ground-first, advisory-only spacecraft health intelligence.",
)
app.mount("/static", StaticFiles(directory=BASE_DIR / "static"), name="static")
app.include_router(api_router)
app.include_router(pages_router)


def run() -> None:
    uvicorn.run(
        "avion.web.app:app",
        host=os.getenv("AVION_HOST", "127.0.0.1"),
        port=int(os.getenv("AVION_PORT", "8000")),
        reload=os.getenv("AVION_ENVIRONMENT", "development") == "development",
    )
