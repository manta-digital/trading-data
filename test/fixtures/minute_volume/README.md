---
docType: reference
project: trading-data
slice: minute-volume-reconciliation-a-daily-check-of-minute-volume-against-daily-volume-and-a-provider-scorecard
dateCreated: 20261224
dateUpdated: 20261224
---

# Minute volume fixtures (slice 178)

Cut on 2026-12-24 by the command below, which overwrites every file. `$RESTORE` is the
backup of 2026-12-13, from before the equity minute bars were deleted.

    uv run python scripts/cut_minute_volume_fixtures.py --db-url "$RESTORE" \
        --eodhd-dir /data/eodhd-final-pull/eod

The span of a session is the ET calendar day before 2026-12-07, and from then on the time
from the previous session's extended close to its own (design D1).

| File | Source | Why it exists |
|---|---|---|
| `market_2020-06-01.csv` | backup | An old session: the closing auction is absent, so minute volume is low |
| `market_2026-12-01.csv` | backup | A session with four extra copies of the closing auction |
| `market_2026-12-08.csv` | backup | A session with about 40% of volume missing |
| `market_2026-12-04.csv` | backup and EODHD copy of 2026-12-21 | **Constructed**, see below |
| `bars_JPM_*.csv`, `bars_IWM_*.csv` | backup | Every stored minute bar of the session's span, for the scorecard |
| `alpaca_TC_2026-12-08_page<n>.json` | Alpaca trades API, `feed=sip`, `limit=100` | Unmodified response bodies: overnight trades, conditions `M` and `Q`, two pages |

## Market files

One row per stock or ETF whose daily volume, in shares as traded that day, is at least
1,000,000. Columns:

- `symbol`
- `minute_volume`: sum of its minute bars over the span; empty when it has none
- `daily_volume`: the stored daily volume, before any split conversion
- `splits`: splits after the session, `ex_date:ratio_to/ratio_from` joined by `;`

`market_2026-12-04.csv` is constructed. Its `daily_volume` is the volume first stored and
its `minute_volume` is the final volume EODHD published later. It shows that a daily bar's
own revisions do not fail a session; it does not show that a real session passes. Its
`splits` are always empty, because both numbers are daily volumes on the same basis.

## Bars files

Columns `time` (UTC), `open`, `volume`, as stored.
