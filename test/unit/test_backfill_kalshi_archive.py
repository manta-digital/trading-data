"""The archive cursor that ``scripts/backfill_kalshi_archive.py`` builds."""

from __future__ import annotations

import base64
import sys
from datetime import UTC, datetime
from pathlib import Path
from types import SimpleNamespace

import pytest

sys.path.insert(0, str(Path(__file__).parents[2] / "scripts"))

from backfill_kalshi_archive import check_cursor, cursor_before  # noqa: E402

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
