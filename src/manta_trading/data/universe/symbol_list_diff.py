"""The pure diff between EODHD's symbol lists and ``instruments`` (slice 176).

No I/O. Takes the filtered EODHD rows (``fetch_v1_universe`` output) and the
current ``instruments`` rows, matched by ``symbol``, and returns plain row lists
for ``InstrumentRegistry.apply_symbol_list_changes`` plus the new ``_old``
twins that ``reused_tickers`` examines. The update run computes it twice: a
move renames a row, which changes what is missing.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Any

from manta_trading.data.universe.rebuild import build_upsert_rows

# The only place an ``_old`` symbol is told from any other (detection only):
# ``X_old`` followed by optional digits, as EODHD names an earlier holder of ``X``.
_OLD_TWIN = re.compile(r"^(?P<base>.+)_old\d*$")

_COMPARED = ("name", "eodhd_type", "eodhd_exchange")


@dataclass
class SymbolListDiff:
    """What the lists say should change in ``instruments``. Rows sorted by symbol."""

    inserts: list[dict[str, Any]] = field(default_factory=list)
    """``build_upsert_rows`` dicts for every code with no row."""

    delisted: list[dict[str, Any]] = field(default_factory=list)
    """Active rows EODHD no longer lists as active: ``instrument_id``,
    ``symbol`` and ``in_eodhd_delisted`` (False: in neither list)."""

    relisted: list[dict[str, Any]] = field(default_factory=list)
    """Delisted rows EODHD lists as active: ``instrument_id``, ``symbol``."""

    refreshed: list[dict[str, Any]] = field(default_factory=list)
    """Rows whose name, type or exchange differ: ``instrument_id``, ``symbol`` and
    the three values to write."""

    new_twins: dict[str, list[dict[str, Any]]] = field(default_factory=dict)
    """Filtered EODHD delisted rows of new ``_old`` twins, grouped by base ticker."""


def twin_base(code: str) -> str | None:
    """The base ticker if ``code`` has the ``_old`` twin shape, else None."""
    match = _OLD_TWIN.match(code)
    return match.group("base") if match else None


def diff_symbol_list(
    eodhd_rows: list[dict],
    existing_rows: list[dict[str, Any]],
    untouched: frozenset[str] = frozenset(),
) -> SymbolListDiff:
    """Diff the filtered EODHD rows against the current ``instruments`` rows.

    Args:
        eodhd_rows: ``fetch_v1_universe`` rows (``Code``, ``Name``, ``Type``,
            ``Exchange``, ``delisted_at_eodhd``).
        existing_rows: ``instruments`` rows with ``instrument_id``, ``symbol``,
            ``name``, ``eodhd_type``, ``eodhd_exchange``, ``delisted_at_eodhd``.
        untouched: Base tickers left alone this run (refused and pending). They
            and their new twins appear in no list.
    """
    existing = {row["symbol"]: row for row in existing_rows}
    listed = _listed_by_symbol(eodhd_rows)
    left_alone = _left_alone_symbols(listed, existing, untouched)
    diff = SymbolListDiff()

    for symbol, row in sorted(listed.items()):
        if symbol in left_alone:
            continue
        current = existing.get(symbol)
        if current is None:
            diff.inserts.append(row)
            base = twin_base(symbol) if row["delisted_at_eodhd"] else None
            if base is not None:
                diff.new_twins.setdefault(base, []).append(row["_eodhd_row"])
            continue
        _compare(diff, current, row)

    for symbol, current in sorted(existing.items()):
        if symbol in listed or symbol in left_alone or current["delisted_at_eodhd"]:
            continue
        diff.delisted.append(_mark(current, in_eodhd_delisted=False))
    _sort_by_symbol(diff)
    return diff


def _listed_by_symbol(eodhd_rows: list[dict]) -> dict[str, dict[str, Any]]:
    """Upsert rows keyed by symbol; a code in both lists counts as active."""
    listed: dict[str, dict[str, Any]] = {}
    for eodhd_row, upsert in zip(
        eodhd_rows, build_upsert_rows(eodhd_rows, {}), strict=True
    ):
        upsert["_eodhd_row"] = eodhd_row
        seen = listed.get(upsert["symbol"])
        if seen is None or (
            seen["delisted_at_eodhd"] and not upsert["delisted_at_eodhd"]
        ):
            listed[upsert["symbol"]] = upsert
    return listed


def _left_alone_symbols(
    listed: dict[str, dict[str, Any]],
    existing: dict[str, dict[str, Any]],
    untouched: frozenset[str],
) -> set[str]:
    """The untouched tickers and every new twin (no row yet) of one."""
    left_alone = set(untouched)
    for symbol, row in listed.items():
        base = twin_base(symbol) if row["delisted_at_eodhd"] else None
        if base in untouched and symbol not in existing:
            left_alone.add(symbol)
    return left_alone


def _compare(
    diff: SymbolListDiff, current: dict[str, Any], row: dict[str, Any]
) -> None:
    """Classify one row that EODHD lists and ``instruments`` has."""
    if not row["delisted_at_eodhd"] and current["delisted_at_eodhd"]:
        diff.relisted.append(
            {"instrument_id": current["instrument_id"], "symbol": row["symbol"]}
        )
    elif row["delisted_at_eodhd"] and not current["delisted_at_eodhd"]:
        diff.delisted.append(_mark(current, in_eodhd_delisted=True))
    # An empty EODHD name carries no information: keep the stored one.
    wanted = {col: row[col] for col in _COMPARED}
    wanted["name"] = wanted["name"] or current["name"]
    if any(wanted[col] != current[col] for col in _COMPARED):
        diff.refreshed.append(
            {
                "instrument_id": current["instrument_id"],
                "symbol": row["symbol"],
                **wanted,
            }
        )


def _mark(current: dict[str, Any], *, in_eodhd_delisted: bool) -> dict[str, Any]:
    return {
        "instrument_id": current["instrument_id"],
        "symbol": current["symbol"],
        "in_eodhd_delisted": in_eodhd_delisted,
    }


def _sort_by_symbol(diff: SymbolListDiff) -> None:
    for rows in (diff.inserts, diff.delisted, diff.relisted, diff.refreshed):
        rows.sort(key=lambda r: r["symbol"])
    for rows in diff.new_twins.values():
        rows.sort(key=lambda r: r["Code"])
