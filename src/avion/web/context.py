"""Shared template configuration."""

from pathlib import Path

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


def page_context(request, path: str, **context) -> dict:
    result = {
        "navigation": NAVIGATION,
        "active_path": path,
        "page": PAGES[path],
    }
    result.update(context)
    return result
