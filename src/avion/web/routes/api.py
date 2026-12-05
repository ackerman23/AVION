"""JSON API routes."""

from fastapi import APIRouter
from pydantic import BaseModel, Field

from avion.web.services.birds import (
    BIRDS_WORKBOOKS,
    birds_workbook,
    replay_context,
    workbook_sheets,
)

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
