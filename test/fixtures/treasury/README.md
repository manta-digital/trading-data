---
docType: reference
project: trading-data
slice: replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon
dateCreated: 20261231
dateUpdated: 20261231
---

# Treasury yields (slice 195)

`https://home.treasury.gov/resource-center/data-chart-center/interest-rates/daily-treasury-rates.csv/{year}/all?type=daily_treasury_yield_curve`,
read 2026-12-31. One file holds one year, newest day first. Shortened by leaving whole days out;
`python scripts/cut_195_fixtures.py treasury` cuts them again.

| File | Days |
|---|---|
| `yields_2026.csv` | 2026-10-01 to 11-13 and 2026-01-02, the first session of the year. 10-12 (Columbus Day) and 11-11 (Veterans Day) are missing at the source: the bond market was closed, the stock market open. |
| `yields_2025.csv` | The last five days, 2025-12-24 to 12-31 |

The column `1.5 Month` is empty for days before 2025-02-18.
