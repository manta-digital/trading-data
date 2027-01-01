---
docType: reference
project: trading
dateCreated: 20261229
dateUpdated: 20261231
status: active
---

# Daily prices, splits and dividends: what was wrong and how they are kept right

For whoever uses the daily bars or adjusted prices, and for whoever changes the code that maintains them. Issues #107 and #109.

## In short

- In December 2026, about 11,000 splits and 295,000 dividends turned out to be missing or wrong here, and about 0.6% of the daily bars since 2016 were at the wrong price level.
- The cause was the source at that time. EODHD's "raw" prices are rebuilt from an adjusted series, and its split and dividend lists have gaps, duplicates and late entries.
- Since slice 195, daily stock bars come from Polygon, a whole session at a time. Each index comes from a source of its own: Polygon, Cboe or the US Treasury.
- Production was repaired on 2026-12-29. Prices as traded, from Alpaca and Polygon, decided every price correction since 2016.
- Each nightly pass now checks the recent bars of every symbol, and the whole history of 1,200 symbols, so each symbol gets a full check about once a month.
- **Before 2016 nothing independent exists to check against.** Treat older prices as less reliable.

## What the numbers mean

| Stored | Meaning |
|---|---|
| Daily open, high, low, close | As traded that day. |
| Daily volume | In **today's** shares: rescaled at every row of the splits table, spin-offs included. Polygon reports the shares of the day itself; the bar is multiplied by the later splits when it is stored, and stored bars whenever a split is added, changed or removed (`data/adjustment/split_store.py`). So adjusted price times volume is the money traded that day, before dividends. |
| Splits | Share splits, stock dividends, and the spin-offs EODHD lists as odd ratios (1066:1000). |
| Dividends | As paid on the ex-date, per share of that day. |
| Adjusted prices | Computed at read time from the three above. Never stored. |
| Minute bars and their volume | As traded, in that day's shares. |

One wrong row therefore reaches far: a missing 2:1 split makes every earlier adjusted price twice too high.

## What we found

### Splits (#107)

The nightly job fetched one day's splits. It never filled the history of a symbol added later, missed the one split in eight that EODHD posts late, and kept both rows when EODHD moved an ex-date. XLE and TQQQ had no splits at all; CVNA had one twice.

### Daily prices (#109)

27 million stored bars since 2016 were compared with Alpaca's raw daily bars, and those since December 2021 also with Polygon's.

| Since 2016, same company on both sides | Bars more than 10% off |
|---|---|
| Stored here | 160,000 |
| EODHD's own current history | 234,000 |

A closer look, which also recognises heavily split penny stocks, raised our number to 206,000. Downloading EODHD's history again would have made things worse. Typical cases:

| Symbol | Fault |
|---|---|
| CVNA | The 4 bars before the 5:1 split of 2026-05-08 were stored already divided by five. |
| RGR | Every price before 2025-10-24 stood at 37% of the real one. |
| WHLR | After a string of reverse splits, $2.36 was stored as $0.01 and the volume as 0. |
| LH | A spin-off lowered old "raw" prices. |
| IP | EODHD listed a 1.118 split that never showed in the price and raised old prices by it. |
| TECH | Right here, but $5,233 instead of $327 at EODHD. |

One fault was ours: the repair of 2026-12-21 copied EODHD's prices over good ones for IP and others.

### Volumes

A split has to rescale the whole volume history. The nightly pull rewrites 14 days only, so a split that arrived later left old volumes in old shares (MNST at half).

### Dividends

The same gap as splits: SPY, XLE, XLK, VUG and TQQQ each held 3 dividends, all since June 2026. About 1.6% of EODHD's amounts since 2016 are off by more than 30%, mostly by a split factor.

## What was repaired on 2026-12-29

| | Changed |
|---|---|
| Splits | 7,200 rows before, 18,178 after |
| Prices since 2016 | 239,000 bars of 1,858 symbols |
| Volumes since 2016 | 580,000 bars |
| Bars before 2016 | 1.19 million, multiplied by one factor per symbol so that they join up |
| Dividends | 350,000 rows before, 635,000 after |

