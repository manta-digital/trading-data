"""Unit tests for mt data CLI commands."""

from __future__ import annotations

import json
import re
from datetime import date as dt_date
from unittest.mock import MagicMock, patch

import pytest
from typer.testing import CliRunner

from manta_trading.cli.app import app
from manta_trading.market.schema.migrations import DEFAULT_TRACK, TRACKS

runner = CliRunner()


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _settings(*, timescale_url: str | None = "postgresql://ts/db",
              market_url: str | None = "postgresql://mkt/db",
              maintenance_url: str | None = "postgresql://ts/db"):
    """Return a mock Settings with configurable URLs."""
    s = MagicMock()
    s.timescale_db_url = timescale_url
    s.market_db_url = market_url
    # Set explicitly: a bare MagicMock would auto-create a truthy attribute
    # here, so a DDL command's credential check would pass for the wrong
    # reason and a routing regression could slip through (913 D4).
    s.timescale_maintenance_url = maintenance_url
    return s


def _patch_app(settings):
    """Context manager that patches Settings and setup_logging for CLI tests."""
    import contextlib

    @contextlib.contextmanager
    def _cm():
        with patch("manta_trading.cli.app.Settings", return_value=settings), \
             patch("manta_trading.cli.app.setup_logging"):
            yield

    return _cm()


class TestDataHelp:
    """Verify help text and command discovery."""

    def test_data_help_shows_new_commands(self):
        result = runner.invoke(app, ["data", "--help"])
        assert result.exit_code == 0
        for cmd in ("get", "pull", "caggs"):
            assert cmd in result.output

    @pytest.mark.parametrize("cmd", ["minute", "refetch"])
    def test_deleted_commands_are_not_invocable(self, cmd):
        """These were removed as top-level subcommands (slice 152 consolidation).

        Checking help *text* for the bare word is too broad: legitimate
        commands (e.g. ``rechunk``) mention "minute_ohlcv" in their
        descriptions. Invoking the deleted name is the precise check.
        """
        result = runner.invoke(app, ["data", cmd, "--help"])
        assert result.exit_code != 0
        assert "No such command" in result.output

    def test_daily_is_a_group_and_no_longer_takes_a_symbol(self):
        """Slice 195 gave the name to a group; the old ``mt data daily SYMBOL``
        stays deleted."""
        result = runner.invoke(app, ["data", "daily", "AAPL"])
        assert result.exit_code != 0
        assert "No such command" in result.output


class TestMtHelpShowsData:
    """Verify top-level CLI shows data subcommand."""

    def test_mt_help_shows_data(self):
        result = runner.invoke(app, ["--help"])
        assert result.exit_code == 0
        assert "data" in result.output




# ---------------------------------------------------------------------------
# mt data migrate apply  (Tasks 5.6a-e)
# ---------------------------------------------------------------------------


def _mock_timescale_db(applied: list[str] | None = None, state: dict | None = None) -> MagicMock:
    db = MagicMock()
    db.apply_schema_migrations.return_value = applied or []
    db.list_migration_state.return_value = state or {"applied": [], "pending": []}
    return db


class TestMigrateApply:
    def test_migrate_apply_runs_timescale_track(self):
        ts_db = _mock_timescale_db(applied=["001_schema_migrations"])
        with _patch_app(_settings()):
            with patch("manta_trading.cli.commands.data._create_timescale_db", return_value=ts_db):
                result = runner.invoke(app, ["data", "migrate", "apply"])
        assert result.exit_code == 0
        # Default track is the minute track — the exact migration list.
        ts_db.apply_schema_migrations.assert_called_once_with(TRACKS[DEFAULT_TRACK])
        assert TRACKS[DEFAULT_TRACK] is TRACKS["minute"]

    def test_migrate_apply_track_kalshi(self):
        ts_db = _mock_timescale_db(applied=["kalshi_001_schema"])
        with _patch_app(_settings()):
            with patch("manta_trading.cli.commands.data._create_timescale_db", return_value=ts_db):
                result = runner.invoke(app, ["data", "migrate", "apply", "--track", "kalshi"])
        assert result.exit_code == 0
        ts_db.apply_schema_migrations.assert_called_once_with(TRACKS["kalshi"])

    def test_migrate_apply_invalid_track_lists_choices(self):
        ts_db = _mock_timescale_db()
        with _patch_app(_settings()):
            with patch("manta_trading.cli.commands.data._create_timescale_db", return_value=ts_db):
                result = runner.invoke(app, ["data", "migrate", "apply", "--track", "bogus"])
        assert result.exit_code != 0
        ts_db.apply_schema_migrations.assert_not_called()
        for name in TRACKS:
            assert name in result.output

    def test_migrate_apply_missing_url_exits_nonzero(self):
        """Applying migrations is DDL, so it demands the maintenance key.

        Updated for slice 913 D4: this path runs as the migration role and
        must not fall back to the application credential.
        """
        with _patch_app(_settings(timescale_url=None, maintenance_url=None)):
            result = runner.invoke(app, ["data", "migrate", "apply"])
        assert result.exit_code == 1
        assert "MT_TIMESCALE_MAINTENANCE_URL" in result.output

    def test_migrate_apply_json_output(self):
        ts_db = _mock_timescale_db(applied=["001_schema_migrations"])
        with _patch_app(_settings()):
            with patch("manta_trading.cli.commands.data._create_timescale_db", return_value=ts_db):
                result = runner.invoke(app, ["data", "migrate", "apply", "--json"])
        assert result.exit_code == 0
        data = json.loads(result.output)
        assert "applied" in data

    def test_help_shows_command(self):
        result = runner.invoke(app, ["data", "--help"])
        assert result.exit_code == 0
        assert "migrate" in result.output


