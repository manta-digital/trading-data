"""Unit tests for the /api/v1/bars endpoint and supporting models."""

from __future__ import annotations

import contextlib
from collections.abc import Iterator
from datetime import UTC, date, datetime, timedelta
from typing import Any
from unittest.mock import MagicMock, patch

import msgpack
import pandas as pd
import psycopg
import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from manta_trading.api_server.app import create_app
from manta_trading.api_server.deps import get_db_pool
from manta_trading.api_server.models.responses import (
    AppliedEquityBarParams,
    BarsResponse,
)
from manta_trading.api_server.queries import UniverseEdgeCache
from manta_trading.constants import (
    API_MAX_BARS_PER_REQUEST,
    API_SERVING_SESSION,
    BARS_PER_TRADING_DAY,
    GRANULARITY_SOURCE,
    MAX_SESSION_MINUTES_PER_REQUEST,
    PRINTS_ALL_1M_ONLY_MESSAGE,
    TRADING_DAYS_PER_CALENDAR_DAY,
    CycleGranularity,
    Granularity,
    PrintMode,
    SessionMode,
)
from manta_trading.market.closing_print import without_closing_print
from manta_trading.market.maintenance.cagg_freshness import (
    FreshnessVerdict,
    StalenessSignal,
)
from manta_trading.market.session_bars import MissingExtendedBoundsError
from manta_trading.market.timescale_daily_db import TimescaleDailyDataDB
from manta_trading.market.timescale_minute_db import TimescaleMinuteDataDB

_BARS_MODULE = "manta_trading.api_server.routes.bars"


def _make_ohlcv_df(n: int) -> pd.DataFrame:
    """Build a minimal OHLCV DataFrame with ``n`` rows.

    Index: UTC DatetimeIndex at 1-minute spacing from 2024-01-02 09:30.
    Columns: open, high, low, close (float), volume (int).
    """
    index = pd.date_range(
        start="2024-01-02 09:30:00",
        periods=n,
        freq="1min",
        tz="UTC",
    )
    return pd.DataFrame(
        {
            "open": [100.0 + i for i in range(n)],
            "high": [101.0 + i for i in range(n)],
            "low": [99.0 + i for i in range(n)],
            "close": [100.5 + i for i in range(n)],
            "volume": [1000 + i * 10 for i in range(n)],
        },
        index=index,
    )


def _stub_pool() -> MagicMock:
    """A pool whose ``connection()`` context manager yields a mock connection."""
    pool = MagicMock(name="stub_pool")
    pool.connection.return_value.__enter__.return_value = MagicMock(
        spec=psycopg.Connection
    )
    return pool


def _pool_where_symbol(exists: bool) -> MagicMock:
    """A pool whose connection answers ``symbol_exists`` with ``exists``."""
    pool = _stub_pool()
    conn = pool.connection.return_value.__enter__.return_value
    conn.execute.return_value.fetchone.return_value = (1,) if exists else None
    return pool


def _verdict(view_name: str, *, is_fresh: bool) -> FreshnessVerdict:
    return FreshnessVerdict(
        view_name=view_name,
        is_fresh=is_fresh,
        signals=() if is_fresh else (StalenessSignal.NOT_SCHEDULED,),
        lag=timedelta(0) if is_fresh else timedelta(days=4),
        threshold=timedelta(days=1),
        detail="test verdict",
    )


@contextlib.contextmanager
def _mocked_probe(*, is_fresh: bool) -> Iterator[MagicMock]:
    """Patch ``assert_cagg_fresh`` at the bars module's import site."""
    with patch(
        f"{_BARS_MODULE}.assert_cagg_fresh",
        side_effect=lambda _conn, view_name: _verdict(view_name, is_fresh=is_fresh),
    ) as probe:
        yield probe


def _no_print(
    _conn: object, _symbol: str, _granularity: Granularity, frame: pd.DataFrame
) -> pd.DataFrame:
    return without_closing_print(frame)


@pytest.fixture(autouse=True)
def periods() -> Iterator[MagicMock]:
    """The stub connection cannot answer the calendar read, so no intraday bar
    is marked a closing print (slice 193)."""
    with patch(f"{_BARS_MODULE}.with_closing_print", side_effect=_no_print) as mock:
        yield mock


@pytest.fixture
def test_app() -> FastAPI:
    """Build a fresh app with DB state mocked; lifespan is not entered.

    ``get_db_pool`` is overridden explicitly so no test depends on the sentinel
    pool MagicMock happening to resolve. The policy values the lifespan would
    normally resolve (186 D9) are set here for the same reason.
    """
    app = create_app()
    app.state.db_pool = MagicMock(name="sentinel_pool")
    app.state.minute_db = MagicMock(spec=TimescaleMinuteDataDB)
    app.state.daily_db = MagicMock(spec=TimescaleDailyDataDB)
    app.state.universe_edges = UniverseEdgeCache()
    app.state.max_bars_per_request = API_MAX_BARS_PER_REQUEST
    app.state.max_session_minutes = MAX_SESSION_MINUTES_PER_REQUEST
    app.state.statement_timeout = API_SERVING_SESSION.statement_timeout
    app.dependency_overrides[get_db_pool] = _stub_pool
    return app


