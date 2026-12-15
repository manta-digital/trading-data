"""Tests for the pure symbol-list diff (slice 176), driven by real EODHD rows."""

from __future__ import annotations

import copy
from typing import Any

from manta_trading.data.universe.symbol_list_diff import diff_symbol_list, twin_base

_NEXT_ID = iter(range(1, 10_000))


def _row(
    symbol: str,
    *,
    delisted: bool = False,
    name: str | None = "n",
    eodhd_type: str = "Common Stock",
    exchange: str = "NASDAQ",
) -> dict[str, Any]:
    return {
        "instrument_id": next(_NEXT_ID),
        "symbol": symbol,
        "name": name,
        "eodhd_type": eodhd_type,
        "eodhd_exchange": exchange,
        "delisted_at_eodhd": delisted,
    }


def _stored(lists: list[dict], code: str) -> dict[str, Any]:
    """An ``instruments`` row that already agrees with EODHD's row for ``code``."""
    row = next(r for r in lists if r["Code"] == code)
    return _row(
        code,
        delisted=row["delisted_at_eodhd"],
        name=row["Name"],
        eodhd_type=row["Type"],
        exchange=row["Exchange"],
    )


def _symbols(rows: list[dict]) -> list[str]:
    return [r["symbol"] for r in rows]


def test_empty_instruments_inserts_every_code(symbol_lists: list[dict]) -> None:
    diff = diff_symbol_list(symbol_lists, [])
    assert len(diff.inserts) == len(symbol_lists)
    assert not (diff.delisted or diff.relisted or diff.refreshed)
    assert {"ANT", "ANT_old", "AAPL"} <= set(_symbols(diff.inserts))


def test_index_code_comes_out_as_code_dot_indx(symbol_lists: list[dict]) -> None:
    diff = diff_symbol_list(symbol_lists, [])
    gspc = next(r for r in diff.inserts if r["symbol"] == "GSPC.INDX")
    assert gspc["canonical_id"] == "GSPC.INDX"
    assert gspc["eodhd_exchange"] == "INDX"
    assert "GSPC" not in _symbols(diff.inserts)
    assert "000906.INDX" not in _symbols(diff.inserts)  # non-USA index filtered out


def test_new_twins_grouped_by_base_ticker(symbol_lists: list[dict]) -> None:
    diff = diff_symbol_list(symbol_lists, [])
    assert [r["Code"] for r in diff.new_twins["NINE"]] == [
        "NINE_old1",
        "NINE_old2",
        "NINE_old3",
    ]
    assert [r["Code"] for r in diff.new_twins["CTX"]] == ["CTX_old1", "CTX_old2"]
    assert [r["Code"] for r in diff.new_twins["ANT"]] == ["ANT_old"]
    assert "AAPL" not in diff.new_twins


def test_twin_with_a_row_is_not_a_candidate(symbol_lists: list[dict]) -> None:
    existing = [_stored(symbol_lists, "ANT_old")]
    diff = diff_symbol_list(symbol_lists, existing)
    assert "ANT" not in diff.new_twins
    assert "ANT_old" not in _symbols(diff.inserts)


def test_company_renamed_at_eodhd_inserts_new_code_and_delists_old(
    symbol_lists: list[dict],
) -> None:
    # OLDCO left the active list and no twin exists; the new code is just a new row.
    diff = diff_symbol_list(symbol_lists, [_row("OLDCO")])
    assert "MSFT" in _symbols(diff.inserts)
    assert diff.delisted == [
        {
            "instrument_id": diff.delisted[0]["instrument_id"],
            "symbol": "OLDCO",
            "in_eodhd_delisted": False,
        }
    ]
    assert not diff.new_twins.get("OLDCO")


def test_delisted_here_and_active_at_eodhd_is_marked_active(
    symbol_lists: list[dict],
) -> None:
    mrin = _stored(symbol_lists, "MRIN")
    mrin["delisted_at_eodhd"] = True
    diff = diff_symbol_list(symbol_lists, [mrin])
    assert diff.relisted == [{"instrument_id": mrin["instrument_id"], "symbol": "MRIN"}]
    assert not diff.delisted


def test_active_here_and_in_eodhd_delisted_list_is_marked_delisted(
    symbol_lists: list[dict],
) -> None:
    aab = _stored(symbol_lists, "AAB")
    aab["delisted_at_eodhd"] = False
    diff = diff_symbol_list(symbol_lists, [aab])
    assert diff.delisted == [
        {
            "instrument_id": aab["instrument_id"],
            "symbol": "AAB",
            "in_eodhd_delisted": True,
        }
    ]