# ---------------------------------------------------------------------------
# mt data migrate status
# ---------------------------------------------------------------------------


class TestMigrateStatus:
    def test_status_json_shape(self):
        ts_state = {"applied": [{"id": "001", "description": "x", "applied_at": "2026-01-01T00:00:00+00:00"}], "pending": []}
        ts_db = _mock_timescale_db(state=ts_state)
        with _patch_app(_settings()):
            with patch("manta_trading.cli.commands.data._create_timescale_db", return_value=ts_db):
                result = runner.invoke(app, ["data", "migrate", "status", "--json"])
        assert result.exit_code == 0
        data = json.loads(result.output)
        assert "applied" in data
        assert "pending" in data
        ts_db.list_migration_state.assert_called_once_with(TRACKS[DEFAULT_TRACK])

    def test_status_track_kalshi(self):
        ts_db = _mock_timescale_db()
        with _patch_app(_settings()):
            with patch("manta_trading.cli.commands.data._create_timescale_db", return_value=ts_db):
                result = runner.invoke(app, ["data", "migrate", "status", "--track", "kalshi", "--json"])
        assert result.exit_code == 0
        ts_db.list_migration_state.assert_called_once_with(TRACKS["kalshi"])

    def test_status_invalid_track_rejected(self):
        with _patch_app(_settings()):
            result = runner.invoke(app, ["data", "migrate", "status", "--track", "bogus"])
        assert result.exit_code != 0
        for name in TRACKS:
            assert name in result.output

    def test_status_missing_url_exits_nonzero(self):
        with _patch_app(_settings(timescale_url=None)):
            result = runner.invoke(app, ["data", "migrate", "status"])
        assert result.exit_code == 1

    def test_status_pending_shown(self):
        ts_state = {"applied": [], "pending": [{"id": "001_schema_migrations", "description": "Create table"}]}
        ts_db = _mock_timescale_db(state=ts_state)
        with _patch_app(_settings()):
            with patch("manta_trading.cli.commands.data._create_timescale_db", return_value=ts_db):
                result = runner.invoke(app, ["data", "migrate", "status", "--json"])
        assert result.exit_code == 0
        data = json.loads(result.output)
        assert len(data["pending"]) == 1
        assert data["pending"][0]["id"] == "001_schema_migrations"



# ---------------------------------------------------------------------------
# TestInstrumentsList
# ---------------------------------------------------------------------------

def _make_instrument(instrument_id=1, symbol="AAPL", canonical_id="AAPL.NASDAQ",
                     venue="NASDAQ", asset_class="equity", active=True):
    """Slice 141 dropped ``Instrument.active``; the parameter is ignored."""
    del active
    from manta_trading.data.base.instrument_registry import Instrument
    return Instrument(
        instrument_id=instrument_id,
        canonical_id=canonical_id,
        symbol=symbol,
        asset_class=asset_class,
        venue=venue,
    )


