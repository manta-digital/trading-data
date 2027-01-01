---
docType: reference
project: trading-data
slice: replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon
dateCreated: 20261231
dateUpdated: 20261231
---

# Polygon answers (slice 195)

Bodies as Polygon sent them, shortened by leaving whole records out. `queryCount` and
`resultsCount` still say what the whole answer held. No key and no request header is stored.
`scripts/cut_195_fixtures.py` cuts them and overwrites them:

| File | Source | Command | Why it exists |
|---|---|---|---|
| `stocks_2026-12-17.json`, `stocks_2026-12-18.json` | `/data/polygon-daily-snapshot`, the grouped daily answers of two consecutive sessions | `polygon-sessions` | 38 tickers each, with the eleven sector funds, share classes (`BRK.B`), preferred shares (`ABRpD`), prices below $1 (`AACG`, `ABAT`, `ABOS`, `ACXP`) and fractional volumes |
| `stocks_no_session.json` | `/v2/aggs/grouped/locale/us/market/stocks/2026-12-25`, read 2026-12-31 | `polygon-answers` | A holiday: status 200, no `results` |
| `stocks_refused.json` | The same for 2021-06-01, read 2026-12-31 | `polygon-answers` | The body of an HTTP 403 |
| `indexes_2026-12-17.json`, `indexes_2026-12-18.json` | `/v2/aggs/grouped/locale/us/market/indices/{date}`, read 2026-12-31 | `indexes` | 21 indexes, with `I:COMP` (our `IXIC`) and three whose closes differ from EODHD's (`NCI`, `NQEM`, `NQROBO`) |
| `currencies_2026-12-17.json`, `currencies_2026-12-18.json` | `/v2/aggs/grouped/locale/global/market/fx/{date}`, read 2026-12-31 | `indexes` | The six rates of the dollar index, and `USDEUR` and `USDGBP`, the other way round. A day ends at midnight UTC. |

`AHG` and `ALUB` are only in the first session, `BACC` and `BCTXZ` only in the second.
Every other ticker is in both.