def _applied(**overrides: Any) -> AppliedEquityBarParams:
    values: dict[str, Any] = {
        "granularity": Granularity.D1,
        "start": date(2024, 1, 2),
        "end": date(2024, 1, 4),
        "limit": None,
        "adjusted": True,
        "prints": PrintMode.ALL,
        "session": SessionMode.UTC,
        "format": "json",
    }
    return AppliedEquityBarParams(**(values | overrides))


def test_from_dataframe_count() -> None:
    df = without_closing_print(_make_ohlcv_df(3))
    result = BarsResponse.from_dataframe("SPY", df, applied=_applied(), is_stale=False)
    assert result.count == 3
    assert len(result.bars) == 3
    assert result.symbol == "SPY"
    assert result.granularity == "1d"
    assert result.is_stale is False


def test_from_dataframe_field_types() -> None:
    df = without_closing_print(_make_ohlcv_df(2))
    result = BarsResponse.from_dataframe("SPY", df, applied=_applied(), is_stale=True)
    bar = result.bars[0]
    assert isinstance(bar.volume, int)
    assert isinstance(bar.open, float)
    assert isinstance(bar.timestamp, datetime)
    assert bar.timestamp.tzinfo is not None
    assert bar.timestamp.tzinfo == UTC
    assert result.is_stale is True


# --- Route tests ---


def test_daily_bars_json(test_app: FastAPI) -> None:
    test_app.state.daily_db.get_daily_data.return_value = _make_ohlcv_df(3)
    client = TestClient(test_app)
    response = client.get(
        "/api/v1/bars/SPY?granularity=1d&start=2024-01-01&end=2024-01-03"
    )
    assert response.status_code == 200
    assert "application/json" in response.headers["content-type"]
    body = response.json()
    assert body["count"] == 3
    assert body["granularity"] == "1d"
    assert body["symbol"] == "SPY"
    bar = body["bars"][0]
    for field in ("open", "high", "low", "close", "volume"):
        assert field in bar


def test_minute_routing_and_datetime_conversion(test_app: FastAPI) -> None:
    test_app.state.minute_db.get_minute_data.return_value = _make_ohlcv_df(2)
    client = TestClient(test_app)
    response = client.get(
        "/api/v1/bars/SPY?granularity=1m&start=2024-01-01&end=2024-01-02"
    )
    assert response.status_code == 200
    assert test_app.state.minute_db.get_minute_data.called
    assert not test_app.state.daily_db.get_daily_data.called
    _args, kwargs = test_app.state.minute_db.get_minute_data.call_args
    start_time = kwargs.get("start_time") if "start_time" in kwargs else _args[1]
    assert start_time == datetime(2024, 1, 1, 0, 0, 0, tzinfo=UTC)


def test_minute_window_end_is_inclusive(test_app: FastAPI) -> None:
    """``end`` covers the whole day at minute grain, as it does at daily grain.

    Converting ``end`` to midnight made the bound effectively exclusive, so a
    Mon-Fri ``1m`` request silently returned Mon-Thu — 2,975 bars ending
    06-13 23:59 for a window ending 06-14 (measured on prod 2026-08-04). Nothing
    in the response marked the truncation, which is the failure mode D4 rejects
    post-query truncation to avoid.
    """
    test_app.state.minute_db.get_minute_data.return_value = _make_ohlcv_df(2)
    TestClient(test_app).get(
        "/api/v1/bars/SPY?granularity=1m&start=2024-06-10&end=2024-06-14"
    )
    args, kwargs = test_app.state.minute_db.get_minute_data.call_args
    end_time = kwargs.get("end_time") if "end_time" in kwargs else args[2]
    assert end_time == datetime(2024, 6, 14, 23, 59, 59, 999999, tzinfo=UTC)
    assert end_time.date() == date(2024, 6, 14)


def test_daily_window_end_is_passed_through_unconverted(test_app: FastAPI) -> None:
    """The daily path hands dates to a ``time <= %s`` predicate, which is
    already inclusive. Pinned so the two grains cannot drift apart again."""
    test_app.state.daily_db.get_daily_data.return_value = _make_ohlcv_df(2)
    TestClient(test_app).get(
        "/api/v1/bars/SPY?granularity=1d&start=2024-06-10&end=2024-06-14"
    )
    args, kwargs = test_app.state.daily_db.get_daily_data.call_args
    assert (kwargs.get("end") if "end" in kwargs else args[2]) == date(2024, 6, 14)


@pytest.mark.parametrize("granularity", ["1m", "5m", "15m", "1h", "4h"])
def test_single_day_minute_window_is_not_empty(
    test_app: FastAPI, granularity: str
) -> None:
    """``start == end`` is one whole day, not a zero-width instant.

    This returned ``count: 0`` at every minute grain before the fix — and after
    slice 186's D5 that surfaced as a plausible-looking empty ``200``.
    """
    test_app.state.minute_db.get_minute_data.return_value = _make_ohlcv_df(2)
    with _mocked_probe(is_fresh=True):
        response = _request(test_app, granularity, date(2024, 6, 10), date(2024, 6, 10))
    assert response.status_code == 200
    args, kwargs = test_app.state.minute_db.get_minute_data.call_args
    start_time = kwargs.get("start_time") if "start_time" in kwargs else args[1]
    end_time = kwargs.get("end_time") if "end_time" in kwargs else args[2]
    assert end_time - start_time >= timedelta(hours=23, minutes=59)


