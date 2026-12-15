"""Finnhub enrichment of the instruments registry, and the v1 universe helpers.

The EODHD side of the registry (inserts, delistings, names) moved to the daily
symbol-list update (slice 176). What is left here:

* ``run_rebuild`` -- the Finnhub enrichment loop behind
  ``mt data instruments rebuild --only-finnhub``. It never deletes a row.
* ``fetch_v1_universe`` and ``build_upsert_rows`` -- the EODHD fetch and the
  row builder the symbol-list update shares.
"""

from __future__ import annotations

from typing import Any

from psycopg_pool import ConnectionPool

from manta_trading.api.finnhub.finnhubapi import FinnhubAccessError, FinnhubClient
from manta_trading.api.http_retry import RetryPolicy
from manta_trading.constants import US_EQUITY_CALENDAR_ID, AssetClass
from manta_trading.data.eodhd_ticker import (
    EODHD_INDEX_EXCHANGE,
    EODHD_US_EXCHANGE,
    with_exchange,
)
from manta_trading.data.universe.eodhd_classification import EodhdType, filter_v1_universe
from manta_trading.data.universe.eodhd_symbol_list_client import (
    EodhdSymbolListClient,
)
from manta_trading.data.universe.finnhub_ipo_client import FinnhubIpoClient
from manta_trading.data.universe.venue_mapping import is_non_us_exchange, map_finnhub_exchange
from manta_trading.logging import get_logger

_logger = get_logger(__name__)


def _make_pool(db_url: str) -> ConnectionPool:  # type: ignore[type-arg]
    pool: ConnectionPool = ConnectionPool(db_url, min_size=1, max_size=5, open=True)  # type: ignore[assignment]
    return pool


async def _run_finnhub_enrichment(
    ipo_client: FinnhubIpoClient,
    db_url: str,
    summary: dict[str, Any],
    dry_run: bool,
) -> None:
    """Run the Finnhub enrichment loop against all instruments needing it.

    Selects instruments where first_listing_date IS NULL or venue = 'US',
    fetches IPO/profile data from Finnhub, and updates the row in place.
    A row Finnhub places on a non-US exchange (cross-listing / ADR) is left
    as it is and counted in ``non_us_left``; nothing is ever deleted.

    Mutates ``summary`` in-place with finnhub_populated, finnhub_not_found,
    finnhub_errors, and non_us_left counts.
    """
    pool = _make_pool(db_url)
    try:
        finnhub_populated = finnhub_not_found = finnhub_errors = non_us_left = 0

        with pool.connection() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT symbol, canonical_id FROM instruments "
                    "WHERE first_listing_date IS NULL OR venue = 'US' "
                    "ORDER BY symbol"
                )
                to_enrich = cur.fetchall()

        _logger.info("Finnhub enrichment: %d rows to process", len(to_enrich))

        for symbol, canonical_id in to_enrich:
            try:
                enrichment = await ipo_client.enrich(symbol)
                if enrichment is None:
                    finnhub_not_found += 1
                    continue

                raw_exchange: str = enrichment.get("raw_exchange", "")
                if is_non_us_exchange(raw_exchange):
                    non_us_left += 1
                    continue

                new_venue = enrichment["venue"]
                new_calendar = enrichment["trading_calendar_id"]
                new_canonical = f"{symbol}.{new_venue}" if new_venue != "US" else canonical_id

                if not dry_run:
                    with pool.connection() as conn:
                        with conn.cursor() as cur:
                            cur.execute(
                                """
                                UPDATE instruments SET
                                    first_listing_date  = COALESCE(first_listing_date, %(ipo)s),
                                    venue               = %(venue)s,
                                    trading_calendar_id = %(calendar)s,
                                    canonical_id        = %(new_canonical_id)s,
                                    updated_at          = NOW()
                                WHERE canonical_id = %(old_canonical_id)s
                                """,
                                {
                                    "ipo": enrichment["first_listing_date"],
                                    "venue": new_venue,
                                    "calendar": new_calendar,
                                    "new_canonical_id": new_canonical,
                                    "old_canonical_id": canonical_id,
                                },
                            )
                        conn.commit()
                finnhub_populated += 1

            except FinnhubAccessError as exc:
                _logger.warning("Finnhub 403 during enrichment loop: %s; stopping Finnhub", exc)
                finnhub_errors += 1
                break
            except Exception as exc:
                _logger.warning("Finnhub enrichment error for %s: %s", symbol, exc)
                finnhub_errors += 1

        summary["non_us_left"] = non_us_left
        summary["finnhub_populated"] = finnhub_populated
        summary["finnhub_not_found"] = finnhub_not_found
        summary["finnhub_errors"] = finnhub_errors
        _logger.info(
            "Finnhub enrichment done: populated=%d not_found=%d errors=%d non_us_left=%d",
            finnhub_populated, finnhub_not_found, finnhub_errors, non_us_left,
        )
    finally:
        pool.close()


