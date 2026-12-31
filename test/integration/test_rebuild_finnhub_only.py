"""``run_rebuild`` is the Finnhub enrichment only, and never deletes (slice 176)."""

from __future__ import annotations

import psycopg
import pytest
import respx
from httpx import Response
from symbol_list_support import seed_row

from manta_trading.data.universe.rebuild import run_rebuild

FINNHUB_PROFILE = "https://finnhub.io/api/v1/stock/profile2"


@pytest.mark.asyncio
@respx.mock
async def test_a_non_us_finnhub_row_stays_and_is_counted(migrated_db: str) -> None:
    with psycopg.connect(migrated_db, autocommit=True) as conn:
        seed_row(conn, "ADRX")
        seed_row(conn, "USCO")
    respx.get(FINNHUB_PROFILE).mock(
        side_effect=lambda request: Response(
            200,
            json={
                "ipo": "2001-02-03",
                "exchange": "TORONTO STOCK EXCHANGE"
                if "ADRX" in str(request.url)
                else "NEW YORK STOCK EXCHANGE, INC.",
            },
        )
    )

    summary = await run_rebuild(db_url=migrated_db, finnhub_api_key="KEY")

    assert summary["non_us_left"] == 1
    assert summary["finnhub_populated"] == 1
    assert set(summary) == {
        "finnhub_populated",
        "finnhub_not_found",
        "finnhub_errors",
        "non_us_left",
        "dry_run",
    }
    with psycopg.connect(migrated_db) as conn:
        symbols = [
            r[0]
            for r in conn.execute(
                "SELECT symbol FROM instruments WHERE symbol NOT LIKE '%.CALC'"
                " ORDER BY 1"
            )
        ]
    assert symbols == ["ADRX", "USCO"]