def test_msgpack_format(test_app: FastAPI) -> None:
    test_app.state.daily_db.get_daily_data.return_value = _make_ohlcv_df(2)
    client = TestClient(test_app)
    response = client.get(
        "/api/v1/bars/SPY?granularity=1d&start=2024-01-01&end=2024-01-03&format=msgpack"
    )
    assert response.status_code == 200
    assert response.headers["content-type"] == "application/x-msgpack"
    data = msgpack.unpackb(response.content, raw=False)
    assert data["count"] == 2


def test_unknown_symbol_returns_404(test_app: FastAPI) -> None:
    """Slice 186 D5 narrowed this: 404 now means the symbol is unknown, not
    "unknown symbol *or* empty window"."""
    test_app.state.daily_db.get_daily_data.return_value = pd.DataFrame()
    test_app.dependency_overrides[get_db_pool] = lambda: _pool_where_symbol(False)
    client = TestClient(test_app)
    response = client.get(
        "/api/v1/bars/ZZZZ?granularity=1d&start=2024-01-01&end=2024-01-03"
    )
    assert response.status_code == 404
    body = response.json()
    assert "error" in body
    assert "detail" not in body


def test_invalid_granularity_returns_422(test_app: FastAPI) -> None:
    client = TestClient(test_app)
    response = client.get(
        "/api/v1/bars/SPY?granularity=bad&start=2024-01-01&end=2024-01-03"
    )
    assert response.status_code == 422


def test_adjusted_false_forwarded(test_app: FastAPI) -> None:
    test_app.state.daily_db.get_daily_data.return_value = _make_ohlcv_df(1)
    client = TestClient(test_app)
    response = client.get(
        "/api/v1/bars/SPY?granularity=1d&start=2024-01-01&end=2024-01-03&adjusted=false"
    )
    assert response.status_code == 200
    _args, kwargs = test_app.state.daily_db.get_daily_data.call_args
    adjusted = kwargs.get("adjusted") if "adjusted" in kwargs else _args[4]
    assert adjusted is False


# --- Staleness (slice 185 D7) ---


class TestBarsStaleness:
    def test_cagg_granularity_fresh(self, test_app: FastAPI) -> None:
        test_app.state.minute_db.get_minute_data.return_value = _make_ohlcv_df(3)
        with _mocked_probe(is_fresh=True) as probe:
            response = TestClient(test_app).get(
                "/api/v1/bars/SPY?granularity=5m&start=2024-01-01&end=2024-01-03"
            )
        assert response.status_code == 200
        assert response.json()["is_stale"] is False
        probe.assert_called_once()
        assert probe.call_args.args[1] == GRANULARITY_SOURCE[Granularity.M5]

    def test_cagg_granularity_stale_still_returns_bars(self, test_app: FastAPI) -> None:
        """Report, don't refuse: a stale cagg is still a 200 with its rows."""
        test_app.state.minute_db.get_minute_data.return_value = _make_ohlcv_df(3)
        with _mocked_probe(is_fresh=False):
            response = TestClient(test_app).get(
                "/api/v1/bars/SPY?granularity=5m&start=2024-01-01&end=2024-01-03"
            )
        assert response.status_code == 200
        body = response.json()
        assert body["is_stale"] is True
        assert body["count"] == 3

    def test_daily_family_cagg_resolves_through_granularity_source(
        self, test_app: FastAPI
    ) -> None:
        test_app.state.daily_db.get_daily_data.return_value = _make_ohlcv_df(2)
        with _mocked_probe(is_fresh=True) as probe:
            response = TestClient(test_app).get(
                "/api/v1/bars/SPY?granularity=1mo&start=2024-01-01&end=2024-06-01"
            )
        assert response.status_code == 200
        assert probe.call_args.args[1] == GRANULARITY_SOURCE[Granularity.MO1]

    @pytest.mark.parametrize(
        ("granularity", "db_attr", "method"),
        [
            ("1m", "minute_db", "get_minute_data"),
            ("1d", "daily_db", "get_daily_data"),
        ],
    )
    def test_raw_granularities_are_never_probed(
        self, test_app: FastAPI, granularity: str, db_attr: str, method: str
    ) -> None:
        getattr(getattr(test_app.state, db_attr), method).return_value = _make_ohlcv_df(
            2
        )
        with _mocked_probe(is_fresh=False) as probe:
            response = TestClient(test_app).get(
                f"/api/v1/bars/SPY?granularity={granularity}"
                "&start=2024-01-01&end=2024-01-03"
            )
        assert response.status_code == 200
        assert response.json()["is_stale"] is False
        assert not probe.called

    def test_raw_granularity_checks_out_no_connection(self, test_app: FastAPI) -> None:
        """The pool is size 8; a request that never probes must not hold a slot.

        Regression guard: an earlier revision took ``Depends(get_db)`` on
        ``get_bars``, so every bars request held a pooled connection for its
        full duration even at ``1d``, where none is used. Eight concurrent bars
        requests then exhausted the pool and stalled ``/health`` (measured:
        0.010s → 4.03s).
        """
        test_app.state.daily_db.get_daily_data.return_value = _make_ohlcv_df(2)
        pool = _stub_pool()
        test_app.dependency_overrides[get_db_pool] = lambda: pool
        with _mocked_probe(is_fresh=True):
            response = TestClient(test_app).get(
                "/api/v1/bars/SPY?granularity=1d&start=2024-01-01&end=2024-01-03"
            )
        assert response.status_code == 200
        assert not pool.connection.called

    def test_cagg_granularity_checks_out_a_probe_and_a_calendar_connection(
        self, test_app: FastAPI
    ) -> None:
        test_app.state.minute_db.get_minute_data.return_value = _make_ohlcv_df(2)
        pool = _stub_pool()
        test_app.dependency_overrides[get_db_pool] = lambda: pool
        with _mocked_probe(is_fresh=True):
            response = TestClient(test_app).get(
                "/api/v1/bars/SPY?granularity=5m&start=2024-01-01&end=2024-01-03"
            )
        assert response.status_code == 200
        assert pool.connection.call_count == 2

    def test_msgpack_carries_is_stale(self, test_app: FastAPI) -> None:
        test_app.state.minute_db.get_minute_data.return_value = _make_ohlcv_df(2)
        with _mocked_probe(is_fresh=False):
            response = TestClient(test_app).get(
                "/api/v1/bars/SPY?granularity=5m"
                "&start=2024-01-01&end=2024-01-03&format=msgpack"
            )
        assert response.status_code == 200
        data = msgpack.unpackb(response.content, raw=False)
        assert data["is_stale"] is True


