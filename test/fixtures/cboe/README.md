---
docType: reference
project: trading-data
slice: replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon
dateCreated: 20261231
dateUpdated: 20261231
---

# Cboe index files (slice 195)

`https://cdn.cboe.com/api/global/us_indices/daily_prices/{code}_History.csv` answers 307 and
leads to the file on another host. Read 2026-12-31; each is the real header and the last 30
lines, 2026-11-18 or earlier to 2026-12-30. `python scripts/cut_195_fixtures.py cboe` cuts them
again, with the lines of that day.

| File | Form |
|---|---|
| `VIX_History.csv` | Open, high, low, close |
| `SPX_History.csv` | Only the close, in a column named like the code. Our `GSPC`. |
| `DJX_History.csv` | The same. A hundredth of the Dow Jones, our `DJI`, with two decimals: whole points only. |
| `TNX_History.csv` | The same. Ten times the ten-year yield: 50.56 is 5.056%. |

A code Cboe does not have is answered 403.
