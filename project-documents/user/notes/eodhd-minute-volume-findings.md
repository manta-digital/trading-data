---
docType: notes
project: trading-data
dateCreated: 20261215
dateUpdated: 20261215
status: complete
---

# EODHD's US 1-minute bars: four extra copies of the closing auction since mid-2023, and about 40% of volume missing since 2026-12-07

I pulled US equity minute bars from EODHD's intraday API for seven months and built on them. On 2026-12-15 I compared them with EODHD's own end-of-day volume, with Yahoo Finance, and with minute bars from a second vendor (Polygon, now Massive). The minute bars are wrong in two different ways, depending on the date. Every EODHD figure below was pulled on 2026-12-15 and can be reproduced with the two calls at the end.

## Summary

- **Mid-2023 to 2026-12-04:** every day, the closing auction's volume is counted four extra times: once more inside the closing minute, and again at 16:10, 18:30 and 19:00 ET (20:00 for NYSE Arca ETFs). For NYSE-listed stocks the minute bars add up to 1.6 to 1.9 times the day's volume. Remove the four copies and the minute bars equal the daily volume to within 0.03%.
- **From 2026-12-07:** regular-session minute volume is 41% to 71% of what a second vendor reports for the same stocks and minutes. The week before, the two vendors agreed to within 0.02%.
- The daily volume below is settled: for the stocks and days used here, EODHD's end-of-day volume matches Yahoo Finance and Polygon to the share. **Corrected 2026-12-30:** this note used to say that the daily bars are fine. They are not in general. EODHD revises volume for days after the session, rounds prices below $1 to the cent, and its older "raw" prices are often not the traded ones around splits. The measurements are in [daily-price-quality.md](../reference/daily-price-quality.md).

## 1. Four extra copies of the closing auction (mid-2023 to 2026-12-04)

Each row is one symbol on 2026-12-01. "Minute sum" is the total volume of every 1-minute bar EODHD returns for the day (04:00 to 20:00 ET). "Daily" is the volume of EODHD's end-of-day bar, which Yahoo Finance and Polygon both confirm.

| Symbol | Listing | Minute sum | Daily | Ratio |
|---|---|---|---|---|
| JPM | NYSE | 11,051,922 | 5,735,172 | 1.93 |
| XOM | NYSE | 23,660,420 | 13,456,500 | 1.76 |
| IBM | NYSE | 6,008,951 | 3,470,800 | 1.73 |
| KO | NYSE | 36,156,083 | 22,852,800 | 1.58 |
| AAPL | NASDAQ | 46,241,120 | 38,480,745 | 1.20 |
| IWM | NYSE Arca | 24,375,588 | 21,473,100 | 1.14 |
| SPY | NYSE Arca | 47,626,911 | 42,127,600 | 1.13 |
| MSFT | NASDAQ | 38,424,062 | 34,236,996 | 1.12 |

The excess sits after 16:00 ET. The same volume, to within a few hundred shares, appears in separate minutes hours apart, each opening at the closing price:

| Symbol | Minute (ET) | Volume | Open |
|---|---|---|---|
| JPM | 16:10 | 1,329,015 | 324.11 |
| JPM | 18:30 | 1,329,038 | 324.11 |
| JPM | 19:00 | 1,328,997 | 324.11 |
| XOM | 16:10 | 2,549,935 | 162.11 |
| XOM | 18:30 | 2,549,822 | 162.11 |
| XOM | 19:00 | 2,549,821 | 162.11 |
| KO | 16:10 | 3,325,532 | 93.98 |
| KO | 18:30 | 3,325,801 | 93.98 |
| KO | 19:00 | 3,326,287 | 93.98 |
| IBM | 16:10 | 634,603 | 246.54 |
| IBM | 18:30 | 634,602 | 246.54 |
| IBM | 19:00 | 634,601 | 246.54 |
| SPY | 16:10 | 1,391,445 | 739.05 |
| SPY | 18:30 | 1,378,520 | 739.05 |
| SPY | 20:00 | 1,374,832 | 739.05 |

For JPM those three minutes alone hold 3.99 million shares, 70% of the day's real volume.

### The cause: official-close reports counted as trades

After the closing auction, the listing exchange publishes "market center official close" reports. Under the consolidated tape's rules these carry the auction's size and price but do not add to volume. Polygon's published condition table says the same: its entry for "Market Center Official Close" (CTA and UTP code M) does not update consolidated volume, high, low, open or close.

EODHD's minute bars count them. The arithmetic shows it: take the minute sum, subtract the three blocks above, subtract one more block of the same size from the closing minute, and what is left is the daily volume.

| Symbol | Minute sum minus four copies | Daily volume | Difference |
|---|---|---|---|
| JPM | 5,735,834 | 5,735,172 | +0.01% |
| XOM | 13,461,020 | 13,456,500 | +0.03% |
| KO | 22,852,662 | 22,852,800 | -0.00% |
| IBM | 3,470,543 | 3,470,800 | -0.01% |

Polygon's minute bars for the same stocks and day have no bar of that size at 16:10, 18:30 or 19:00.

### How long it has been there

JPM, one session per date. The three equal blocks first appear between 2023-06-01 and 2023-07-05 and are in every later session I sampled.