async def fetch_v1_universe(eodhd_client: EodhdSymbolListClient) -> list[dict]:
    """Active and delisted US symbols plus USA indices, filtered to the v1 universe."""
    active_us = await eodhd_client.fetch_active_us()
    delisted_us = await eodhd_client.fetch_delisted_us()
    indx_raw = await eodhd_client.fetch_indx()

    # Mark delisted flag and filter to USA for INDX
    for row in active_us:
        row["_delisted"] = False
    for row in delisted_us:
        row["_delisted"] = True
    indx_usa = [r for r in indx_raw if r.get("Country") == "USA"]
    for row in indx_usa:
        row["_delisted"] = False
        row["Exchange"] = EODHD_INDEX_EXCHANGE

    return filter_v1_universe(active_us + delisted_us + indx_usa)


def build_upsert_rows(eodhd_rows: list[dict], existing_by_symbol: dict[str, dict]) -> list[dict]:
    """Convert filtered EODHD rows to upsert dicts, applying D4 canonical_id rules.

    - Existing AV-seeded rows: keep their venue/canonical_id/trading_calendar_id.
    - New equity rows (eodhd_exchange='US'): transient venue='US', canonical_id='{sym}.US'.
    - Index rows (eodhd_exchange='INDX'): venue='INDX', canonical_id and symbol
      both '{sym}.INDX', so an index never shares a symbol with an equity (#46).
    """
    rows: list[dict] = []
    for row in eodhd_rows:
        eodhd_exchange: str = row.get("Exchange", EODHD_US_EXCHANGE)
        is_index = eodhd_exchange == EODHD_INDEX_EXCHANGE
        code: str = row["Code"]
        symbol = with_exchange(code, EODHD_INDEX_EXCHANGE) if is_index else code
        eodhd_type: str = row.get("Type", "")
        currency: str = row.get("Currency", "USD") or "USD"
        delisted_at_eodhd: bool = row.get("delisted_at_eodhd", False)
        name: str | None = (row.get("Name") or "").strip() or None  # NULL = unnamed

        existing = existing_by_symbol.get(symbol)
        if existing:
            # Preserve authoritative venue/canonical_id for AV-seeded rows (D4/D5)
            canonical_id = existing["canonical_id"]
            venue = existing["venue"]
            trading_calendar_id = existing["trading_calendar_id"]
        elif is_index:
            canonical_id = symbol
            venue = EODHD_INDEX_EXCHANGE
            trading_calendar_id = US_EQUITY_CALENDAR_ID
        else:
            canonical_id = with_exchange(symbol, EODHD_US_EXCHANGE)
            venue = EODHD_US_EXCHANGE
            trading_calendar_id = US_EQUITY_CALENDAR_ID

        rows.append({
            "canonical_id": canonical_id,
            "symbol": symbol,
            "asset_class": (
                AssetClass.EQUITY if eodhd_type != EodhdType.INDEX else AssetClass.INDEX
            ),
            "venue": venue,
            "currency": currency,
            "trading_calendar_id": trading_calendar_id,
            "eodhd_type": eodhd_type,
            "eodhd_exchange": eodhd_exchange,
            "delisted_at_eodhd": delisted_at_eodhd,
            "name": name,
        })
    return rows


async def run_rebuild(
    db_url: str,
    dry_run: bool = False,
    finnhub_api_key: str = "",
) -> dict[str, Any]:
    """Run the Finnhub enrichment over the registry.

    Args:
        db_url: PostgreSQL connection URL for the minute (TimescaleDB) database.
        dry_run: If True, fetch and count without any DB mutation.
        finnhub_api_key: Finnhub API token.

    Returns:
        Summary dict with keys: finnhub_populated, finnhub_not_found,
        finnhub_errors, non_us_left, dry_run.
    """
    finnhub_client = FinnhubClient(api_key=finnhub_api_key, http_policy=RetryPolicy())
    ipo_client = FinnhubIpoClient(finnhub_client, map_finnhub_exchange)
    summary: dict[str, Any] = {
        "finnhub_populated": 0,
        "finnhub_not_found": 0,
        "finnhub_errors": 0,
        "non_us_left": 0,
        "dry_run": dry_run,
    }
    await _run_finnhub_enrichment(ipo_client, db_url, summary, dry_run)
    return summary
