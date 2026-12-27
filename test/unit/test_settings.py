"""Tests for the Settings class (pydantic-settings env config)."""

from __future__ import annotations

from decimal import Decimal
from pathlib import Path

import pytest
from pydantic import ValidationError

from manta_trading.config import (
    ENV_FILE,
    REMOVED_SETTINGS,
    RemovedSettingError,
    Settings,
)
from manta_trading.config.databento_plans import DatabentoPlan
from manta_trading.constants import API_MAX_BARS_PER_REQUEST, API_SERVING_SESSION
from manta_trading.data.tick.constants import (
    TICK_ARCHIVE_DIR_ENV,
    TICK_SPEND_30D_CEILING_ENV,
    TICK_SPEND_CEILING_ENV,
)


class TestSettingsDefaults:
    """Verify default values when no env vars are set."""

    def test_log_level_default(self, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.delenv("MT_LOG_LEVEL", raising=False)
        s = Settings()
        assert s.log_level == "INFO"

    def test_log_format_default(self, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.delenv("MT_LOG_FORMAT", raising=False)
        s = Settings()
        assert s.log_format == "text"

    def test_api_keys_default_none(self, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.delenv("MT_DATABENTO_API_KEY", raising=False)
        monkeypatch.delenv("MT_EODHD_API_KEY", raising=False)
        s = Settings(_env_file=None)
        assert s.databento_api_key is None
        assert s.eodhd_api_key is None

    def test_alpaca_credentials_default_none(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.delenv("MT_ALPACA_API_KEY", raising=False)
        monkeypatch.delenv("MT_ALPACA_API_SECRET", raising=False)
        s = Settings(_env_file=None)
        assert s.alpaca_api_key is None
        assert s.alpaca_api_secret is None

    def test_db_url_default_none(self, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.delenv("MT_MARKET_DB_URL", raising=False)
        monkeypatch.delenv("MT_TIMESCALE_DB_URL", raising=False)
        s = Settings(_env_file=None)
        assert s.market_db_url is None
        assert s.timescale_db_url is None

    def test_tick_db_url_default_none(self, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.delenv("MT_TICK_DB_URL", raising=False)
        s = Settings(_env_file=None)
        assert s.tick_db_url is None

    def test_tick_maintenance_url_default_none(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.delenv("MT_TICK_MAINTENANCE_URL", raising=False)
        s = Settings(_env_file=None)
        assert s.tick_maintenance_url is None

    def test_corporate_actions_provider_default(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.delenv("MT_CORPORATE_ACTIONS_PROVIDER", raising=False)
        s = Settings(_env_file=None)
        assert s.corporate_actions_provider == "eodhd"

    def test_eodhd_daily_limit_default(self, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.delenv("MT_EODHD_DAILY_LIMIT", raising=False)
        s = Settings(_env_file=None)
        assert s.eodhd_daily_limit == 100_000


class TestSettingsEnvOverride:
    """Verify env var override with MT_ prefix."""

    def test_log_level_override(self, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.setenv("MT_LOG_LEVEL", "DEBUG")
        s = Settings()
        assert s.log_level == "DEBUG"

    def test_api_key_override(self, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.setenv("MT_EODHD_API_KEY", "test-key-123")
        s = Settings()
        assert s.eodhd_api_key == "test-key-123"

    def test_alpaca_credentials_override(self, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.setenv("MT_ALPACA_API_KEY", "alpaca-test-key")
        monkeypatch.setenv("MT_ALPACA_API_SECRET", "alpaca-test-secret")
        s = Settings(_env_file=None)
        assert s.alpaca_api_key == "alpaca-test-key"
        assert s.alpaca_api_secret == "alpaca-test-secret"

    def test_db_url_override(self, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.setenv("MT_MARKET_DB_URL", "postgresql://localhost/market")
        monkeypatch.setenv("MT_TIMESCALE_DB_URL", "postgresql://localhost/timescale")
        s = Settings()
        assert s.market_db_url == "postgresql://localhost/market"
        assert s.timescale_db_url == "postgresql://localhost/timescale"

    def test_tick_db_url_override(self, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.setenv("MT_TICK_DB_URL", "postgresql://localhost/tick")
        s = Settings()
        assert s.tick_db_url == "postgresql://localhost/tick"

    def test_tick_maintenance_url_override(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.setenv("MT_TICK_MAINTENANCE_URL", "postgresql://localhost/tickm")
        s = Settings()
        assert s.tick_maintenance_url == "postgresql://localhost/tickm"

    def test_eodhd_api_key_override(self, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.setenv("MT_EODHD_API_KEY", "eodhd-test-key")
        s = Settings()
        assert s.eodhd_api_key == "eodhd-test-key"

    def test_corporate_actions_provider_override(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.setenv("MT_CORPORATE_ACTIONS_PROVIDER", "eodhd")
        s = Settings()
        assert s.corporate_actions_provider == "eodhd"

    def test_eodhd_daily_limit_override(self, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.setenv("MT_EODHD_DAILY_LIMIT", "50000")
        s = Settings()
        assert s.eodhd_daily_limit == 50_000


class TestSettingsEnvFile:
    """Verify .env file loading."""

    def test_env_file_loading(self, tmp_path, monkeypatch: pytest.MonkeyPatch) -> None:
        env_file = tmp_path / ".env"
        env_file.write_text(
            "MT_LOG_LEVEL=WARNING\n"
            "MT_MARKET_DB_URL=postgresql://localhost/market\n"
            "MT_TIMESCALE_DB_URL=postgresql://localhost/timescale\n"
        )
        monkeypatch.delenv("MT_LOG_LEVEL", raising=False)
        monkeypatch.delenv("MT_MARKET_DB_URL", raising=False)
        monkeypatch.delenv("MT_TIMESCALE_DB_URL", raising=False)
        s = Settings(_env_file=str(env_file))
        assert s.log_level == "WARNING"
        assert s.market_db_url == "postgresql://localhost/market"
        assert s.timescale_db_url == "postgresql://localhost/timescale"


class TestSettingsExtraIgnore:
    """Verify extra="ignore" — unknown MT_ vars do not raise."""

    def test_unknown_env_var_ignored(self, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.setenv("MT_UNKNOWN_KEY", "whatever")
        s = Settings()
        assert not hasattr(s, "unknown_key")


class TestSettingsEnvFileConstant:
    """Verify the ENV_FILE constant is defined."""

    def test_env_file_constant(self) -> None:
        assert ENV_FILE == ".env"


class TestApiPolicySettings:
    """Slice 186 D9 — the two serving-API ceilings are operator-settable."""

    def test_defaults_come_from_constants(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.delenv("MT_API_MAX_BARS_PER_REQUEST", raising=False)
        monkeypatch.delenv("MT_API_STATEMENT_TIMEOUT", raising=False)
        s = Settings(_env_file=None)
        assert s.api_max_bars_per_request == API_MAX_BARS_PER_REQUEST
        assert s.api_max_bars_per_request == 75_000
        assert s.api_statement_timeout == API_SERVING_SESSION.statement_timeout

    def test_max_bars_override(self, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.setenv("MT_API_MAX_BARS_PER_REQUEST", "1000")
        assert Settings(_env_file=None).api_max_bars_per_request == 1000

    def test_statement_timeout_override(self, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.setenv("MT_API_STATEMENT_TIMEOUT", "5s")
        assert Settings(_env_file=None).api_statement_timeout == "5s"

    def test_non_integer_max_bars_fails_at_load(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        """The failure must be at Settings() construction — i.e. at server
        startup — not at the first request that reads the ceiling."""
        monkeypatch.setenv("MT_API_MAX_BARS_PER_REQUEST", "lots")
        with pytest.raises(ValidationError):
            Settings(_env_file=None)

    def test_non_positive_max_bars_fails_at_load(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        """A zero or negative ceiling would reject every request; catching it
        at load is the difference between a startup error and an outage."""
        monkeypatch.setenv("MT_API_MAX_BARS_PER_REQUEST", "0")
        with pytest.raises(ValidationError):
            Settings(_env_file=None)


class TestKalshiRequestsPerMinute:
    """Slice 262 Decision 13: optional rate-budget override."""

    def test_unset_is_none(self, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.delenv("MT_KALSHI_REQUESTS_PER_MINUTE", raising=False)
        s = Settings(_env_file=None)
        assert s.kalshi_requests_per_minute is None

    def test_env_override_loads_int(self, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.setenv("MT_KALSHI_REQUESTS_PER_MINUTE", "120")
        s = Settings(_env_file=None)
        assert s.kalshi_requests_per_minute == 120

    def test_zero_rejected(self, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.setenv("MT_KALSHI_REQUESTS_PER_MINUTE", "0")
        with pytest.raises(ValidationError):
            Settings(_env_file=None)


class TestTickSpendCeiling:
    """Slice 220 Technical Decision 5: optional, exact, positive when set."""

    def test_unset_is_none(self, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.delenv(TICK_SPEND_CEILING_ENV, raising=False)
        s = Settings(_env_file=None)
        assert s.tick_spend_ceiling_usd is None

    def test_loads_decimal(self, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.setenv(TICK_SPEND_CEILING_ENV, "12.50")
        s = Settings(_env_file=None)
        assert s.tick_spend_ceiling_usd == Decimal("12.50")
        assert isinstance(s.tick_spend_ceiling_usd, Decimal)

    @pytest.mark.parametrize("value", ["0", "-1"])
    def test_non_positive_rejected_naming_field(
        self, monkeypatch: pytest.MonkeyPatch, value: str
    ) -> None:
        monkeypatch.setenv(TICK_SPEND_CEILING_ENV, value)
        with pytest.raises(ValidationError, match="tick_spend_ceiling_usd"):
            Settings(_env_file=None)


class TestTickSpend30dCeiling:
    """Slice 223 (LLD 224 TD7): optional, exact, positive when set."""

    def test_unset_is_none(self, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.delenv(TICK_SPEND_30D_CEILING_ENV, raising=False)
        assert Settings(_env_file=None).tick_spend_30d_ceiling_usd is None

    def test_loads_decimal(self, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.setenv(TICK_SPEND_30D_CEILING_ENV, "0.50")
        value = Settings(_env_file=None).tick_spend_30d_ceiling_usd
        assert value == Decimal("0.50")
        assert isinstance(value, Decimal)

    @pytest.mark.parametrize("value", ["0", "-1"])
    def test_non_positive_rejected_naming_field(
        self, monkeypatch: pytest.MonkeyPatch, value: str
    ) -> None:
        monkeypatch.setenv(TICK_SPEND_30D_CEILING_ENV, value)
        with pytest.raises(ValidationError, match="tick_spend_30d_ceiling_usd"):
            Settings(_env_file=None)


class TestTickArchiveDir:
    """Slice 223 (LLD 224 TD11): a path, never created by loading settings."""

    def test_unset_is_none(self, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.delenv(TICK_ARCHIVE_DIR_ENV, raising=False)
        assert Settings(_env_file=None).tick_archive_dir is None

    def test_loads_path(self, monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
        missing = tmp_path / "tick-archive"
        monkeypatch.setenv(TICK_ARCHIVE_DIR_ENV, str(missing))
        assert Settings(_env_file=None).tick_archive_dir == missing
        assert not missing.exists()


class TestBackupRoots:
    """Slice 924 D5: a raw string; a bad value never stops Settings loading."""

    def test_unset_is_none(self, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.delenv("MT_BACKUP_ROOTS", raising=False)
        assert Settings(_env_file=None).backup_roots is None

    @pytest.mark.parametrize("value", ["/a,/b", "relative/path", " , "])
    def test_loads_raw(self, monkeypatch: pytest.MonkeyPatch, value: str) -> None:
        monkeypatch.setenv("MT_BACKUP_ROOTS", value)
        assert Settings(_env_file=None).backup_roots == value


class TestTickDatabentoPlan:
    """Slice 300 (D5): optional; absent means no subscription; unknown refused."""

    def test_unset_is_none(self, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.delenv("MT_TICK_DATABENTO_PLAN", raising=False)
        assert Settings(_env_file=None).tick_databento_plan is None

    def test_standard_loads_as_the_plan(self, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.setenv("MT_TICK_DATABENTO_PLAN", "standard")
        assert Settings(_env_file=None).tick_databento_plan is DatabentoPlan.STANDARD

    @pytest.mark.parametrize("value", ["platinum", ""])
    def test_an_unknown_plan_is_refused_naming_variable_and_allowed(
        self, monkeypatch: pytest.MonkeyPatch, value: str
    ) -> None:
        monkeypatch.setenv("MT_TICK_DATABENTO_PLAN", value)
        with pytest.raises(ValidationError) as info:
            Settings(_env_file=None)
        assert "MT_TICK_DATABENTO_PLAN" in str(info.value)
        assert "standard" in str(info.value)


REMOVED = ("MT_MINUTE_FIRING_DAYS", "MT_MINUTE_HISTORY_START", "MT_MINUTE_PROVIDER")


class TestRemovedSettings:
    """Slice 180: a setting that is gone raises instead of having no effect."""

    @pytest.fixture(autouse=True)
    def _none_set(self, monkeypatch: pytest.MonkeyPatch) -> None:
        for name in REMOVED:
            monkeypatch.delenv(name, raising=False)

    def test_the_table_names_them(self) -> None:
        assert set(REMOVED_SETTINGS) == set(REMOVED)

    @pytest.mark.parametrize("name", REMOVED)
    def test_one_in_the_environment(
        self, monkeypatch: pytest.MonkeyPatch, name: str
    ) -> None:
        monkeypatch.setenv(name, "")
        with pytest.raises(RemovedSettingError, match=f"{name} .*Delete"):
            Settings(_env_file=None)

    @pytest.mark.parametrize("name", REMOVED)
    def test_one_in_the_env_file(self, tmp_path: Path, name: str) -> None:
        env_file = tmp_path / "service.env"
        env_file.write_text(f"MT_LOG_LEVEL=INFO\n{name.lower()}=daily\n")
        with pytest.raises(RemovedSettingError, match=name.lower()):
            Settings(_env_file=env_file)

    def test_several_are_all_named(
        self, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
    ) -> None:
        monkeypatch.setenv(REMOVED[0], "Sat")
        env_file = tmp_path / "service.env"
        env_file.write_text(f"{REMOVED[1]}=2004-01-01\n")
        with pytest.raises(RemovedSettingError) as raised:
            Settings(_env_file=env_file)
        assert REMOVED[0] in str(raised.value) and REMOVED[1] in str(raised.value)

    def test_only_the_exact_name_counts(self, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.setenv("MT_MINUTE_PROVIDER_NOTE", "x")
        monkeypatch.setenv("OLD_MT_MINUTE_PROVIDER", "x")
        Settings(_env_file=None)