def test_active_here_and_in_neither_list_is_marked_with_in_neither(
    symbol_lists: list[dict],
) -> None:
    gone = _row("GONE")
    diff = diff_symbol_list(symbol_lists, [gone])
    assert diff.delisted[0]["in_eodhd_delisted"] is False
    assert diff.delisted[0]["instrument_id"] == gone["instrument_id"]


def test_delisted_here_and_in_neither_list_is_left_alone(
    symbol_lists: list[dict],
) -> None:
    diff = diff_symbol_list(symbol_lists, [_row("GONE", delisted=True)])
    assert not (diff.delisted or diff.relisted or diff.refreshed)


def test_existing_row_with_a_foreign_canonical_id_is_refreshed_not_inserted(
    symbol_lists: list[dict],
) -> None:
    # The match is by symbol, so a row whose canonical id is X.NYSE gains no second row.
    stored = _stored(symbol_lists, "AAPL")
    stored["canonical_id"] = "AAPL.NYSE"
    stored["name"] = "Apple (old name)"
    diff = diff_symbol_list(symbol_lists, [stored])
    assert "AAPL" not in _symbols(diff.inserts)
    assert len(diff.refreshed) == 1
    assert diff.refreshed[0]["instrument_id"] == stored["instrument_id"]
    assert diff.refreshed[0]["name"] != "Apple (old name)"


def test_type_and_exchange_changes_are_refreshed(symbol_lists: list[dict]) -> None:
    stored = _stored(symbol_lists, "SPY")
    stored["eodhd_type"] = "Common Stock"
    stored["eodhd_exchange"] = "NYSE"
    refreshed = diff_symbol_list(symbol_lists, [stored]).refreshed
    assert [(r["eodhd_type"], r["eodhd_exchange"]) for r in refreshed] == [
        ("ETF", "NYSE ARCA")
    ]


def test_empty_eodhd_name_keeps_the_stored_name(symbol_lists: list[dict]) -> None:
    rows = copy.deepcopy(symbol_lists)
    next(r for r in rows if r["Code"] == "AAPL")["Name"] = ""
    stored = _stored(symbol_lists, "AAPL")
    assert not diff_symbol_list(rows, [stored]).refreshed


def test_no_difference_yields_no_changes(symbol_lists: list[dict]) -> None:
    existing = []
    for r in symbol_lists:
        stored = _stored(symbol_lists, r["Code"])
        if r["Exchange"] == "INDX":
            stored["symbol"] = f"{r['Code']}.INDX"
        existing.append(stored)
    diff = diff_symbol_list(symbol_lists, existing)
    assert not (diff.inserts or diff.delisted or diff.relisted or diff.refreshed)


def test_untouched_tickers_and_their_twins_appear_in_no_list(
    symbol_lists: list[dict],
) -> None:
    nine = _stored(symbol_lists, "NINE")
    nine["delisted_at_eodhd"] = True  # would be marked active
    ant = _row("ANT")  # active here and listed; no change either way
    diff = diff_symbol_list(
        symbol_lists, [nine, ant], untouched=frozenset({"NINE", "ANT"})
    )
    everywhere = (
        _symbols(diff.inserts)
        + _symbols(diff.delisted)
        + _symbols(diff.relisted)
        + _symbols(diff.refreshed)
    )
    assert not {"NINE", "ANT", "ANT_old", "NINE_old1", "NINE_old2", "NINE_old3"} & set(
        everywhere
    )
    assert set(diff.new_twins) == {"CTX", "CMM", "DCM", "EMIS", "INHD"}


def test_a_code_in_both_lists_counts_as_active(symbol_lists: list[dict]) -> None:
    rows = copy.deepcopy(symbol_lists)
    dup = copy.deepcopy(next(r for r in rows if r["Code"] == "MRIN"))
    dup["delisted_at_eodhd"] = True
    rows.append(dup)
    stored = _stored(symbol_lists, "MRIN")
    diff = diff_symbol_list(rows, [stored])
    assert not (diff.delisted or diff.relisted)


def test_twin_base_pattern() -> None:
    assert twin_base("CTX_old2") == "CTX"
    assert twin_base("ANT_old") == "ANT"
    assert twin_base("ANT") is None
    assert twin_base("OLDEST") is None
    assert twin_base("X_older") is None
