"""The archive cursor that ``scripts/backfill_kalshi_archive.py`` builds."""

from __future__ import annotations

import base64
import sys
from datetime import UTC, datetime
from pathlib import Path
from types import SimpleNamespace

import pytest

sys.path.insert(0, str(Path(__file__).parents[2] / "scripts"))

from backfill_kalshi_archive import (  # noqa: E402
    check_cursor,
    cursor_before,
    production_settings,
)
from cutover_common import CutoverError  # noqa: E402

DAY = datetime(2025, 12, 31, tzinfo=UTC)


def test_cursor_has_kalshis_layout():
    """Kalshi's own cursor, read 2026-12-27, decodes to these same fields:
    ``0a 0c 08 <seconds> 10 <nanos> 12 1a <ticker>``."""
    cursor = cursor_before(DAY)
    raw = base64.urlsafe_b64decode(cursor + "=" * (-len(cursor) % 4))
    assert raw[:3] == b"\n\x06\x08"
    seconds = sum((b & 0x7F) << (7 * i) for i, b in enumerate(raw[3:8]))
    assert seconds == int(DAY.timestamp())
    assert raw[8:] == b"\x12\x01A"


class Source:
    def __init__(self, *created: datetime) -> None:
        self.markets = [SimpleNamespace(created_time=c) for c in created]

    async def get_historical_markets(self, **_: object) -> SimpleNamespace:
        return SimpleNamespace(markets=self.markets)


async def test_cursor_is_accepted_when_the_archive_starts_there():
    await check_cursor(Source(datetime(2025, 12, 30, 23, tzinfo=UTC)), "c", DAY)


@pytest.mark.parametrize(
    "created",
    [(), (datetime(2026, 11, 16, tzinfo=UTC),), (datetime(2024, 1, 1, tzinfo=UTC),)],
)
async def test_cursor_is_refused_when_it_was_not_understood(created):
    with pytest.raises(SystemExit):
        await check_cursor(Source(*created), "c", DAY)


PRODUCTION = """
# comment
export MT_TIMESCALE_DB_URL="postgresql://u:p@prod.example:5432/trading"
MT_KALSHI_TRADES_EXCLUDED_CATEGORIES=Crypto
"""


@pytest.fixture
def checkout(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """A checkout whose ``.env`` and shell name another database and rule."""
    (tmp_path / ".env").write_text(
        "MT_TIMESCALE_DB_URL=postgresql://u:p@dev.example/dev\n"
        "MT_KALSHI_COLLECTION_CATEGORIES=Sports\n"
    )
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("MT_TIMESCALE_DB_URL", "postgresql://u:p@dev.example/dev")
    monkeypatch.setenv("MT_KALSHI_TRADES_EXCLUDED_CATEGORIES", "Weather")


@pytest.mark.usefixtures("checkout")
def test_settings_come_from_the_production_file_alone():
    settings = production_settings(PRODUCTION)
    assert "prod.example" in str(settings.timescale_db_url)
    assert settings.kalshi_trades_excluded_categories == frozenset({"Crypto"})
    assert settings.kalshi_collection_categories == frozenset()


@pytest.mark.usefixtures("checkout")
def test_a_production_file_without_a_database_is_refused():
    with pytest.raises(CutoverError):
        production_settings("MT_KALSHI_API_KEY_ID=x")