# --- Range admission cap (slice 186 D4) -------------------------------------


def _exploding_pool() -> MagicMock:
    """A pool that fails loudly if any connection is checked out."""
    pool = MagicMock(name="exploding_pool")
    pool.connection.side_effect = AssertionError(
        "a rejected request must not check out a connection"
    )
    return pool


def _span_for(granularity: Granularity, ceiling: int) -> int:
    """The maximum admissible inclusive span in days, computed as the route does."""
    per_day = BARS_PER_TRADING_DAY[granularity] * TRADING_DAYS_PER_CALENDAR_DAY
    return int(ceiling / per_day)


def _request(test_app: FastAPI, granularity: str, start: date, end: date) -> Any:
    return TestClient(test_app).get(
        f"/api/v1/bars/SPY?granularity={granularity}"
        f"&start={start.isoformat()}&end={end.isoformat()}"
    )


class TestRangeAdmission:
    def test_twenty_year_minute_request_is_rejected(self, test_app: FastAPI) -> None:
        response = _request(test_app, "1m", date(2004, 1, 1), date(2024, 1, 1))
        assert response.status_code == 422
        body = response.json()
        # The prose is unchanged (trading-ui parsed it before the fields), and
        # the fields beside it say the same numbers (issue #23).
        assert "75,000" in body["error"]
        assert "113 days" in body["error"]
        assert f"about {body['estimate']:,} 1m bars" in body["error"]
        assert {k: v for k, v in body.items() if k not in ("error", "estimate")} == {
            "reason": "row_ceiling",
            "limit": 75_000,
            "granularity": "1m",
            "max_span_days": 113,
        }

    def test_reversed_range_says_so(self, test_app: FastAPI) -> None:
        response = _request(test_app, "1m", date(2024, 1, 2), date(2024, 1, 1))
        assert response.status_code == 422
        body = response.json()
        assert body["reason"] == "range_reversed"
        assert set(body) == {"error", "reason"}

    def test_rejected_request_checks_out_no_connection(self, test_app: FastAPI) -> None:
        """The point of the decision, not a side effect: a request that cannot
        be served must cost one comparison, not a pooled connection and an
        executor thread."""
        pool = _exploding_pool()
        test_app.dependency_overrides[get_db_pool] = lambda: pool
        response = _request(test_app, "1m", date(2004, 1, 1), date(2024, 1, 1))
        assert response.status_code == 422
        assert not test_app.state.minute_db.get_minute_data.called
        assert not test_app.state.daily_db.get_daily_data.called

    @pytest.mark.parametrize(
        "granularity", [Granularity.M1, Granularity.M5, Granularity.M15]
    )
    def test_boundary_is_exact(
        self, test_app: FastAPI, granularity: Granularity
    ) -> None:
        """One day inside the limit is admitted; one day outside is rejected."""
        test_app.state.minute_db.get_minute_data.return_value = _make_ohlcv_df(1)
        max_days = _span_for(granularity, API_MAX_BARS_PER_REQUEST)
        start = date(2024, 1, 1)

        with _mocked_probe(is_fresh=True):
            inside = _request(
                test_app,
                granularity.value,
                start,
                start + timedelta(days=max_days - 1),
            )
            outside = _request(
                test_app, granularity.value, start, start + timedelta(days=max_days)
            )
        assert inside.status_code == 200
        assert outside.status_code == 422

    def test_daily_grain_is_never_capped(self, test_app: FastAPI) -> None:
        """At ``1d`` and coarser the cap is invisible — 20 years is ~5,000 bars."""
        test_app.state.daily_db.get_daily_data.return_value = _make_ohlcv_df(2)
        response = _request(test_app, "1d", date(2004, 1, 1), date(2024, 1, 1))
        assert response.status_code == 200

    def test_reversed_range_is_rejected(self, test_app: FastAPI) -> None:
        """Before 186 this returned an empty frame and a misleading 404."""
        pool = _exploding_pool()
        test_app.dependency_overrides[get_db_pool] = lambda: pool
        response = _request(test_app, "1d", date(2024, 3, 1), date(2024, 1, 1))
        assert response.status_code == 422
        error = response.json()["error"]
        assert "2024-03-01" in error
        assert "2024-01-01" in error
        assert not test_app.state.daily_db.get_daily_data.called

    def test_same_day_range_is_admitted(self, test_app: FastAPI) -> None:
        """start == end is one day, not zero — the window is inclusive."""
        test_app.state.minute_db.get_minute_data.return_value = _make_ohlcv_df(1)
        response = _request(test_app, "1m", date(2024, 6, 10), date(2024, 6, 10))
        assert response.status_code == 200

    def test_message_quotes_the_configured_ceiling(self, test_app: FastAPI) -> None:
        """An override must not produce a message contradicting the enforced
        limit — both the ceiling and the span are computed from the live value.
        """
        test_app.state.max_bars_per_request = 1_000
        response = _request(test_app, "1m", date(2024, 1, 1), date(2024, 3, 1))
        assert response.status_code == 422
        error = response.json()["error"]
        assert "1,000 bar limit" in error
        assert "75,000" not in error
        assert f"{_span_for(Granularity.M1, 1_000):,} days" in error

    def test_ceiling_comes_from_app_state_not_a_literal(
        self, test_app: FastAPI
    ) -> None:
        """A raised ceiling admits what the default rejects."""
        test_app.state.minute_db.get_minute_data.return_value = _make_ohlcv_df(1)
        window = (date(2024, 1, 1), date(2024, 12, 31))

        rejected = _request(test_app, "1m", *window)
        test_app.state.max_bars_per_request = 10_000_000
        admitted = _request(test_app, "1m", *window)

        assert rejected.status_code == 422
        assert admitted.status_code == 200


