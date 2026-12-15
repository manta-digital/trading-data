---
docType: notes
project: trading-data
dateCreated: 20261215
dateUpdated: 20261215
status: in_progress
---

# Email to EODHD support (draft; add the second-vendor comparison before sending)

**Subject:** US 1-minute bars double- and triple-count volume after the close since mid-2023 (examples and reproduction inside)

Hello,

I am a paying subscriber and have used your intraday API for US equities for seven months. Your 1-minute bars do not reconcile with your own end-of-day volume, and have not since mid-2023. Your daily volume matches Yahoo Finance; your minute bars do not. I am asking for an explanation, a fix, and a refund.

**1. The same block of shares is repeated after the close (mid-2023 to 2026-12-04)**

For NYSE-listed stocks, the same volume appears in three separate minutes at 16:10, 18:30 and 19:00 ET, each opening at the closing price. For NYSE Arca ETFs it appears at 16:10, 18:30 and 20:00. Examples, all pulled from your API on 2026-12-15:

| Symbol, session | 16:10 | 18:30 | 19:00 | Minute sum | Your daily volume | Ratio |
|---|---|---|---|---|---|---|
| JPM 2026-12-01 | 1,329,015 | 1,329,038 | 1,328,997 | 11,051,922 | 5,735,172 | 1.93 |
| XOM 2026-12-01 | 2,549,935 | 2,549,822 | 2,549,821 | 23,660,420 | 13,456,500 | 1.76 |
| KO 2026-12-01 | 3,325,532 | 3,325,801 | 3,326,287 | 36,156,083 | 22,852,800 | 1.58 |
| JPM 2024-03-01 | 1,374,939 | 1,374,939 | 1,374,939 | 11,813,162 | 6,311,800 | 1.87 |
| JPM 2023-08-01 | 1,415,132 | 1,415,132 | 1,415,132 | 12,516,749 | 6,853,900 | 1.83 |

The repeats are absent for JPM on 2023-06-01 and present on 2023-07-05 and on every later session I sampled, twelve dates through 2026-12-01. They look like the closing auction counted again from post-close reports that should not add to volume.

**2. Since 2026-12-07 the bars cover 24 hours and about half the volume**

On 2026-12-08, bars for SPY run from 00:00 to 24:00 ET where they used to run 04:00 to 20:00. Minute volume is 18,946,756 against your daily 33,818,600 (0.56). JPM is 5,548,346 against 9,983,217 (0.56). Regular-session volume from 09:30 to 16:00 fell from 0.61-0.88 of daily on 2026-12-01 to 0.38-0.51 on 2026-12-08 across eight symbols. I found no announcement of a change.

**Reproduce (JPM, session 2026-12-01):**

```
/api/intraday/JPM.US?interval=1m&fmt=json&from=1796101200&to=1796187600
/api/eod/JPM.US?fmt=json&from=2026-12-01&to=2026-12-01
```

**My questions:**

1. What is the source of your US intraday data, and which trading venues does its volume cover?
2. Do you apply trade sale conditions when building 1-minute bars? If so, why do closing-auction reports appear as volume three more times after the close?
3. What changed in mid-2023, and what changed on 2026-12-07?
4. Will you correct the history from mid-2023, and when?

**Refund.** Your intraday product is described as 1-minute OHLCV for US stocks including pre-market and after-hours trading. Minute volume that is overstated by 50-90% in every NYSE stock I sampled, for two and a half years, is not that. I am requesting a refund of my subscription fees for the period I have been subscribed.

I intend to publish these findings. I would like to include your response.

Erik Corkran
