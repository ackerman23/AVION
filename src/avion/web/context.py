"""Shared template configuration."""

import hashlib
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
STATIC_DIR = BASE_DIR / "static"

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

_asset_cache: tuple[tuple[int, int], str] | None = None


def asset_version() -> str:
    global _asset_cache
    css_path = STATIC_DIR / "app.css"
    js_path = STATIC_DIR / "app.js"
    try:
        key = (css_path.stat().st_mtime_ns, js_path.stat().st_mtime_ns)
    except OSError:
        return "1"
    if _asset_cache is not None and _asset_cache[0] == key:
        return _asset_cache[1]
    digest = hashlib.sha256()
    digest.update(css_path.read_bytes())
    digest.update(js_path.read_bytes())
    version = digest.hexdigest()[:10]
    _asset_cache = (key, version)
    return version


def page_context(request, path: str, **context) -> dict:
    result = {
        "navigation": NAVIGATION,
        "active_path": path,
        "page": PAGES[path],
        "asset_version": asset_version(),
    }
    result.update(context)
    return result
