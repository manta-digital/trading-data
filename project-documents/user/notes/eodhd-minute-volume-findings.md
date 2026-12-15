---
docType: notes
project: trading-data
dateCreated: 20261215
dateUpdated: 20261215
status: complete
---

# EODHD's US 1-minute bars do not reconcile with EODHD's own daily volume

I pulled US equity minute bars from EODHD's intraday API for seven months and built on them. On 2026-12-15 I compared the minute bars with EODHD's own end-of-day volume for the same symbols and days. They do not agree, in two different ways, depending on the date. Every figure below comes from EODHD's API on 2026-12-15 and can be reproduced with the two calls at the end.

## Summary

- **Sessions from mid-2023 to early December 2026:** the same block of shares appears again and again after the close, at the closing price. For NYSE-listed stocks the minute bars add up to 1.6 to 1.9 times the daily volume.
- **Sessions from 2026-12-07:** the minute bars now run from midnight to midnight Eastern, and regular-session volume is about half of what it was relative to the daily bar. Minute volume for NYSE stocks and ETFs adds up to 0.41 to 0.56 of the daily volume.
- I found no announcement of a change, and EODHD's documentation does not say which venues its intraday volume covers.

## 1. Repeated volume after the close (session of 2026-12-01)

Each row is one symbol on 2026-12-01. "Minute sum" is the total volume of every 1-minute bar EODHD returns for the day (04:00 to 20:00 ET). "Daily" is the volume of EODHD's end-of-day bar.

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

The excess sits in a few minutes after 16:00 ET. The same volume, to within a few hundred shares, appears in separate minutes hours apart, each opening at the same price:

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

For JPM those three minutes alone hold 3.99 million shares, 70% of the day's reported volume, in after-hours minutes. The closing minute itself (16:00, or 16:02 for XOM) holds roughly two more of the same block.

The pattern is not one day. For JPM the minute sum was roughly 1.7 to 2.3 times the daily volume on every one of 18 sessions from 2026-11-10 to 2026-12-04. For SPY it was 1.07 to 1.30 on 17 of those 18 sessions. These two ranges use the daily volumes EODHD served when I fetched them; EODHD has since revised some daily figures by a few percent, so a fresh pull will differ slightly.

### How long it has been there

JPM, one session per date, pulled 2026-12-15. The three equal blocks at 16:10, 18:30 and 19:00 ET first appear between 2023-06-01 and 2023-07-05 and are in every later session I sampled.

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

**What I think it is, and have not confirmed:** the closing auction, reported again. Exchanges publish closing-price reports after the auction, and a consolidated feed marks them with sale conditions that mean "do not add to volume". Bars built without applying those conditions count the auction several times. EODHD's API does not expose trades or conditions, so I cannot check this directly.

**What it distorts:** any volume figure built from minute bars at or after 16:00 ET, which includes after-hours volume, hourly and 4-hour bars that span the close, post-market VWAP and any relative-volume measure. The opening price of each repeated bar is the closing price, not a trade at that time.

## 2. About half the volume, around the clock (sessions from 2026-12-07)

The same eight symbols one week later, 2026-12-08:

| Symbol | Bars returned | First and last bar (ET) | Minute sum | Daily | Ratio |
|---|---|---|---|---|---|
| JPM | 735 | 00:09 to 23:58 | 5,548,346 | 9,983,217 | 0.56 |
| SPY | 1,304 | 00:00 to 24:00 | 18,946,756 | 33,818,600 | 0.56 |
| IBM | 923 | 00:04 to 24:00 | 5,025,457 | 9,425,000 | 0.53 |
| XOM | 620 | 00:26 to 23:55 | 4,871,486 | 9,478,100 | 0.51 |
| KO | 1,080 | 00:05 to 24:00 | 7,757,970 | 15,499,900 | 0.50 |
| IWM | 757 | 00:05 to 23:57 | 8,131,022 | 19,950,490 | 0.41 |
| MSFT | 1,334 | 00:00 to 23:59 | 25,862,069 | 27,315,896 | 0.95 |
| AAPL | 1,282 | 00:00 to 23:57 | 39,523,300 | 38,083,153 | 1.04 |

Three things changed between the two dates:

- **Hours.** Bars used to span 04:00 to 20:00 ET. They now span the whole day, including 20:00 to 04:00.
- **Regular-session volume.** Counting only the bars from 09:30 to 15:59 ET, the minute volume was 0.61 to 0.88 of the daily volume on 12-01, and 0.38 to 0.51 on 12-08, for all eight symbols.
- **The repeats are gone** for the NYSE stocks and ETFs. The three equal blocks after the close no longer appear.

AAPL and MSFT look close to 1.0 only because a single minute carries the day: on 12-08 AAPL's 16:00 bar holds 19,798,625 shares, 52% of its daily volume, while its regular session holds 44%.

For SPY the ratio was 0.55 to 0.57 on each session from 2026-12-07 to 2026-12-11 (daily volumes as first fetched), and I re-pulled 2026-12-08 a week after the session with the same result, so this is not data that fills in later.

**What I think it is, and have not confirmed:** a change of source for the intraday endpoint, to one that covers part of the market and includes overnight trading. That is an inference from the hours and the volume. EODHD has not said so anywhere I could find.

## What I have not established

- The cause of either pattern. Both explanations above are inferences from the numbers.
- The consolidated tape itself. I did check the daily side against a second source: EODHD's daily volume matches Yahoo Finance's for all eight symbols on both dates (for example JPM 2026-12-01: EODHD 5,735,172, Yahoo 5,733,900), and over 1,494 sessions from 2021 the two agree to within 5% on all but a handful of days per symbol. So the daily bar is the one that agrees with an outside reference, and the minute bars are the ones that do not.
- The exact date the repeated post-close volume began. It is between 2023-06-01 and 2023-07-05 for JPM; I sampled one session per date, not every session.
- Whether prices in regular-session minutes are affected. Nothing here shows that they are.
- Whether the change on 2026-12-07 is intended or a fault that will be corrected.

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

Add up `volume` over the intraday rows and compare it with `volume` in the end-of-day row. For the first session, look at the rows at 16:10, 18:30 and 19:00 ET.

## A check worth running on any provider

Before building on anyone's minute bars: for twenty symbols across NYSE, NASDAQ and ETFs, and a handful of days, add up the minute volume and divide by the daily volume. Look at which hours the bars cover and at the largest bars after the close. It takes an hour, and it would have shown both of these on the first day.