Weekly, monthly and quarterly bars were rebuilt from the result.

**How it was checked.** Of the repaired symbols, 38 bars are still more than 10% off, where 163,000 were. For 1,000 random liquid symbols the adjusted close was compared with EODHD's on four days: within 5% for 96.6% of them in 2016, 97.5% in 2019, 98.9% in 2022 and 99.2% in 2025. The largest differences examined include cases where ours is right, such as a CBSH stock dividend that EODHD lacks.

**Undo.** Every changed row was saved first, on manta9000 in `/data/backup/`: `splits-before-107-*`, `splits-before-107b-*`, `daily-bars-before-107-*`, `dividends-before-109-*`.

## How it is kept right

Every night, in the daily pass (`mt data daemon run --daily`):

1. **Splits.** Compare EODHD's lists of the last 30 days with ours, and re-read the full history of 1,200 symbols. The daily prices decide: a split without a jump is refused or removed, and a real one that EODHD has lost stays.
2. **Dividends.** Re-read the full history of 1,200 symbols. A payout above 20% of the price must show as a drop. A row corrected from another source (`source` other than `eodhd`) is never overwritten.
3. **Daily pull.** One request to Polygon returns every stock's bar of a session. The pass reads the sessions it does not have yet and re-reads the last ones. A session is stored for all stocks before it counts as read, and a session Polygon refuses is asked for again every night. A stock absent from a session it should have traded in gets a gap marked `PROVIDER_HOLE`. Only the history of a stock that is new here still comes from EODHD.
   The indexes follow, each from the source `sources.yaml` names; an index without one has ended. Market breadth is counted from our own bars.
4. **Price check** against Alpaca's raw daily bars: the last 60 days of every symbol, and everything since 2016 for 1,200 symbols and those with a new split. Where the level is wrong, the traded price replaces ours; a volume that missed a split is rescaled.

After that, a daily database job refreshes the older weekly, monthly and quarterly bars that changed. A split or dividend that is announced but whose ex-date has not come changes no price.

Two safeguards keep a check from doing harm:

- **Same company.** Tickers are reused. Prices are replaced only if the days have the same shape on both sides, or a constant ratio.
- **No new jumps.** A change that would leave more unexplained overnight jumps in a symbol than before is dropped.

**Cost.** 2,400 EODHD calls a night for the two re-reads and 3,000 for the split lists, of 100,000 a day. A few calls to Polygon, whose free plan allows five a minute; `mt` commands and the nightly pass take turns on it. The price check takes about five minutes. It works on Alpaca's free plan.

**What tells us it stopped.** `mt data health` has the rows `stock bars`, `indexes`, `splits`, `dividends` and `daily prices`. The first fails when Polygon has not answered a session, or answered with under 90% of the bars of the day before. The second names every index that is more than one session late. Each of the others fails when a listed symbol has waited more than 45 days for its turn, or a new one more than 3 days for its first.

| What | Where |
|---|---|
| Whose turn it is | `data/adjustment/refresh_queue.py` |
| The session read from Polygon | `api/polygon.py`, `data/acquisition/daemon/market_days.py` |
| Which source an index has | `data/acquisition/index_bars/sources.yaml` |
| Reading the indexes, and breadth | `data/acquisition/index_bars/` |
| Volume in today's shares | `data/adjustment/split_store.py` |
| Splits, and the price evidence | `data/adjustment/split_refresh.py`, `split_evidence.py` |
| Dividends | `data/adjustment/dividend_refresh.py` |
| Which bars are wrong | `data/adjustment/price_level.py` |
| The nightly check | `data/adjustment/price_check.py`, `traded_bars.py` |
| Days without a bar, since 2016 | `scripts/check_195_daily_holes.py` |
| How many, how often | `constants.py`: `SPLIT_REFRESH_*`, `DIVIDEND_REFRESH_*`, `PRICE_CHECK_*`, `HEALTH_ROUND_*` |