# --- Empty window vs unknown symbol (slice 186 D5) --------------------------


class TestEmptyWindowContract:
    def test_known_symbol_empty_window_is_a_200(self, test_app: FastAPI) -> None:
        """A weekend is not a typo. Before 186 both were a 404."""
        test_app.state.daily_db.get_daily_data.return_value = pd.DataFrame()
        test_app.dependency_overrides[get_db_pool] = lambda: _pool_where_symbol(True)
        response = _request(test_app, "1d", date(2024, 1, 6), date(2024, 1, 7))
        assert response.status_code == 200
        body = response.json()
        assert body["count"] == 0
        assert body["bars"] == []
        assert body["symbol"] == "SPY"

    def test_empty_response_still_carries_is_stale(self, test_app: FastAPI) -> None:
        """ "No bars *and* the cagg is stale" is exactly the case a client needs
        to tell apart from "no bars because the market was closed"."""
        test_app.state.minute_db.get_minute_data.return_value = pd.DataFrame()
        test_app.dependency_overrides[get_db_pool] = lambda: _pool_where_symbol(True)
        with _mocked_probe(is_fresh=False):
            response = _request(test_app, "5m", date(2024, 1, 6), date(2024, 1, 7))
        assert response.status_code == 200
        body = response.json()
        assert body["count"] == 0
        assert body["is_stale"] is True

    def test_from_dataframe_handles_an_empty_frame(self) -> None:
        """Proved rather than assumed: it iterates rows and touches no columns,
        so a frame with no columns at all is fine."""
        response = BarsResponse.from_dataframe(
            "SPY", pd.DataFrame(), applied=_applied(), is_stale=False
        )
        assert response.count == 0
        assert response.bars == []

    def test_unknown_symbol_empty_window_is_a_404(self, test_app: FastAPI) -> None:
        test_app.state.daily_db.get_daily_data.return_value = pd.DataFrame()
        test_app.dependency_overrides[get_db_pool] = lambda: _pool_where_symbol(False)
        response = TestClient(test_app).get(
            "/api/v1/bars/ZZZZ?granularity=1d&start=2024-01-01&end=2024-01-03"
        )
        assert response.status_code == 404
        assert set(response.json()) == {"error"}
        assert "ZZZZ" in response.json()["error"]

    def test_lookup_runs_only_on_the_empty_path(self, test_app: FastAPI) -> None:
        test_app.state.daily_db.get_daily_data.return_value = _make_ohlcv_df(3)
        pool = _pool_where_symbol(True)
        test_app.dependency_overrides[get_db_pool] = lambda: pool
        with patch(f"{_BARS_MODULE}.symbol_exists") as lookup:
            response = _request(test_app, "1d", date(2024, 1, 1), date(2024, 1, 3))
        assert response.status_code == 200
        assert not lookup.called

    @pytest.mark.parametrize(
        ("granularity", "expected_checkouts"),
        [
            (Granularity.M1, 1),
            (Granularity.D1, 0),
            (Granularity.M5, 2),
            (Granularity.M15, 2),
            (Granularity.H1, 2),
            (Granularity.H4, 2),
            (Granularity.W1, 1),
            (Granularity.MO1, 1),
            (Granularity.Q1, 1),
        ],
    )
    def test_non_empty_response_checkout_count_by_granularity(
        self, test_app: FastAPI, granularity: Granularity, expected_checkouts: int
    ) -> None:
        """Review F012, over all nine granularities.

        A cagg-served grain checks out one for the 185 freshness probe, which is
        correct and must not be asserted away. An intraday grain checks out one
        more for the calendar read of its periods (slice 193). The 186 D5 symbol
        lookup adds none to the hot path.
        """
        for db_attr in ("minute_db", "daily_db"):
            mock_db = getattr(test_app.state, db_attr)
            method = "get_minute_data" if db_attr == "minute_db" else "get_daily_data"
            getattr(mock_db, method).return_value = _make_ohlcv_df(2)

        pool = _pool_where_symbol(True)
        test_app.dependency_overrides[get_db_pool] = lambda: pool
        with _mocked_probe(is_fresh=True):
            response = _request(
                test_app, granularity.value, date(2024, 1, 1), date(2024, 1, 3)
            )
        assert response.status_code == 200
        assert pool.connection.call_count == expected_checkouts

    def test_empty_path_holds_at_most_one_connection(self, test_app: FastAPI) -> None:
        """The lookup's checkout is scoped to the query (185 D8a), released
        before serialization."""
        test_app.state.daily_db.get_daily_data.return_value = pd.DataFrame()
        pool = _pool_where_symbol(True)
        test_app.dependency_overrides[get_db_pool] = lambda: pool
        response = _request(test_app, "1d", date(2024, 1, 6), date(2024, 1, 7))
        assert response.status_code == 200
        assert pool.connection.call_count == 1

    def test_cancelled_lookup_is_a_504_not_a_verdict(self, test_app: FastAPI) -> None:
        """A failed lookup means the server does not know whether the symbol
        exists. Defaulting to either 200 or 404 would assert something false."""
        test_app.state.daily_db.get_daily_data.return_value = pd.DataFrame()
        test_app.dependency_overrides[get_db_pool] = lambda: _stub_pool()
        with patch(
            f"{_BARS_MODULE}.symbol_exists",
            side_effect=psycopg.errors.QueryCanceled("timeout"),
        ):
            response = TestClient(test_app, raise_server_exceptions=False).get(
                "/api/v1/bars/SPY?granularity=1d&start=2024-01-06&end=2024-01-07"
            )
        assert response.status_code == 504

    def test_failed_lookup_is_a_500_not_a_verdict(self, test_app: FastAPI) -> None:
        test_app.state.daily_db.get_daily_data.return_value = pd.DataFrame()
        test_app.dependency_overrides[get_db_pool] = lambda: _stub_pool()
        with patch(
            f"{_BARS_MODULE}.symbol_exists",
            side_effect=psycopg.OperationalError("connection lost"),
        ):
            response = TestClient(test_app, raise_server_exceptions=False).get(
                "/api/v1/bars/SPY?granularity=1d&start=2024-01-06&end=2024-01-07"
            )
        assert response.status_code == 500
        assert response.json() == {"error": "internal server error"}


