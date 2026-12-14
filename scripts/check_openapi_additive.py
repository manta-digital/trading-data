"""Check that a new OpenAPI document only adds to an old one (slice 193 D8).

A path, operation, response status, component schema, schema property or
component enum member of the old document that is missing from the new one is a
failure, and so is an existing property that leaves its schema's ``required``
list or whose definition differs, annotations aside. New paths, schemas,
properties and component enum members pass, also when a property joins
``required``. Request parameters are not compared.

Run:
    git show <commit>:docs/api/openapi.json > /tmp/openapi-before.json
    uv run python scripts/check_openapi_additive.py \\
        /tmp/openapi-before.json docs/api/openapi.json
"""

from __future__ import annotations

import argparse
import json
import sys
from collections.abc import Mapping
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

_HTTP_METHODS = frozenset(
    {"get", "put", "post", "delete", "options", "head", "patch", "trace"}
)
_ANNOTATION_KEYS = frozenset({"title", "description", "examples"})
"""Keys that describe a schema without changing what it accepts."""
_PROPERTIES = "properties"


class NotOpenApiError(Exception):
    """A file that is missing or is not an OpenAPI document."""


@dataclass
class Comparison:
    """What differs between two documents."""

    failures: list[str] = field(default_factory=list)
    added: list[str] = field(default_factory=list)


def _type_of(node: Any) -> Any:
    """``node`` without annotation keys at any depth.

    The keys under ``properties`` are field names, not annotations: a field
    called ``title`` is kept.
    """
    if isinstance(node, list):
        return [_type_of(item) for item in node]
    if not isinstance(node, dict):
        return node
    stripped: dict[str, Any] = {}
    for key, value in node.items():
        if key in _ANNOTATION_KEYS:
            continue
        if key == _PROPERTIES:
            stripped[key] = {name: _type_of(sub) for name, sub in value.items()}
        else:
            stripped[key] = _type_of(value)
    return stripped


def _compare_paths(
    old: Mapping[str, Any], new: Mapping[str, Any], result: Comparison
) -> None:
    for path, operations in old.items():
        if path not in new:
            result.failures.append(f"removed path: {path}")
            continue
        for method, operation in operations.items():
            if method not in _HTTP_METHODS:
                continue
            name = f"{method.upper()} {path}"
            if method not in new[path]:
                result.failures.append(f"removed operation: {name}")
                continue
            statuses = new[path][method].get("responses", {})
            for status in operation.get("responses", {}):
                if status not in statuses:
                    result.failures.append(f"removed response: {name} {status}")


def _compare_schemas(
    old: Mapping[str, Any], new: Mapping[str, Any], result: Comparison
) -> None:
    for schema, body in old.items():
        if schema not in new:
            result.failures.append(f"removed schema: {schema}")
            continue
        members = new[schema].get("enum", [])
        result.failures.extend(
            f"removed enum member: {schema}.{member}"
            for member in body.get("enum", [])
            if member not in members
        )
        new_properties = new[schema].get(_PROPERTIES, {})
        required = new[schema].get("required", [])
        result.failures.extend(
            f"no longer required: {schema}.{name}"
            for name in body.get("required", [])
            if name in new_properties and name not in required
        )
        for name, definition in body.get(_PROPERTIES, {}).items():
            if name not in new_properties:
                result.failures.append(f"removed property: {schema}.{name}")
                continue
            before, after = _type_of(definition), _type_of(new_properties[name])
            if before != after:
                result.failures.append(
                    f"changed definition: {schema}.{name}: "
                    f"{json.dumps(before)} -> {json.dumps(after)}"
                )
    for schema, body in new.items():
        old_properties = old.get(schema, {}).get(_PROPERTIES, {})
        result.added.extend(
            f"{schema}.{name}"
            for name in body.get(_PROPERTIES, {})
            if name not in old_properties
        )


def compare(old: Mapping[str, Any], new: Mapping[str, Any]) -> Comparison:
    """The failures and the added properties of ``new`` against ``old``."""
    result = Comparison()
    _compare_paths(old["paths"], new["paths"], result)
    _compare_schemas(
        old.get("components", {}).get("schemas", {}),
        new.get("components", {}).get("schemas", {}),
        result,
    )
    return result


def _load(path: Path) -> dict[str, Any]:
    try:
        document = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        # Unreadable or not JSON: the caller reports it and exits non-zero.
        raise NotOpenApiError(f"cannot read {path}: {exc}") from exc
    if not isinstance(document, dict) or "paths" not in document:
        raise NotOpenApiError(f"{path} is not an OpenAPI document: it has no 'paths'")
    return document


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("old", type=Path, help="the earlier openapi.json")
    parser.add_argument("new", type=Path, help="the later openapi.json")
    args = parser.parse_args(argv)

    try:
        result = compare(_load(args.old), _load(args.new))
    except NotOpenApiError as exc:
        print(exc, file=sys.stderr)
        return 1

    if result.failures:
        for failure in result.failures:
            print(failure, file=sys.stderr)
        return 1
    for added in result.added:
        print(added)
    print(f"additions only: {len(result.added)} properties added")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
