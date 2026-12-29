---
docType: reference
project: trading-data
slice: minute-bars-from-alpaca-trades-every-session-from-2026-12-07-forward-then-back-to-mid-2023
dateCreated: 20261226
dateUpdated: 20261229
---

# Alpaca many-symbol trade answers (slice 180)

Response bodies of `GET /v2/stocks/trades` with `feed=sip`, as Alpaca sent them on
2026-12-26 (`missing_closing_auction.json`: 2026-12-29). They are short because of the span and
the page limit; nothing was edited. Every file is of the session 2026-12-08, except that one. This command cuts all of them, and overwrites them:

    uv run python scripts/cut_minute_volume_fixtures.py --many-symbols

It needs both Alpaca settings of `.env`. No request header is stored.

| File | Symbols | Span (UTC) | Why it exists |
|---|---|---|---|
| `batch_page<n>.json` | `SIF`, `TC`, `UG`, `UUU` | 15:00 to 16:05, `limit=100` | Two pages; `SIF` crosses the page boundary, `UUU` has no trades |
| `minute_official_close_only.json` | `ACU` | minute 23:30 | Only official close reports (`M` and `9`) |
| `minute_canceled_trade.json` | `MKL` | minute 20:42 | One trade with the update flag `canceled`, at 1906.18 |
| `missing_closing_auction.json` | `IDT` | 2026-12-17, 20:59 to 21:10:01 | The closing auction's trade is absent; only the exchange's report (`M`) at 21:10 has it (issue #88) |
| `malformed_ticker.json` | `AAPL`, `BAD123X`, `MSFT` | as the batch | The body of an HTTP 400 |
| `rate_limit_headers.json` | | | The `x-ratelimit-*` headers of the batch's last page |

Whole minutes of `SIF` inside the batch:

| Minute | Holds |
|---|---|
| 15:06 | One round lot at 17.49 and an average-price trade (`B`) at 17.5587, outside its range |
| 15:32 | One average-price trade and nothing else |
| 16:02 | One round lot at 17.29 and an average-price trade at 17.3181 |

Many other minutes of `SIF` hold odd lots only, 15:01 among them. The day has no trade with the
flag `corrected`; tests build that one from a real trade.