## Which source for what

| Source | Used for | Weakness |
|---|---|---|
| EODHD | Splits, dividends, symbol list, the history of a new stock | Old "raw" prices are rebuilt, not recorded. Splits late, missing or false. |
| Alpaca | Judge of daily prices since 2016; minute bars | Nothing before 2016. Its split list has cancelled ones. Closing-auction trades missing on a few days. A day without a trade has a bar with volume 0. One ticker's history joins all companies that ever used it. |
| Polygon | Daily bars of all stocks; 238 indexes, and the currency rates for `DXY`; judge of minute bars every night; second judge for the repair, from a saved copy | The free plan reaches back two years and allows five calls a minute. |
| Cboe | 42 indexes: S&P sizes and sectors, the VIX family, `^TNX` | Only a close for 28 of them. |
| US Treasury | Nine yields, `US1M` to `US30Y` | A point on its yield curve, not the quote of a bond. EODHD had the current bill's yield, which is up to 0.15 points lower for `US1M`. |

### EODHD and Polygon compared (2026-12-30)

Stocks above a million shares a day. Volume more than 5% from the sum of Alpaca's trades:

| Session | EODHD | Polygon |
|---|---|---|
| 2026-12-29 | 6.55% | 0.90% |
| 2026-12-28 | 2.95% | 0.00% |
| 2026-12-24 | 0.08% | 0.00% |

- **EODHD revises for days.** Its volume for 2026-12-18 changed by more than 0.5% for 6.56% of the stocks between 12-21 and 12-30. Polygon's changed for none.
- **EODHD rounds prices below $1 to the cent.** Of 1,241 closes below $1, 117 were more than 0.5% off Polygon and Alpaca, which agreed; from $1 up it was 1 of 20,840. Bars stored before slice 195 have the same rounding. `scripts/cutover_195_prices.py` puts Polygon's prices in their place from 2021-12-22 on, where Alpaca agrees with Polygon: about 55,000 bars. Older ones stay rounded.

No single source is right everywhere. The rule is: **the price as traded decides**.

## What is still open

