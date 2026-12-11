"""Static and runtime no-command-route checks for the Yamcs integration.

Covers SW-TC-009 and SYS-TC-009: AVION must never import, expose or call any
Yamcs commanding, link, processor or parameter-write API.
"""

from __future__ import annotations

import ast
from pathlib import Path

from avion.cli import _replay_yamcs
from avion.plugins.yamcs import YamcsArchiveAdapter
from yamcs_fixtures import ALLOWED_CLIENT_METHODS, FixtureClient, fixture_values, load_fixture

ROOT = Path(__file__).resolve().parents[1]
YAMCS_PLUGIN_DIR = ROOT / "src" / "avion" / "plugins" / "yamcs"
YAMCS_WEB_SERVICE = ROOT / "src" / "avion" / "web" / "services" / "yamcs.py"
CLI_FILE = ROOT / "src" / "avion" / "cli.py"
CORE_DIR = ROOT / "src" / "avion" / "core"

FORBIDDEN_CALLS = frozenset(
    {
        "issue_command",
        "get_processor",
        "create_processor",
        "set_parameter_value",
        "set_parameter_values",
        "get_link",
        "enable_link",
        "disable_link",
        "run_action",
        "post",
        "put",
        "patch",
        "delete",
    }
)

FORBIDDEN_IMPORT_SUBSTRINGS = (
    "yamcs.client.tmtc.client",
    "yamcs.client.links",
    "yamcs.client.storage",
    "yamcs.protobuf.commanding",
    "CommandHistory",
    "ProcessorClient",
    "LinkClient",
)


def _iter_python_files(directory: Path) -> list[Path]:
    return sorted(directory.rglob("*.py"))


def test_yamcs_plugin_has_no_write_or_command_calls() -> None:
    files = [*_iter_python_files(YAMCS_PLUGIN_DIR), YAMCS_WEB_SERVICE, CLI_FILE]
    assert files

    for path in files:
        source = path.read_text(encoding="utf-8")
        for forbidden in FORBIDDEN_IMPORT_SUBSTRINGS:
            assert forbidden not in source, f"{path.name} references {forbidden}"

        tree = ast.parse(source, filename=str(path))
        for node in ast.walk(tree):
            if isinstance(node, ast.Call):
                func = node.func
                attr = func.attr if isinstance(func, ast.Attribute) else getattr(func, "id", "")
                assert attr not in FORBIDDEN_CALLS, f"{path.name} calls forbidden method {attr}"


def test_yamcs_adapter_exposes_only_read_interface() -> None:
    public_methods = {
        name
        for name, value in YamcsArchiveAdapter.__dict__.items()
        if not name.startswith("_") and callable(value)
    }
    assert public_methods == {"read"}


def test_core_has_no_yamcs_imports() -> None:
    for path in _iter_python_files(CORE_DIR):
        source = path.read_text(encoding="utf-8").lower()
        assert "yamcs" not in source, f"core file {path.name} must not reference yamcs"


def test_cli_replay_yamcs_uses_only_allowlisted_client_methods(tmp_path: Path) -> None:
    fixture = load_fixture()
    client = FixtureClient(
        "localhost:8090",
        values=fixture_values(),
        units=fixture["units"],
    )

    exit_code = _replay_yamcs(
        [
            "--host",
            "localhost:8090",
            "--instance",
            fixture["instance"],
            "--parameter",
            "/AVION/EPS/BatteryVoltage",
            "--start",
            "2025-01-02T12:00:00Z",
            "--stop",
            "2025-01-02T12:01:00Z",
            "--mdb-revision",
            fixture["mdb_revision"],
            "--destination",
            str(tmp_path),
        ],
        client_factory=lambda _host: client,
    )

    assert exit_code == 0
    called_methods = {call[0] for call in client.calls}
    assert called_methods <= ALLOWED_CLIENT_METHODS
    assert "list_parameter_values" in called_methods