class TestPrints:
    """``prints`` (slices 171, 173): eligible by default at every granularity,
    ``all`` at 1m only, passed through, echoed."""

    @pytest.mark.parametrize("granularity", ["1m", "5m"])
    def test_default_is_eligible_and_echoed(
        self, test_app: FastAPI, granularity: str
    ) -> None:
        test_app.state.minute_db.get_minute_data.return_value = _make_ohlcv_df(2)
        response = TestClient(test_app).get(
            f"/api/v1/bars/SPY?granularity={granularity}&start=2024-01-01"
            "&end=2024-01-02"
        )
        assert response.json()["prints"] == "eligible"
        kwargs = test_app.state.minute_db.get_minute_data.call_args.kwargs
        assert kwargs["prints"] is PrintMode.ELIGIBLE

    def test_default_at_daily_serves_eod_bars_as_eligible(
        self, test_app: FastAPI
    ) -> None:
        test_app.state.daily_db.get_daily_data.return_value = _make_ohlcv_df(2)
        response = TestClient(test_app).get(
            "/api/v1/bars/SPY?granularity=1d&start=2024-01-01&end=2024-01-02"
        )
        assert response.status_code == 200
        assert response.json()["prints"] == "eligible"

    def test_all_is_passed_through_at_1m(self, test_app: FastAPI) -> None:
        test_app.state.minute_db.get_minute_data.return_value = _make_ohlcv_df(2)
        response = TestClient(test_app).get(
            "/api/v1/bars/SPY?granularity=1m&start=2024-01-01&end=2024-01-02&prints=all"
        )
        assert response.json()["prints"] == "all"
        kwargs = test_app.state.minute_db.get_minute_data.call_args.kwargs
        assert kwargs["prints"] is PrintMode.ALL

    @pytest.mark.parametrize(
        "granularity", [g.value for g in Granularity if g is not Granularity.M1]
    )
    def test_all_above_1m_is_422_before_any_read(
        self, test_app: FastAPI, granularity: str
    ) -> None:
        response = TestClient(test_app).get(
            f"/api/v1/bars/SPY?granularity={granularity}&start=2024-01-01"
            "&end=2024-01-02&prints=all"
        )
        assert response.status_code == 422
        assert response.json()["error"] == PRINTS_ALL_1M_ONLY_MESSAGE
        assert not test_app.state.minute_db.get_minute_data.called
        assert not test_app.state.daily_db.get_daily_data.called