| Session | Minute sum / daily | 16:10 | 18:30 | 19:00 |
|---|---|---|---|---|
| 2010-06-01 | 0.93 | no repeat | | |
| 2015-06-01 | 0.92 | no repeat | | |
| 2020-06-01 | 0.96 | no repeat | | |
| 2023-06-01 | 0.78 | no repeat | | |
| 2023-07-05 | 1.52 | 1,175,067 | 1,152,107 | 1,152,044 |
| 2023-08-01 | 1.83 | 1,415,132 | 1,415,132 | 1,415,132 |
| 2023-11-01 | 1.75 | 1,767,292 | 1,767,295 | 1,767,291 |
| 2024-03-01 | 1.87 | 1,374,939 | 1,374,939 | 1,374,939 |
| 2024-09-03 | 1.70 | 1,559,244 | 1,559,144 | 1,559,164 |
| 2025-03-03 | 1.73 | 1,655,893 | 1,655,853 | 1,655,853 |
| 2025-06-03 | 1.66 | 1,162,549 | 1,162,549 | 1,162,547 |
| 2026-06-02 | 1.69 | 1,425,442 | 1,425,462 | 1,425,366 |
| 2026-12-01 | 1.93 | 1,329,015 | 1,329,038 | 1,328,997 |

XOM shows the same on 2025-06-03 (3,070,666 three times) and 2026-06-02, and not on 2010, 2015, 2020 or 2023-06-01. Before mid-2023 the minute bars add up to less than the daily volume (0.78 to 0.96 for JPM and XOM); on 2023-06-01 JPM's closing minute holds 171,522 shares, so the closing auction looks absent from the minute bars that day.

### What it distorts

Any volume figure built from minute bars at or after 16:00 ET: after-hours volume, hourly and 4-hour bars that span the close, post-market VWAP, relative-volume measures. The opening price of each repeated bar is the closing price, not a trade at that time. Regular-session bars before 16:00 are not affected: on 2026-12-01 EODHD's 09:30-15:59 volume equals Polygon's to within 0.02% for seven of the eight symbols.

## 2. About 40% of volume missing (from 2026-12-07)

Regular-session volume only (09:30 to 15:59 ET), EODHD against Polygon, same symbols, one week apart:

| Symbol | 2026-12-01 EODHD | 2026-12-01 Polygon | Ratio | 2026-12-08 EODHD | 2026-12-08 Polygon | Ratio |
|---|---|---|---|---|---|---|
| JPM | 3,648,234 | 3,648,194 | 1.000 | 5,135,586 | 8,347,993 | 0.615 |
| XOM | 9,395,383 | 9,395,383 | 1.000 | 3,760,921 | 6,330,362 | 0.594 |
| IBM | 2,312,618 | 2,312,224 | 1.000 | 4,681,614 | 7,951,179 | 0.589 |
| KO | 16,245,042 | 15,228,665 | 1.067 | 6,837,109 | 11,783,740 | 0.580 |
| SPY | 33,475,230 | 33,463,971 | 1.000 | 15,536,902 | 28,033,931 | 0.554 |
| IWM | 18,918,794 | 18,914,065 | 1.000 | 7,538,934 | 18,418,961 | 0.409 |
| AAPL | 23,654,141 | 23,650,554 | 1.000 | 16,777,156 | 24,319,767 | 0.690 |
| MSFT | 24,928,438 | 24,926,021 | 1.000 | 13,901,588 | 19,673,191 | 0.707 |

On 2026-12-01 the two vendors report the same regular-session volume. On 2026-12-08 EODHD reports 41% to 71% of Polygon's. I re-pulled 2026-12-08 from EODHD a week after the session with the same result, so this is not data that fills in later.

Two things that changed at the same time are not faults. Overnight trading began on some US markets that week, and both vendors now return bars outside 04:00 to 20:00 ET. And the three repeated blocks after the close are gone from EODHD's bars from 2026-12-07.

**What I think it is, and have not confirmed:** EODHD's intraday feed lost part of the market when overnight trading started. I found no announcement.

## What I have not established

- Why EODHD's volume dropped on 2026-12-07, and whether it is intended.
- The exact date the repeated post-close volume began. It is between 2023-06-01 and 2023-07-05 for JPM; I sampled one session per date, not every session.
- NASDAQ-listed stocks in detail. Their minute sum also exceeds the daily volume (AAPL 1.20, MSFT 1.12), with the excess inside the 16:00 minute, but I have not shown the four-copies arithmetic for them.
- A reference for after-hours volume. Polygon's minute bars leave the closing auction out entirely, so I compared only the regular session against them.

## Reproduce it

Two calls per symbol and day, with your own API token. The `from` and `to` values are midnight to midnight Eastern as Unix seconds.

Session 2026-12-01:

```
curl "https://eodhd.com/api/intraday/JPM.US?api_token=YOUR_TOKEN&fmt=json&interval=1m&from=1796101200&to=1796187600"
curl "https://eodhd.com/api/eod/JPM.US?api_token=YOUR_TOKEN&fmt=json&from=2026-12-01&to=2026-12-01"
```

Session 2026-12-08:

```
curl "https://eodhd.com/api/intraday/JPM.US?api_token=YOUR_TOKEN&fmt=json&interval=1m&from=1796706000&to=1796792400"
curl "https://eodhd.com/api/eod/JPM.US?api_token=YOUR_TOKEN&fmt=json&from=2026-12-08&to=2026-12-08"
```

Add up `volume` over the intraday rows and compare it with `volume` in the end-of-day row. For the first session, look at the rows at 16:10, 18:30 and 19:00 ET, then subtract four of them from the total.

## A check worth running on any provider

Before building on anyone's minute bars: for twenty symbols across NYSE, NASDAQ and ETFs, and a handful of days, add up the minute volume and divide by the daily volume. Look at the largest bars after the close, and compare the regular session with a second vendor. It takes an hour, and it would have shown both of these on the first day.
