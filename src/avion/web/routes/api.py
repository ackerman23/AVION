"""JSON API routes."""

from typing import List, Optional

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from avion.web.services.birds import (
    BIRDS_WORKBOOKS,
    birds_workbook,
    replay_context,
    workbook_sheets,
)
from avion.web.services.yamcs import (
    recent_yamcs_runs,
    run_yamcs_replay,
    yamcs_status,
)
from avion.web.services.yamcs_harness import harness

router = APIRouter(prefix="/api")


@router.get("/health")
def health() -> dict:
    return {
        "status": "ok",
        "service": "avion",
        "mode": "advisory-only",
        "commanding": False,
    }


class ReplayRequestModel(BaseModel):
    satellite: str = Field(default="UGUISU", min_length=1)
    sheet: str = Field(default="23 October 2020", min_length=1)
    first_row: int = Field(default=2, ge=2)
    last_row: int = Field(default=101, ge=2)


@router.post("/runs/replay")
def replay(request: ReplayRequestModel) -> dict:
    if request.satellite not in BIRDS_WORKBOOKS:
        return {
            "status": "invalid",
            "reason": "unknown satellite",
        }
    if birds_workbook(request.satellite) is None:
        return {
            "status": "unavailable",
            "reason": "source workbook is not populated",
        }
    if request.last_row < request.first_row:
        return {
            "status": "invalid",
            "reason": "last_row must not precede first_row",
        }
    path = birds_workbook(request.satellite)
    if path is None:
        return {
            "status": "unavailable",
            "reason": "source workbook is not populated",
        }
    if request.sheet not in workbook_sheets(path):
        return {
            "status": "invalid",
            "reason": "unknown sheet",
        }
    try:
        result = replay_context(
            request.satellite,
            request.sheet,
            request.first_row,
            request.last_row,
        )
    except (ValueError, OSError) as exc:
        return {"status": "invalid", "reason": str(exc)}
    if result is None:
        return {
            "status": "unavailable",
            "reason": "source workbook is not available",
        }
    manifest = result["manifest"]
    return {
        "status": "ok",
        "run_id": manifest.run_id,
        "manifest_path": result["manifest_path"],
        "observation_count": manifest.observation_count,
        "source_row_count": manifest.source_row_count,
        "identity_sha256": manifest.identity_sha256,
    }


class YamcsReplayRequestModel(BaseModel):
    instance: Optional[str] = None
    parameters: List[str] = Field(min_length=1)
    start: str = Field(min_length=1)
    stop: str = Field(min_length=1)
    mdb_revision: Optional[str] = "xtce-1.0"


class HarnessStartRequestModel(BaseModel):
    mode: str = Field(default="golden")
    interval: float = Field(default=1.0, ge=0.1, le=10.0)


@router.get("/yamcs/status")
def api_yamcs_status() -> dict:
    return {
        **yamcs_status(),
        "recent_runs": recent_yamcs_runs(),
    }


@router.post("/yamcs/replay")
def api_yamcs_replay(request: YamcsReplayRequestModel) -> dict:
    try:
        return run_yamcs_replay(
            instance=request.instance,
            parameters=request.parameters,
            start=request.start,
            stop=request.stop,
            mdb_revision=request.mdb_revision,
        )
    except ValueError as exc:
        return {"status": "invalid", "reason": str(exc)}
    except Exception as exc:
        return {
            "status": "unavailable",
            "reason": f"{type(exc).__name__}: {exc}",
        }


@router.get("/yamcs/harness/status")
def api_yamcs_harness_status() -> dict:
    return harness.status()


@router.post("/yamcs/harness/start")
def api_yamcs_harness_start(request: HarnessStartRequestModel) -> dict:
    try:
        return harness.start(mode=request.mode, interval=request.interval)
    except PermissionError as exc:
        raise HTTPException(status_code=403, detail=str(exc)) from exc
    except (ValueError, FileNotFoundError) as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.post("/yamcs/harness/stop")
def api_yamcs_harness_stop() -> dict:
    try:
        return harness.stop()
    except PermissionError as exc:
        raise HTTPException(status_code=403, detail=str(exc)) from exc