class TestInstrumentsList:
    """Tests for mt data instruments list."""

    def _run_list(self, settings, *extra_args):
        with _patch_app(settings), \
             patch(
                 "manta_trading.data.base.instrument_registry.ConnectionPool",
             ) as pool_cls:
            pool_mock = MagicMock()
            pool_cls.return_value = pool_mock
            cursor_mock = MagicMock()
            cursor_mock.fetchall.return_value = []
            cursor_mock.__enter__ = MagicMock(return_value=cursor_mock)
            cursor_mock.__exit__ = MagicMock(return_value=False)
            conn_mock = MagicMock()
            conn_mock.cursor.return_value = cursor_mock
            conn_mock.__enter__ = MagicMock(return_value=conn_mock)
            conn_mock.__exit__ = MagicMock(return_value=False)
            pool_mock.connection.return_value = conn_mock
            return runner.invoke(app, ["data", "instruments", "list", *extra_args])

    def test_default_output_shows_instruments(self):
        from manta_trading.data.base.instrument_registry import Instrument
        instruments = [
            _make_instrument(1, "AAPL", "AAPL.NASDAQ", "NASDAQ", "equity"),
            _make_instrument(2, "IBM", "IBM.NYSE", "NYSE", "equity"),
        ]
        with _patch_app(_settings()), \
             patch("manta_trading.cli.commands.data._create_instrument_registry") as mock_factory:
            registry_mock = MagicMock()
            registry_mock.list_instruments.return_value = instruments
            mock_factory.return_value = registry_mock

            result = runner.invoke(app, ["data", "instruments", "list"])

        assert result.exit_code == 0
        assert "AAPL" in result.output
        assert "IBM" in result.output

    def test_json_output_is_valid_json_array(self):
        instruments = [_make_instrument()]
        with _patch_app(_settings()), \
             patch("manta_trading.cli.commands.data._create_instrument_registry") as mock_factory:
            registry_mock = MagicMock()
            registry_mock.list_instruments.return_value = instruments
            mock_factory.return_value = registry_mock

            result = runner.invoke(app, ["data", "instruments", "list", "--json"])

        assert result.exit_code == 0
        data = json.loads(result.output)
        assert isinstance(data, list)
        assert data[0]["symbol"] == "AAPL"

    def test_venue_filter_passed_to_list_instruments(self):
        with _patch_app(_settings()), \
             patch("manta_trading.cli.commands.data._create_instrument_registry") as mock_factory:
            registry_mock = MagicMock()
            registry_mock.list_instruments.return_value = []
            mock_factory.return_value = registry_mock

            runner.invoke(app, ["data", "instruments", "list", "--venue", "NYSE"])

        registry_mock.list_instruments.assert_called_once_with(
            venue="NYSE", asset_class=None, active_only=True
        )

    def test_asset_class_filter_passed_to_list_instruments(self):
        with _patch_app(_settings()), \
             patch("manta_trading.cli.commands.data._create_instrument_registry") as mock_factory:
            registry_mock = MagicMock()
            registry_mock.list_instruments.return_value = []
            mock_factory.return_value = registry_mock

            runner.invoke(app, ["data", "instruments", "list", "--asset-class", "etf"])

        registry_mock.list_instruments.assert_called_once_with(
            venue=None, asset_class="etf", active_only=True
        )

    def test_missing_timescale_url_exits_with_error(self):
        result = runner.invoke(app, ["data", "instruments", "list"],
                               env={"MT_TIMESCALE_DB_URL": ""})
        # Missing URL causes exit code 1 or error message
        # We test via the helper path rather than env (settings is mocked)
        with _patch_app(_settings(timescale_url=None)):
            result = runner.invoke(app, ["data", "instruments", "list"])
        assert result.exit_code == 1
        assert "MT_TIMESCALE_DB_URL" in result.output


# ---------------------------------------------------------------------------
# TestInstrumentsSeed
# ---------------------------------------------------------------------------


# ---------------------------------------------------------------------------
# Calendar commands
# ---------------------------------------------------------------------------


