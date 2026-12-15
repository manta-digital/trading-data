---
docType: notes
project: trading-data
dateCreated: 20261215
dateUpdated: 20261215
status: complete
---

# Email to EODHD support

**Subject:** US 1-minute bars: closing auction counted four extra times since mid-2023, and about 40% of volume missing since 2026-12-07

Hello,

I am a paying subscriber and have used your intraday API for US equities for seven months. Your 1-minute bars have two volume faults. Your daily bars are correct: they match Yahoo Finance and Polygon to the share. I am asking for an explanation, a fix, and a refund.

**1. The closing auction is counted four extra times (mid-2023 to 2026-12-04)**

For NYSE-listed stocks, the closing auction's volume appears again in three separate minutes at 16:10, 18:30 and 19:00 ET, each opening at the closing price, and once more inside the closing minute. For NYSE Arca ETFs the third repeat is at 20:00. All figures pulled from your API on 2026-12-15:

| Symbol, session | 16:10 | 18:30 | 19:00 | Minute sum | Your daily volume | Minute sum minus four copies |
|---|---|---|---|---|---|---|
| JPM 2026-12-01 | 1,329,015 | 1,329,038 | 1,328,997 | 11,051,922 | 5,735,172 | 5,735,834 |
| XOM 2026-12-01 | 2,549,935 | 2,549,822 | 2,549,821 | 23,660,420 | 13,456,500 | 13,461,020 |
| KO 2026-12-01 | 3,325,532 | 3,325,801 | 3,326,287 | 36,156,083 | 22,852,800 | 22,852,662 |
| IBM 2026-12-01 | 634,603 | 634,602 | 634,601 | 6,008,951 | 3,470,800 | 3,470,543 |

Your minute bars add up to 1.6 to 1.9 times the day's volume. Remove four copies of that block and they equal your daily volume to within 0.03%. These are the listing exchange's "market center official close" reports (CTA and UTP sale condition M), which carry the auction's size but do not add to consolidated volume. Your bars count them as trades.

The repeats are absent for JPM on 2023-06-01 and present on 2023-07-05 and on every later session I sampled, twelve dates through 2026-12-01 (for example 2023-08-01 and 2024-03-01: 1,415,132 and 1,374,939, each three times).

**2. About 40% of regular-session volume is missing since 2026-12-07**

Regular session only, 09:30 to 15:59 ET, your minute bars against Polygon's:

| Symbol | 2026-12-01 yours | 2026-12-01 Polygon | 2026-12-08 yours | 2026-12-08 Polygon | 12-08 ratio |
|---|---|---|---|---|---|
| JPM | 3,648,234 | 3,648,194 | 5,135,586 | 8,347,993 | 0.62 |
| XOM | 9,395,383 | 9,395,383 | 3,760,921 | 6,330,362 | 0.59 |
| SPY | 33,475,230 | 33,463,971 | 15,536,902 | 28,033,931 | 0.55 |
| IWM | 18,918,794 | 18,914,065 | 7,538,934 | 18,418,961 | 0.41 |

On 2026-12-01 the two agree to within 0.02%. On 2026-12-08 yours hold 41% to 71% of Polygon's across the eight symbols I checked. I re-pulled 2026-12-08 a week after the session with the same result. I found no announcement of a change.

**Reproduce (JPM, session 2026-12-01):**

```
/api/intraday/JPM.US?interval=1m&fmt=json&from=1796101200&to=1796187600
/api/eod/JPM.US?fmt=json&from=2026-12-01&to=2026-12-01
```

**My questions:**

1. What is the source of your US intraday data, and which trading venues does its volume cover?
2. Why are official-close reports counted as volume in your 1-minute bars, and what changed in mid-2023?
3. What changed on 2026-12-07, and is the lower volume intended?
4. Will you correct the history from mid-2023, and the sessions from 2026-12-07, and when?

**Refund.** Your intraday product is described as 1-minute OHLCV for US stocks including pre-market and after-hours trading. Minute volume overstated by 58% to 93% in every NYSE stock I sampled, for two and a half years, and then understated by about 40%, is not that. I am requesting a refund of my subscription fees for the period I have been subscribed.

I intend to publish these findings. I would like to include your response.

Erik Corkran