- **Minute bars** are checked every night since issue #1 (see `mt data health` in runbook 100): volume and regular-hours prices against Polygon's daily bars, extended-hours prices against the bid and ask. It finds errors and does not correct them.
- **Before 2016** there is no second source. Splits that old prices contradict are being removed over the first month, some 650, because those prices are already adjusted. That makes adjusted prices smooth; it does not make the stored prices as traded.
- **Missing days since 2016.** `scripts/check_195_daily_holes.py` lists the sessions with trades at Alpaca and no bar here, and `--fill` stores those of the same company (runbook 100, "Missing daily bars"). A line marked `no` may be another company and stays open. Before 2016 nothing shows a missing day.
- **321 symbols** (43,000 bars) were left alone, because correcting them would have added jumps. For half of them that is fewer than 20 bars. The list is below.
- **206,000 bars** more than 10% off belong to symbols where Alpaca seems to mean another company. They were not judged.
- **Spin-offs that EODHD does not list** are not found by the nightly pass. 62 such events were found in the repair (`source` = `traded-price`), 48 splits came from Alpaca's list (`alpaca`).
- **Minute volume** lacks some closing auctions on six days: 2023-06-30, 2025-08-29, 2025-09-05, 2025-09-11, 2026-08-20 and 2026-12-17. Alpaca has no trade for them. Where it has the exchange's official close report, the minute bars take the auction from it (#88). That mends 718 of 1,714 cases. The others, mostly NASDAQ stocks, have neither and stay short: 4% to 6% of liquid symbols on 2023-06-30, 2025-09-05 and 2026-08-20.
- **Regular-hours minute bars** can still pass the day's official high or low. In random whole-market samples of 2026-12-30, 8% to 14% of symbols do so by more than 0.5% on a day, and 2% to 4% by more than 2%, nearly all of them thinly traded; before off-exchange odd lots were held against the exchanges' prices (#114) it was 13% to 22% and 3% to 8%. The rest are mostly odd lots, which official highs and lows leave out. A daily high or low can be the odd one too: on 2026-12-14 off-exchange derivative trades set those of CSCO, GILD and PEP.
- **Minute prices outside regular hours** can still be false: in the sample of #114, about 1 bar in 600 has a price more than 0.5% outside the bid and ask (1 in 140 before the fix), and 1 in 3,000 one more than 2% outside (1 in 300 before). Off-exchange trades are held against the exchanges' prices, but an exchange's own odd price is not checked. Overnight minutes are not checked at all.

<details>
<summary>The 321 symbols left alone</summary>

AAN ACBAW ACDCW ADBT ADRA-WS ADTX ADXSW AGA AGRX AIM ALFUW ALPAW ALPS ALTM ALTS ALUR ALUS-WS AMAOW AMODW AMTD ANGHW AQB ARTLW ASPL-U ATCH AULT BBLGW BDRX BEMO BGXX BH BHACR BHVN BRLSW BRSHW BSAQ-WS BSLK BTCT BTEC BTMWW BTU BTX BUJAR BURU CARM CART CDTTW CEI CENN CERE CHEKW CIVI CLIRW CNSP COW CPLP CR CSAN CSTA-WS CTEX CTRA CTV CUDA DEVS DFSC DHAI DIT DKDCW DM DSAQ-WS DSYWW DTSTW DUST DXF DXLG DXYN EBR EBR-B ELON EMFM EMLB ENFY EQHA-WS ETSS-WS EV EVO EXT FACTW FBIO FBYDW FCRS-WS FEED FEU FI FLME-WS FOXXW FPAC-WS FRGT FST-U FTFT FTRA-WS FUD FXHO GAPA-WS GATEW GAZ GB GBBKW GBRGW GETY GHLD GIBO GIK-U GLDX GLTA-U GORO GPMT GRAF-WS GRN GSAH-WS GVP HEWG HIND HORIW HPCO HSCSW HSPX IBTA IGLD INAQU INAQW INVZW IRET ISF-CL ISPOW ITAQW IVDAW IVR IWIN JAGX JEWL JJA JJG JJM JJN JJU JKL JNUG JO KNW KRBP KVACW KWMWW KXIN LAC LDDR LFBE LGC-U LGC-WS LGVW-WS LIAC LIAE LIAF LIAG LIAJ LIAM LIAQ LIAU LIAV LIAW LINE LINK LION LIPO LOTWW LTCH LTRY MBAVW MCACW MCOM MDXG MEHA MGAM MINM MITAW MNTN MODV MOSC-U MSGE MSPRZ MTNB MTNE-WS MULN MWR-CL MZYX-WS NAKAW NATL NCPLW NESR NFH-WS NINE NMHIW NOTE NOVVW NPF NSH-U NTEST-V NTRP NUGT NUKKW NUWE NVVE NXPLW NXXT OBE OIL OMCC OMH OPA-WS OSRH OSRHW PARA PDYNW PGD PGM PHGE-U PMTS PMVC-WS PRPH PSIX PTIX PULM PWM QLEP-WS QPT QQQH QRTEA QRTEB QVCGP RAYS RDACR RDUS REE REED RELIW RHS RKTA-WS RNEW ROCLW RSCO RSLS RVSNW SAFX SBET SBXE-WS SCCC SDST SES SFTW-WS SGRP SHLL-WS SINT SITC SLNG SMCI SMDY SMLR SMX SOLOW SPGC SPRB SRAX SRTM SSLY STR STRE-WS STXS SVRN SXTPW SYT SYUS TALKW TBRG TCRX TLN TNONW TNXP TONT-WS TOPS TRNE-WS TRVN TUP TWLVW TWND-U TYGO UAVS UOKA USAT UTI VACI-WS VERO VII-WS VINC VSEEW VSTEW VTGN WCN WGSWW WHLR WLDSW WORX WW XAGE XTIA YCY-WS YOUL ZAZZT ZBZX ZNB ZOOZW ZWZZT

</details>