class TestCalendarsList:
    """Tests for mt data calendars list."""

    def _mock_calendar_rows(self):
        return [
            {
                "calendar_id": "NYSE",
                "calendar_name": "New York Stock Exchange",
                "timezone": "America/New_York",
                "market_open_time": "09:30:00",
                "market_close_time": "16:00:00",
                "has_extended_hours": True,
                "extended_open_time": "04:00:00",
                "extended_close_time": "20:00:00",
                "holidays_seeded_through": dt_date(2026, 12, 31),
            },
            {
                "calendar_id": "NASDAQ",
                "calendar_name": "NASDAQ",
                "timezone": "America/New_York",
                "market_open_time": "09:30:00",
                "market_close_time": "16:00:00",
                "has_extended_hours": True,
                "extended_open_time": "04:00:00",
                "extended_close_time": "20:00:00",
                "holidays_seeded_through": dt_date(2026, 12, 31),
            },
        ]

    def _run(self, settings, *extra_args):
        with _patch_app(settings), \
             patch("psycopg.connect") as mock_connect:
            cursor_mock = MagicMock()
            cursor_mock.fetchall.return_value = self._mock_calendar_rows()
            cursor_mock.__enter__ = MagicMock(return_value=cursor_mock)
            cursor_mock.__exit__ = MagicMock(return_value=False)
            conn_mock = MagicMock()
            conn_mock.cursor.return_value = cursor_mock
            conn_mock.__enter__ = MagicMock(return_value=conn_mock)
            conn_mock.__exit__ = MagicMock(return_value=False)
            mock_connect.return_value = conn_mock
            return runner.invoke(app, ["data", "calendars", "list", *extra_args])

    def test_default_output_shows_calendars(self):
        result = self._run(_settings())
        assert result.exit_code == 0
        assert "NYSE" in result.output
        assert "NASDAQ" in result.output

    def test_json_output_is_valid(self):
        result = self._run(_settings(), "--json")
        assert result.exit_code == 0
        data = json.loads(result.output)
        assert isinstance(data, list)
        assert len(data) == 2
        assert data[0]["calendar_id"] == "NYSE"

    def test_json_output_carries_holiday_bound(self):
        result = self._run(_settings(), "--json")
        assert json.loads(result.output)[0]["holidays_seeded_through"] == "2026-12-31"

    def test_sql_selects_only_real_columns(self):
        """Every column the list query reads exists (migrations 004 and 057)."""
        from manta_trading.market.calendar_days import CALENDARS_LIST_SQL
        from manta_trading.market.schema.migrations.minute import MINUTE_MIGRATIONS

        ddl = " ".join(
            m["sql"]
            for m in MINUTE_MIGRATIONS
            if m["id"].startswith(("004_", "057_"))
        )
        column_def = r"^\s*([a-z_]+)\s+(?:VARCHAR|TIME|BOOLEAN|DATE)"
        real = set(re.findall(column_def, ddl, re.M))
        real |= set(re.findall(r"ADD COLUMN IF NOT EXISTS ([a-z_]+)", ddl))
        select_list = CALENDARS_LIST_SQL.split("SELECT", 1)[1].split("FROM", 1)[0]
        selected = {item.split()[0] for item in select_list.split(",")}
        assert selected <= real, selected - real

    def test_missing_timescale_url_exits_with_error(self):
        with _patch_app(_settings(timescale_url=None)):
            result = runner.invoke(app, ["data", "calendars", "list"])
        assert result.exit_code == 1
        assert "MT_TIMESCALE_DB_URL" in result.output


class TestCalendarsHolidays:
    """Tests for mt data calendars holidays."""

    def _mock_holidays(self):
        from datetime import time as time_cls
        from manta_trading.data.base.trading_calendar import Holiday, MarketStatus
        return [
            Holiday(
                holiday_date=dt_date(2025, 1, 1),
                holiday_name="New Year's Day",
                market_status=MarketStatus.CLOSED,
            ),
            Holiday(
                holiday_date=dt_date(2025, 11, 28),
                holiday_name="Day after Thanksgiving",
                market_status=MarketStatus.EARLY_CLOSE,
                early_close_time=time_cls(13, 0),
            ),
        ]

    def _patch_calendar(self):
        """Patch TradingCalendar so CLI creates a mock with get_holidays pre-wired."""
        mock_cal = MagicMock()
        mock_cal.get_holidays.return_value = self._mock_holidays()
        return patch(
            "manta_trading.data.base.trading_calendar.TradingCalendar",
            return_value=mock_cal,
        )

    def test_default_output_shows_holidays(self):
        with _patch_app(_settings()), self._patch_calendar():
            result = runner.invoke(
                app, ["data", "calendars", "holidays", "--calendar", "NYSE", "--year", "2025"]
            )
        assert result.exit_code == 0
        assert "New Year" in result.output

    def test_json_output_is_valid(self):
        with _patch_app(_settings()), self._patch_calendar():
            result = runner.invoke(
                app, ["data", "calendars", "holidays", "--calendar", "NYSE", "--year", "2025", "--json"]
            )
        assert result.exit_code == 0
        data = json.loads(result.output)
        assert isinstance(data, list)
        assert data[0]["name"] == "New Year's Day"

    def test_missing_timescale_url_exits_with_error(self):
        with _patch_app(_settings(timescale_url=None)):
            result = runner.invoke(
                app, ["data", "calendars", "holidays", "--calendar", "NYSE", "--year", "2025"]
            )
        assert result.exit_code == 1
        assert "MT_TIMESCALE_DB_URL" in result.output


class TestDataGetUnknownSymbol:
    """An adjusted read of a symbol with no instrument row is a clean error,
    not a traceback (174 code review F003)."""

    def test_adjusted_read_of_symbol_without_instrument_exits_cleanly(self) -> None:
        from manta_trading.data.base.symbol_calendar import UnknownSymbolError

        error = UnknownSymbolError("ZZZZ")
        with _patch_app(_settings()), patch(
            "manta_trading.market.timescale_minute_db.TimescaleMinuteDataDB"
        ) as db_class:
            db_class.return_value.get_minute_data.side_effect = error
            result = runner.invoke(app, ["data", "get", "ZZZZ", "1h"])
        assert result.exit_code == 1
        assert result.exception is None or isinstance(result.exception, SystemExit)
        assert "Symbol 'ZZZZ' not found" in result.output