# --- applied (issue #77) ---


def test_applied_echoes_every_parameter_with_its_defaults(test_app: FastAPI) -> None:
    """The engine sends granularity/start/end only; the defaults it did not
    send come back with the values used."""
    test_app.state.daily_db.get_daily_data.return_value = _make_ohlcv_df(2)
    body = _request(test_app, "1d", date(2024, 1, 2), date(2024, 1, 3)).json()

    assert body["applied"] == {
        "granularity": "1d",
        "start": "2024-01-02",
        "end": "2024-01-03",
        "limit": None,
        "adjusted": True,
        "prints": "eligible",
        "session": "utc",
        "format": "json",
    }


def test_applied_keys_are_exactly_the_route_parameters(test_app: FastAPI) -> None:
    """A query parameter added to the route without an echo fails here, which
    is the detector the engine relies on (issue #77)."""
    operation = test_app.openapi()["paths"]["/api/v1/bars/{symbol}"]["get"]
    query = {p["name"] for p in operation["parameters"] if p["in"] == "query"}

    assert set(AppliedEquityBarParams.model_fields) == query


# --- limit: the N most recent bars (issue #13) ---

HELD = {CycleGranularity.DAILY: (date(2020, 1, 2), date(2024, 6, 14))}


def _days(start: date, end: date) -> pd.DataFrame:
    """One daily bar per calendar day in ``[start, end]``."""
    index = pd.date_range(start=start, end=end, freq="1D", tz="UTC")
    n = len(index)
    return pd.DataFrame(
        {
            "open": [100.0] * n,
            "high": [101.0] * n,
            "low": [99.0] * n,
            "close": [100.5] * n,
            "volume": [1_000] * n,
        },
        index=index,
    )


def _limit(test_app: FastAPI, query: str, held: Any = HELD) -> Any:
    with patch(f"{_BARS_MODULE}.available_ranges", return_value=held):
        return TestClient(test_app).get(f"/api/v1/bars/SPY?granularity=1d&{query}")


class TestLimit:
    def test_limit_returns_the_latest_bars_ending_at_the_held_edge(
        self, test_app: FastAPI
    ) -> None:
        test_app.state.daily_db.get_daily_data.side_effect = (
            lambda _s, start, end, *_a, **_k: _days(start, end)
        )
        body = _limit(test_app, "limit=5").json()

        assert body["count"] == 5
        assert body["bars"][-1]["timestamp"] == "2024-06-14T00:00:00Z"
        assert body["applied"]["limit"] == 5
        assert body["applied"]["end"] == "2024-06-14"
        assert test_app.state.daily_db.get_daily_data.call_count == 1

    def test_limit_with_end_counts_back_from_end(self, test_app: FastAPI) -> None:
        test_app.state.daily_db.get_daily_data.side_effect = (
            lambda _s, start, end, *_a, **_k: _days(start, end)
        )
        body = _limit(test_app, "limit=3&end=2024-03-01").json()

        assert [b["timestamp"][:10] for b in body["bars"]] == [
            "2024-02-28",
            "2024-02-29",
            "2024-03-01",
        ]

    def test_a_sparse_symbol_widens_until_its_first_bar_and_returns_all(
        self, test_app: FastAPI
    ) -> None:
        """Fewer than N held: every bar comes back, 200 not 404."""
        sparse = _days(date(2020, 1, 2), date(2020, 1, 4))
        test_app.state.daily_db.get_daily_data.side_effect = (
            lambda _s, start, end, *_a, **_k: sparse[
                (sparse.index.date >= start) & (sparse.index.date <= end)
            ]
        )
        response = _limit(test_app, "limit=10")

        assert response.status_code == 200
        assert response.json()["count"] == 3
        last_call = test_app.state.daily_db.get_daily_data.call_args
        assert last_call.args[1] == date(2020, 1, 2)  # widened to the first bar

    def test_limit_beside_start_is_422(self, test_app: FastAPI) -> None:
        response = _limit(test_app, "limit=5&start=2024-01-01")
        assert response.status_code == 422
        assert "omit start" in response.json()["error"]

    def test_no_window_and_no_limit_is_422(self, test_app: FastAPI) -> None:
        response = _limit(test_app, "end=2024-01-01")
        assert response.status_code == 422
        assert "unless limit is given" in response.json()["error"]

    def test_limit_over_the_ceiling_is_a_structured_422(
        self, test_app: FastAPI
    ) -> None:
        body = _limit(test_app, f"limit={API_MAX_BARS_PER_REQUEST + 1}").json()

        assert body["reason"] == "row_ceiling"
        assert body["limit"] == API_MAX_BARS_PER_REQUEST
        assert body["estimate"] == API_MAX_BARS_PER_REQUEST + 1
        assert not test_app.state.daily_db.get_daily_data.called

    def test_limit_for_an_unknown_symbol_is_404(self, test_app: FastAPI) -> None:
        test_app.dependency_overrides[get_db_pool] = lambda: _pool_where_symbol(False)
        response = _limit(test_app, "limit=5", held={})
        assert response.status_code == 404

    def test_limit_before_anything_held_is_an_empty_200(
        self, test_app: FastAPI
    ) -> None:
        test_app.dependency_overrides[get_db_pool] = lambda: _pool_where_symbol(True)
        response = _limit(test_app, "limit=5&end=2019-01-01")

        assert response.status_code == 200
        assert response.json()["count"] == 0
        assert not test_app.state.daily_db.get_daily_data.called


