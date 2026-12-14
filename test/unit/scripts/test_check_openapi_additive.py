"""Slice 193 D8: the additions-only check of the OpenAPI document."""

from __future__ import annotations

import copy
import importlib
import json
import sys
from pathlib import Path
from types import ModuleType
from typing import Any

import pytest

ROOT = Path(__file__).resolve().parents[3]
SCRIPTS = ROOT / "scripts"
ARTIFACT = ROOT / "docs" / "api" / "openapi.json"


@pytest.fixture(scope="module")
def script() -> ModuleType:
    if str(SCRIPTS) not in sys.path:
        sys.path.insert(0, str(SCRIPTS))
    return importlib.import_module("check_openapi_additive")


def _document() -> dict[str, Any]:
    return {
        "paths": {
            "/bars": {
                "get": {"responses": {"200": {}, "422": {}}},
                "parameters": [],
            }
        },
        "components": {
            "schemas": {
                "Grain": {"type": "string", "enum": ["1m", "4h"]},
                "Bar": {
                    "description": "A bar.",
                    "properties": {
                        "close": {"title": "Close", "type": "number"},
                        "title": {"type": "string"},
                    },
                    "required": ["close"],
                },
            }
        },
    }


def _run(script: ModuleType, tmp_path: Path, old: object, new: object) -> int:
    before, after = tmp_path / "old.json", tmp_path / "new.json"
    before.write_text(json.dumps(old))
    after.write_text(json.dumps(new))
    return int(script.main([str(before), str(after)]))


def _bar(document: dict[str, Any]) -> dict[str, Any]:
    bar: dict[str, Any] = document["components"]["schemas"]["Bar"]
    return bar


def _remove_path(d: dict[str, Any]) -> None:
    del d["paths"]["/bars"]


def _remove_operation(d: dict[str, Any]) -> None:
    del d["paths"]["/bars"]["get"]


def _remove_response(d: dict[str, Any]) -> None:
    del d["paths"]["/bars"]["get"]["responses"]["422"]


def _remove_schema(d: dict[str, Any]) -> None:
    del d["components"]["schemas"]["Bar"]


def _remove_property(d: dict[str, Any]) -> None:
    del _bar(d)["properties"]["close"]


def _remove_enum_member(d: dict[str, Any]) -> None:
    d["components"]["schemas"]["Grain"]["enum"].remove("4h")


def _make_optional(d: dict[str, Any]) -> None:
    _bar(d)["required"] = []


def _change_type(d: dict[str, Any]) -> None:
    _bar(d)["properties"]["close"]["type"] = "string"


def _make_nullable(d: dict[str, Any]) -> None:
    _bar(d)["properties"]["close"] = {"anyOf": [{"type": "number"}, {"type": "null"}]}


@pytest.mark.parametrize(
    ("break_it", "named"),
    [
        (_remove_path, "removed path: /bars"),
        (_remove_operation, "removed operation: GET /bars"),
        (_remove_response, "removed response: GET /bars 422"),
        (_remove_schema, "removed schema: Bar"),
        (_remove_property, "removed property: Bar.close"),
        (_remove_enum_member, "removed enum member: Grain.4h"),
        (_make_optional, "no longer required: Bar.close"),
        (_change_type, "changed definition: Bar.close"),
        (_make_nullable, "changed definition: Bar.close"),
    ],
)
def test_a_removal_or_a_change_fails_and_is_named(
    script: ModuleType,
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
    break_it: Any,
    named: str,
) -> None:
    new = _document()
    break_it(new)
    assert _run(script, tmp_path, _document(), new) == 1
    assert named in capsys.readouterr().err


@pytest.mark.parametrize("required", [["close"], ["close", "period_end"]])
def test_an_added_property_passes_and_is_listed(
    script: ModuleType,
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
    required: list[str],
) -> None:
    new = _document()
    _bar(new)["properties"]["period_end"] = {"type": "string"}
    _bar(new)["required"] = required
    assert _run(script, tmp_path, _document(), new) == 0
    assert "Bar.period_end" in capsys.readouterr().out


def test_an_added_enum_member_passes(script: ModuleType, tmp_path: Path) -> None:
    new = _document()
    new["components"]["schemas"]["Grain"]["enum"].append("1d")
    assert _run(script, tmp_path, _document(), new) == 0


def test_a_changed_description_passes(script: ModuleType, tmp_path: Path) -> None:
    new = copy.deepcopy(_document())
    _bar(new)["description"] = "Another."
    _bar(new)["properties"]["close"]["description"] = "The last price."
    _bar(new)["properties"]["close"]["title"] = "Last"
    assert _run(script, tmp_path, _document(), new) == 0


def test_a_field_named_like_an_annotation_is_still_compared(
    script: ModuleType,
) -> None:
    old = _document()
    inline = {"properties": {"title": {"type": "string"}}}
    _bar(old)["properties"]["nested"] = inline
    new = copy.deepcopy(old)
    _bar(new)["properties"]["nested"]["properties"] = {}
    assert script.compare(old, new).failures


def test_the_committed_document_against_itself_adds_nothing(
    script: ModuleType,
) -> None:
    document = json.loads(ARTIFACT.read_text())
    result = script.compare(document, document)
    assert (result.failures, result.added) == ([], [])


def test_the_committed_document_without_a_bar_field_fails(
    script: ModuleType,
) -> None:
    document = json.loads(ARTIFACT.read_text())
    broken = copy.deepcopy(document)
    del broken["components"]["schemas"]["BarRecord"]["properties"]["close"]
    assert script.compare(document, broken).failures == [
        "removed property: BarRecord.close"
    ]


@pytest.mark.parametrize("content", ['{"openapi": "3.1.0"}', "not json", None])
def test_a_file_that_is_not_a_document_is_refused(
    script: ModuleType,
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
    content: str | None,
) -> None:
    other = tmp_path / "other.json"
    if content is not None:
        other.write_text(content)
    assert script.main([str(other), str(ARTIFACT)]) == 1
    assert str(other) in capsys.readouterr().err
