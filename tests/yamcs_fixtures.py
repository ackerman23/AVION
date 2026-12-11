"""Offline Yamcs fixtures backed by the real yamcs-client parsing classes.

Responses are stored in Yamcs REST/protobuf JSON format. When ``yamcs-client``
is installed they are parsed into ``yamcs.client.tmtc.model.ParameterValue``
via its bundled protobuf runtime; when ``yamcs-client`` is absent (default
``--extra dev`` installs), a small shim parses the same JSON contract so unit,
CLI and boundary tests still run.
"""

from __future__ import annotations

import base64
import json
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from types import SimpleNamespace
from typing import Any, Optional

try:
    from yamcs.client.tmtc.model import ParameterValue as _YamcsParameterValue
    from yamcs.protobuf._runtime import json_format as _json_format
    from yamcs.protobuf.pvalue import pvalue_pb2 as _pvalue_pb2

    HAS_YAMCS_CLIENT = True
except ImportError:  # pragma: no cover - exercised when yamcs extra is omitted
    HAS_YAMCS_CLIENT = False

FIXTURE = Path(__file__).parent / "fixtures" / "yamcs" / "eps_archive_values.json"

# Every client method the AVION Yamcs path is allowed to call. Anything else
# (commanding, links, processors, parameter writes) is a boundary violation.
ALLOWED_CLIENT_METHODS = frozenset(
    {"get_server_info", "get_mdb", "get_archive", "get_parameter", "list_parameter_values"}
)


def load_fixture() -> dict:
    return json.loads(FIXTURE.read_text(encoding="utf-8"))


def utc(text: str) -> datetime:
    return datetime.fromisoformat(text.replace("Z", "+00:00"))


def _parse_json_value(value_dict: Optional[dict]) -> Any:
    if not value_dict:
        return None
    kind = value_dict.get("type")
    if kind == "DOUBLE":
        return float(value_dict["doubleValue"])
    if kind == "FLOAT":
        return float(value_dict["floatValue"])
    if kind == "UINT32":
        return int(value_dict["uint32Value"])
    if kind == "SINT32":
        return int(value_dict["sint32Value"])
    if kind == "UINT64":
        return int(value_dict["uint64Value"])
    if kind == "SINT64":
        return int(value_dict["sint64Value"])
    if kind == "BOOLEAN":
        return bool(value_dict["booleanValue"])
    if kind in {"STRING", "ENUMERATED"}:
        return str(value_dict["stringValue"])
    if kind == "BINARY":
        return base64.b64decode(value_dict["binaryValue"])
    if kind == "TIMESTAMP":
        return utc(value_dict["stringValue"])
    if kind == "ARRAY":
        return [_parse_json_value(item) for item in value_dict.get("arrayValue", [])]
    if kind == "AGGREGATE":
        agg = value_dict["aggregateValue"]
        return {
            name: _parse_json_value(val)
            for name, val in zip(agg.get("name", []), agg.get("value", []))
        }
    return None


@dataclass(frozen=True)
class _FallbackParameterValue:
    name: str
    generation_time: datetime
    reception_time: Optional[datetime]
    raw_value: Any
    eng_value: Any
    validity_status: Optional[str]
    monitoring_result: Optional[str]
    range_condition: Optional[str]


def parameter_value(payload: dict) -> Any:
    if HAS_YAMCS_CLIENT:
        proto = _json_format.ParseDict(payload, _pvalue_pb2.ParameterValue())
        return _YamcsParameterValue(proto)
    ident = payload.get("id", {})
    ns = ident.get("namespace")
    name = f"{ns}/{ident['name']}" if ns else ident["name"]
    acq_time = payload.get("acquisitionTime")
    return _FallbackParameterValue(
        name=name,
        generation_time=utc(payload["generationTime"]),
        reception_time=utc(acq_time) if acq_time else None,
        raw_value=_parse_json_value(payload.get("rawValue")),
        eng_value=_parse_json_value(payload.get("engValue")),
        validity_status=payload.get("acquisitionStatus"),
        monitoring_result=payload.get("monitoringResult"),
        range_condition=payload.get("rangeCondition"),
    )


class FixtureArchive:
    """Implements ``list_parameter_values`` with Yamcs semantics.

    ``start`` is inclusive, ``stop`` exclusive, results ascending by generation time.
    """

    def __init__(self, values: list[Any], calls: list | None = None) -> None:
        self.values = values
        self.calls = calls if calls is not None else []

    def list_parameter_values(self, parameter, start=None, stop=None, **kwargs):
        self.calls.append(("list_parameter_values", parameter, {"start": start, "stop": stop, **kwargs}))
        selected = [
            value for value in self.values
            if value.name == parameter
            and (start is None or value.generation_time >= start)
            and (stop is None or value.generation_time < stop)
        ]
        ordered = sorted(
            selected,
            key=lambda value: value.generation_time,
            reverse=bool(kwargs.get("descending", False)),
        )
        page_size = kwargs.get("page_size")
        if isinstance(page_size, int):
            ordered = ordered[:page_size]
        return iter(ordered)


class FixtureMdb:
    def __init__(self, units: dict[str, str], calls: list) -> None:
        self.units = units
        self.calls = calls

    def get_parameter(self, name: str):
        self.calls.append(("get_parameter", name))
        unit = self.units.get(name)
        return SimpleNamespace(units=[unit] if unit else [])


class FixtureClient:
    """Stand-in for ``yamcs.client.YamcsClient`` that records every call."""

    def __init__(self, host: str, *, values, units, version: str = "5.14.2") -> None:
        self.host = host
        self.calls: list = []
        self._archive = FixtureArchive(values, self.calls)
        self._mdb = FixtureMdb(units, self.calls)
        self._version = version

    def get_server_info(self):
        self.calls.append(("get_server_info",))
        return SimpleNamespace(version=self._version)

    def get_mdb(self, instance: str):
        self.calls.append(("get_mdb", instance))
        return self._mdb

    def get_archive(self, instance: str):
        self.calls.append(("get_archive", instance))
        return self._archive

    def __getattr__(self, name: str):
        raise AssertionError(f"AVION called a non-allowlisted Yamcs client method: {name}")


def fixture_values() -> list[Any]:
    return [parameter_value(case["yamcs"]) for case in load_fixture()["cases"]]