# --- closing_print, and a session bar's period_end (slice 193) ---


@pytest.mark.parametrize(
    ("error", "status"),
    [
        (psycopg.errors.QueryCanceled("statement timeout"), 504),
        (psycopg.OperationalError("server at 192.168.1.144"), 500),
        (MissingExtendedBoundsError("SPY: no extended close"), 500),
        (ValueError("SPY: expected one trading calendar, found []"), 500),
    ],
)
def test_a_failed_calendar_read_is_never_a_null_mark(
    test_app: FastAPI, periods: MagicMock, error: Exception, status: int
) -> None:
    test_app.state.minute_db.get_minute_data.return_value = _make_ohlcv_df(2)
    periods.side_effect = error
    client = TestClient(test_app, raise_server_exceptions=False)

    response = client.get(
        "/api/v1/bars/SPY?granularity=1m&start=2024-01-02&end=2024-01-02"
    )

    assert response.status_code == status
    if status == 500:
        assert response.json() == {"error": "internal server error"}


def test_a_limit_read_that_widens_reads_the_calendar_once(
    test_app: FastAPI, periods: MagicMock
) -> None:
    sparse = _days(date(2020, 1, 2), date(2020, 1, 4))
    test_app.state.minute_db.get_minute_data.side_effect = (
        lambda _s, start, end, *_a, **_k: sparse[
            (sparse.index >= start) & (sparse.index <= end)
        ]
    )
    held = {CycleGranularity.MINUTE: (date(2020, 1, 2), date(2024, 6, 14))}
    with (
        _mocked_probe(is_fresh=True),
        patch(f"{_BARS_MODULE}.available_ranges", return_value=held),
    ):
        response = TestClient(test_app).get("/api/v1/bars/SPY?granularity=1h&limit=10")

    assert response.json()["count"] == 3
    assert test_app.state.minute_db.get_minute_data.call_count > 1
    assert periods.call_count == 1


def test_an_empty_result_reads_no_calendar(
    test_app: FastAPI, periods: MagicMock
) -> None:
    test_app.state.minute_db.get_minute_data.return_value = pd.DataFrame()
    test_app.dependency_overrides[get_db_pool] = lambda: _pool_where_symbol(True)

    response = _request(test_app, "1m", date(2024, 1, 6), date(2024, 1, 7))

    assert response.json()["count"] == 0
    assert not periods.called


def test_a_session_read_serves_the_frames_period_end(
    test_app: FastAPI, periods: MagicMock
) -> None:
    frame = without_closing_print(_make_ohlcv_df(2))
    frame = frame.assign(
        period_end=frame.index + pd.Timedelta(hours=1),
        session_date=date(2024, 1, 2),
        phase="regular",
    )
    test_app.state.minute_db.get_session_bars.return_value = frame
    with patch(f"{_BARS_MODULE}.admit_session_request"):
        response = TestClient(test_app).get(
            "/api/v1/bars/SPY?granularity=1h&start=2024-01-02&end=2024-01-02"
            "&session=regular"
        )

    assert response.status_code == 200
    assert response.json()["bars"][0]["period_end"] == "2024-01-02T10:30:00Z"
    assert not periods.called


@pytest.mark.parametrize("fmt", ["json", "msgpack"])
def test_the_three_marks_reach_the_client(
    test_app: FastAPI, periods: MagicMock, fmt: str
) -> None:
    test_app.state.minute_db.get_minute_data.return_value = _make_ohlcv_df(3)
    periods.side_effect = lambda _conn, _symbol, _size, frame: frame.assign(
        closing_print=pd.Series([True, False, None], frame.index, dtype=object),
    )

    response = TestClient(test_app).get(
        f"/api/v1/bars/SPY?granularity=1m&start=2024-01-02&end=2024-01-02&format={fmt}"
    )

    body = (
        msgpack.unpackb(response.content, raw=False)
        if fmt == "msgpack"
        else response.json()
    )
    assert [b["closing_print"] for b in body["bars"]] == [True, False, None]
    assert body["stamp"] == "period_start"
    assert all("period_end" not in b and "period_start" not in b for b in body["bars"])
