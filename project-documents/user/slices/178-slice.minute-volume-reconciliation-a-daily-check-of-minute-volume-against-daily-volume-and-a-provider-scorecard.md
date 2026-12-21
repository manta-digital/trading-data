---
docType: slice-design
slice: minute-volume-reconciliation-a-daily-check-of-minute-volume-against-daily-volume-and-a-provider-scorecard
project: trading-data
parent: user/architecture/140-slices.data-quality-operations.md
dependencies: []
interfaces:
- 179
- 180
dateCreated: 20261221
dateUpdated: 20261221
status: not_started
turns: 28
promptTokens: 1915833
cachedTokens: 1789251
cacheWriteTokens: 126538
completionTokens: 27256
durationSeconds: 2514.0
costUsd: 3.473578
usageRounds: 1
pricedRounds: 1
usageByModel:
  claude-fable-5-2:
    rounds: 1
    costUsd: 3.4735780999999997
    completionTokens: 27256
---

# Slice Design: minute-volume-reconciliation-a-daily-check-of-minute-volume-against-daily-volume-and-a-provider-scorecard

## Overview

For seven months nothing compared stored minute bars with an independent figure
([issue #93](https://github.com/manta-digital/trading-data/issues/93),
`user/notes/eodhd-minute-volume-findings.md`). Two provider faults went unseen: four
extra copies of the closing auction per day since mid-2023, and about 40% of volume
missing from 2026-12-07. Both show when a session's minute volume is divided by its
daily volume.

This slice adds that division in three places:

1. A row in `mt data health`, judged on every session the last minute firing collected,
   across all liquid symbols.
2. A command that runs the same judgement on any named session of any database
   (`mt data minute-volume`).
3. A scorecard (`mt provider scorecard`) that examines a fixed set of symbols and
   sessions from stored data or from a provider's fetch, and can compare
   regular-session volume between two sources.

## Value

- A provider fault of either measured kind fails `mt-health.service` the first time
  health runs after the session is collected, instead of being found by a consumer
  months later.
- Slice 179 has the proof it needs: the check run on restored history, session by
  session. Slice 180 has the scorecard to run on Polygon before any of its bars are
  stored.
- The "check worth running on any provider" at the end of the findings note becomes one
  command.

## Technical Scope

Included:

- The reconciliation rule (pure) and its measurement query.
- The `minute volume vs daily` row in `mt data health`.
- `mt data minute-volume --session D [--session D ...] [--provider P] [--db-url URL]`.
- `mt provider scorecard --source stored|eodhd|polygon [--against SOURCE] [--db-url URL]`.
- A read-only Polygon aggregates client: minute bars and the daily bar for one symbol
  and day. Nothing it returns is stored.
- A Polygon entry in the provider registry, and `MT_POLYGON_API_KEY` in `.env_sample`
  and `deploy/manta-trading.env.example`.
- Fixtures cut from the 2026-12-13 backup and from fresh EODHD and Polygon pulls, with
  the script that cuts them.
- README and CHANGELOG entries for the row and the two commands.

Excluded:

- Any write to `minute_ohlcv`, any provider column (179), any Polygon fetcher that
  stores bars (180), any band for a provider other than EODHD (180).
- Removing the official-close copies (179).
- An API route. The health verdict is shown on the operator's `mt data overview`; the
  scorecard is an operator tool that spends provider calls, so it is not served.
- Re-enabling the minute timers.

## Dependencies

### Prerequisites

- None among slices.
- The restored backup (verified 2026-12-21): `psql -h /data/restore-20261213/conf/sock
  -p 5499 -U postgres -d trading`, run as OS user `manta`. Its `pg_hba.conf` is `local
  all all peer map=m` and its `pg_ident.conf` maps OS user `manta` to role `postgres`,
  so the role in the URL is `postgres`. Its `postgresql.conf` sets
  `default_transaction_read_only=on`. If it is down: `pg_ctl -D
  /data/restore-20261213/pgdata -o "-c
  config_file=/data/restore-20261213/conf/postgresql.conf" start`. It is needed to cut
  fixtures and for the walkthrough, not by the tests.
- `MT_EODHD_API_KEY` and `MT_POLYGON_API_KEY` (both present in `.env`).

### Interfaces Required

- `select_judged_session`, `fetch_candidate_sessions` and
  `collecting_firing_finished_at` (`cli/commands/minute_session_mass.py`): the sessions
  the health row judges.
- `HealthCheck` and `gather` (`cli/commands/health.py`).
- `trading_sessions`: `session_date`, session open and close, and
  `extended_open_utc` / `extended_close_utc` (slice 174).
- `EODHDMinuteProvider` and `EODHDDailyProvider` for the `eodhd` source.
- `et_day_start` (`data/quality/off_tape_store.py`).
- `ProviderProfile`, `BUILT_IN_PROFILES` and `resolve_auth` (`providers/`).
- `redact_token` (`api/eodhd_sync.py`).

## Architecture

### Component Structure

| File | Holds |
|---|---|
| `data/quality/minute_volume.py` | `VolumeBand`, `MINUTE_VOLUME_BANDS`, `SessionRatios`, the pure verdict `judge_session_ratios`, `fetch_session_ratios`, the session reader `fetch_session_window`, and `connect_read_only` |
| `cli/commands/health_minute_volume.py` | `gather_minute_volume(conn, days, provider)` returning one `HealthCheck` |
| `cli/commands/minute_volume.py` | `mt data minute-volume`: argument parsing and rendering |
| `data/quality/scorecard.py` | `SessionSample`, `ScorecardRow`, the pure metrics and the repeated-block detector |
| `data/quality/scorecard_sources.py` | three functions, one per source, and the dict that maps a source name to its function |
| `data/quality/polygon_aggregates.py` | `PolygonAggregatesClient`: two read-only calls |
| `cli/commands/scorecard.py` | `mt provider scorecard`: argument parsing and rendering |
| `scripts/capture_minute_volume_fixtures.py` | cuts the fixtures from the backup and the two providers |
| `constants.py` | the numeric thresholds, the scorecard symbols and sessions |

The data-layer functions take a `date`, or a `SessionWindow` defined in
`minute_volume.py`; nothing under `data/` imports from `cli/`. Pure functions take
values and return verdicts, as `health_off_tape.py` does.

### State Management

None. Nothing is written to any database. The health run is recorded by the existing
`--record` path with no change.

## Technical Decisions

### D1 — What is divided by what
Status: decided

Per symbol: the sum of every `minute_ohlcv` volume in the session's ET calendar day
(`et_day_start(day)` up to `et_day_start(day + 1)`, all bars, no `off_tape` filter),
divided by the volume of the `daily_ohlcv` row whose `time` is the session date at
00:00 UTC. Joined on `symbol`.

`fetch_session_ratios(conn, day)` is one query driven from the daily side: liquid daily
rows of that date (D2), LEFT JOIN the per-symbol minute sums. It returns the ratios of
the symbols that have minute bars, and the count of liquid symbols that have none.

- The daily row is matched by equality on its timestamp, never by the ET window: the
  window for session D excludes D's own daily bar and contains the next day's.
- All bars, not eligible bars: the check judges what the provider sent.
- The whole ET day, not 04:00 to 20:00: from 2026-12-07 providers return overnight
  bars, and a sum that dropped them would hide part of the change.
- Raw `minute_ohlcv`, not a rollup: the rollups exclude marked bars. One ET day of raw
  bars is the read `off-tape share` already makes. Measured on the restored backup:
  under one second for a 2.5 million row day.

The scorecard computes the same ratio from bars in `score` (D7), for every source. Its
stored source reads bars with the same day window and the same daily match, both
defined once in `minute_volume.py`.

### D2 — Which symbols count as liquid
Status: decided

A symbol whose daily bar for the session has volume of at least 1,000,000 shares
(`MINUTE_VOLUME_LIQUID_MIN_DAILY_VOLUME`).

A liquid symbol with no minute bars that day is not judged; the row's detail gives the
count. Measured on the backup, driving from the daily side: 2015-06-01 has 1,413 liquid
symbols of which 703 have minute bars; 2020-06-01 has 2,052 and 1,133; 2023-05-01 has
1,881 and 1,262. The minute universe was smaller then, so counting those symbols as
failures would fail every older session. Missing symbols are what `minute session mass`
and gap detection judge.

- Rejected: a fixed symbol list. It goes stale and is the scorecard's job.
- Rejected: dollar volume. It needs a price join and changes nothing in the measurement.

A session with fewer than 200 liquid symbols that have minute bars
(`MINUTE_VOLUME_MIN_LIQUID_SYMBOLS`) fails as "too few symbols to judge".

### D3 — The band and the two limits
Status: decided

A ratio is in band between 0.80 and 1.25. The check fails when more than 10% of the
judged symbols are above the band, or more than 40% are below it.

Measured on the restored backup, liquid symbols that have minute bars, whole ET day:

| Session | Symbols | Median | Share above 1.25 | Share below 0.80 | State of the data |
|---|---|---|---|---|---|
| 2015-06-01 | 703 | 0.94 | 2.1% | 22.6% | before the copies |
| 2020-06-01 | 1,133 | 0.94 | 1.8% | 14.2% | before the copies |
| 2023-05-01 | 1,262 | 0.91 | 1.9% | 16.0% | before the copies |
| 2023-08-01 | 1,325 | 1.15 | 37.8% | 5.2% | four copies |
| 2024-09-03 | 1,502 | 1.16 | 38.7% | 4.1% | four copies |
| 2025-06-03 | 1,887 | 1.13 | 35.8% | 1.9% | four copies |
| 2025-11-28 | 1,283 | 1.15 | 36.5% | 1.4% | four copies, early close |
| 2026-11-18 | 2,425 | 1.14 | 35.5% | 18.5% | four copies, partial fetch |
| 2026-12-01 | 2,480 | 1.17 | 39.9% | 0.0% | four copies |
| 2026-12-04 | 2,247 | 1.14 | 36.0% | 0.1% | four copies |
| 2026-12-07 | 2,320 | 0.64 | 0.2% | 75.3% | volume missing |
| 2026-12-08 | 2,271 | 0.67 | 0.4% | 70.9% | volume missing |
| 2026-12-10 | 2,401 | 0.65 | 0.2% | 72.9% | volume missing |
| 2026-12-11 | 2,741 | 0.65 | 8.6% | 61.0% | volume missing |

- Above the band catches the copies: sound sessions hold at most 2.1%, four-copies
  sessions at least 35.5%. The limit is 10%.
- Below the band catches missing volume: sound sessions hold at most 22.6%,
  volume-missing sessions at least 61.0%. The limit is 40%.
- Two limits, not one "share outside the band": a single limit near 30% would also
  separate every row, with about 5 points to the nearest row on each side (24.7% sound,
  36.1% four copies). Two limits leave 8 points or more, and the detail says which
  fault it is.
- A recent session's stored daily volume can be 5% to 15% low until the provider
  finalizes it (slice 181 fixes the refresh; in the backup JPM's 2026-12-01 daily bar
  is 5,293,775 against a final 5,735,172). That multiplies each ratio by up to 1/0.85.
  Measured on the three sound sessions: the share above 1.0625 (1.25 times 0.85) equals
  the share above 1.25 (2.1%, 1.8%, 1.9%), because sound ratios stop at about 1.00. So
  an unfinalized daily bar does not move a sound session toward the 10% limit.

The band and limits are one frozen `VolumeBand` per provider, in
`MINUTE_VOLUME_BANDS: dict[MinuteProviderName, VolumeBand]` in
`data/quality/minute_volume.py` (not `constants.py`, which imports only the standard
library). This slice writes the EODHD entry. Slice 180 adds Polygon's (its bars leave
out the closing auction, so its sound ratio is 0.68 to 0.95).

`judge_session_ratios` takes the band as an argument. Which band applies:

- The health row uses the band of `settings.minute_provider`: the sessions it judges
  are the ones that provider just delivered. A provider with no band makes the row
  fail with "no volume band for provider X"; it does not raise.
- `mt data minute-volume` takes `--provider`, defaulting to `settings.minute_provider`.
  A provider with no band is exit 2.
- No stored bar carries its provider until slice 179 adds the column. Reading the band
  from that column, and judging a session whose bars come from two providers, belong to
  179 and 180.

### D4 — Which sessions the health row judges, and when
Status: decided

Every session collected by the same firing as the session `select_judged_session`
returns: the candidates from `fetch_candidate_sessions` whose
`collecting_firing_finished_at` equals the judged session's. The row fails if any of
them fails, and its detail names each failing day.

- With daily firing that is one session, judged at the first health run after the next
  day's 13:05 UTC firing plus the 3-hour collection lag: within a day of the session.
- With Saturday-only firing (production today) that is the week's sessions, all judged
  that Saturday. The check cannot be earlier than the bars.
- No minute bars at all for a judged day fails: "no minute bars". On production this is
  the state until slice 179 loads history, which is correct: `minute data` and
  `minute session mass` fail for the same reason.
- No daily bars for a judged day fails: "no daily bars to compare with".
- The health connection is psycopg's default, not autocommit, so the query runs under
  `SET LOCAL statement_timeout` with `HEALTH_MINUTE_SESSION_STATEMENT_TIMEOUT`, as
  `off-tape share` does. A timeout propagates and the run exits 2, as for
  `minute session mass`: a ratio that was not measured is not a FAIL.

### D5 — One command for a named session
Status: decided

`mt data minute-volume --session YYYY-MM-DD` (repeatable) prints the health row's line
for each named session and exits 1 if any fails. `--db-url` reads another database.

It exists because the health row judges only the newest sessions of the configured
database. Slice 179 must show the check on restored history, and this slice's own
walkthrough needs the backup, because production holds no minute bars.

Named sessions are read by `fetch_session_window(conn, day)`: the `trading_sessions`
row with that `session_date` in `HEALTH_MINUTE_SESSION_CALENDAR`, returned as a
`SessionWindow` (date, open, close, extended open, extended close). A date with no row
is exit 2 naming the date. The scorecard uses the same reader.
`fetch_candidate_sessions` stays the only reader for the health row; its docstring is
updated to say so.

`connect_read_only(url)` opens every connection of the two new commands: not
autocommit, with `default_transaction_read_only=on` and a session-level
`statement_timeout` passed as connection options.

- Rejected: a `--session` option on `mt data health`. Health answers "does anything
  need a human now"; a historical argument would apply to one row of many.

### D6 — The scorecard's fixed set
Status: decided

Symbols (`SCORECARD_SYMBOLS`): NYSE `JPM`, `XOM`, `KO`, `IBM`; NASDAQ `AAPL`, `MSFT`;
NYSE Arca ETFs `SPY`, `IWM`. These are the eight the findings note measured.

Sessions (`SCORECARD_SESSIONS`): 2026-12-01 (regular day, four copies), 2026-11-27
(early close, 13:00 ET), 2026-12-08 (after the change).

`--sessions` replaces the default sessions for one run. A session that is not in
`trading_sessions` is an error, not an empty row.

### D7 — What the scorecard reports
Status: decided

Per symbol and session:

| Column | Definition |
|---|---|
| minute sum, daily, ratio | as D1; the daily figure comes from the same source as the minutes |
| bars, first, last | bar count and the first and last bar time in ET |
| outside extended session | count of bars before `extended_open_utc` or at or after `extended_close_utc` of the session's calendar row |
| regular volume | sum from session open up to, not including, session close (calendar) |
| after-close top 3 | the three largest bars at or after the session close: time, volume, open |
| repeated block | see below; "none" when absent |

A symbol and session with no minute bars prints "no minute bars" in place of the
figures; no ratio is printed.

Repeated block: among bars at or after the session close, a group of two or more bars
that share an open price, each hold at least 0.5% of the daily volume
(`SCORECARD_REPEAT_MIN_DAILY_SHARE`), and whose volumes differ from the group's largest
by at most 2% (`SCORECARD_REPEAT_VOLUME_TOLERANCE`). Reported as the times and the
volume.

- 2% not exact equality: measured copies differ by a few hundred shares on most days,
  by 1.2% for SPY on 2026-12-01 and by 1.96% for JPM on 2023-07-05.
- The shared open price is what separates a copy from two large real prints.

With `--against`, each row adds the second source's regular volume and the ratio of the
two. Regular session only, because Polygon's minute bars leave out the closing auction.

Exit codes follow `data_health`: 0 the scorecard ran; 2 it could not. The scorecard
reports; it does not judge, so there is no exit 1. Every sample is gathered before
anything is rendered: a failure in either source prints no table.

### D8 — Three source functions
Status: decided

One function per source, each `(symbol, window) -> SessionSample`, looked up in a dict
keyed by a `ScorecardSourceName` `StrEnum` that is also the CLI option's type. No
protocol and no classes: architecture 140 asks for a function here.

- `stored`: bars from `minute_ohlcv` and the daily row from `daily_ohlcv`, per D1.
- `eodhd`: `EODHDMinuteProvider.fetch_minute_data` for the ET day, then
  `validate_response` and `convert_to_standard_format`. The daily bar comes from
  `EODHDDailyProvider.fetch_daily_ohlcv(symbol, output_size="full")`, fetched once per
  symbol per run, with the session's row selected by date. "compact" is not used: it
  ends 200 days back.
- `polygon`: `PolygonAggregatesClient`.

A source that returns no daily bar is an error; a ratio is never printed against a
missing denominator.

Errors: each provider function catches what its provider raises (`httpx.HTTPError`,
`ProviderError`, and the `RuntimeError` and `ValueError` the EODHD providers raise),
logs it, and re-raises `ScorecardSourceError` naming the source, symbol and day. Its
message is passed through `redact_token`. The command catches `ScorecardSourceError`
and `psycopg.Error` in one place and exits 2.

Keys: the Polygon key is resolved through a new `polygon` entry in `BUILT_IN_PROFILES`
(`api_key_env="MT_POLYGON_API_KEY"`) and `resolve_auth`, so `mt provider list` shows
it. The EODHD key is `settings.eodhd_api_key`, as its existing callers read it. A
missing key is checked before any call and is exit 2 naming the variable.

### D9 — A small Polygon client, not the provider
Status: decided

`PolygonAggregatesClient` makes two calls against the aggregates endpoint, both with
`adjusted=false`: one-minute bars for one ET day, and the one-day bar.

- The key is sent in the `Authorization` header, never in the URL.
- One day of minute bars is at most 1,440, so the request sets a limit above that and
  one response holds the day. A `next_url` in the response is an error.
- Timeout `POLYGON_REQUEST_TIMEOUT_S` (60 seconds, the EODHD clients' value). One
  attempt, no retry: any transport failure, non-200 status (429 and 5xx included) or
  body without `results` raises, and the operator runs the command again.
- Rejected: a full `IMinuteDataProvider` for Polygon now. Chunking, flat files, retry
  and write-path wiring are slice 180's design; 180 may build its provider on this
  client.
- The exact path and field names are confirmed by the fixture pull in this slice, and
  the fixture is the parser's test input.

### D10 — Fixtures
Status: decided

`scripts/capture_minute_volume_fixtures.py` writes to `test/fixtures/minute_volume/`:

- For the rule: one CSV per session of `(symbol, minute_sum, daily_volume)` over all
  liquid symbols, from the backup, for 2020-06-01, 2026-12-01 and 2026-12-08.
- For the scorecard: `JPM`, `AAPL` and `SPY` on the three scorecard sessions, from each
  source: backup rows as CSV, and the unmodified EODHD and Polygon response bodies as
  JSON.

The script takes the backup's URL as an argument and the keys from the environment. It
is run once and the files are committed; tests never call a provider or the backup.

### Patterns and Conventions

- Numeric thresholds are named constants in `constants.py` with the measurement in
  their docstring, as `OFF_TAPE_SHARE_FLOOR` is.
- `--json` on `mt data minute-volume`, through `print_result`. The scorecard prints
  text only.

## Implementation Details

### API Contracts

No HTTP route. Command surfaces:

```
mt data minute-volume --session 2026-12-01 [--session ...] [--provider eodhd]
                      [--db-url URL] [--json]
mt provider scorecard --source stored|eodhd|polygon [--against stored|eodhd|polygon]
                      [--sessions 2026-12-01,2026-12-08] [--db-url URL]
```

Health row, passing and failing:

```
OK   minute volume vs daily  2020-06-01: 1,133 liquid symbols, median 0.94; 1.8% above 1.25 (limit 10%); 14.2% below 0.80 (limit 40%); 919 without minute bars
FAIL minute volume vs daily  2026-12-08: 2,271 liquid symbols, median 0.67; 0.4% above 1.25 (limit 10%); 70.9% below 0.80 (limit 40%)
```

Scorecard, one block per symbol and session (figures measured on the backup, except the
regular volume, which is the findings note's):

```
JPM  2026-12-01  source stored
  minute sum 11,051,922   daily 5,293,775   ratio 2.09
  bars 764   04:00..19:55 ET   outside extended session: 0
  regular volume 3,648,234
  after close: 16:10 1,329,015 @324.11 | 18:30 1,329,038 @324.11 | 19:00 1,328,997 @324.11
  repeated block: 1,329,038 x3 at 16:10, 18:30, 19:00
```

## Integration Points

### Provides to Other Slices

- 179: `fetch_session_ratios` and `judge_session_ratios` to prove each restored
  session, and `mt data minute-volume` to report it. The repeated-block detector
  identifies the copies 179 removes; 179 owns the removal rule.
- 180: `MINUTE_VOLUME_BANDS` (add the Polygon entry), `PolygonAggregatesClient`, and
  the scorecard to run before any Polygon bar is stored.

### Consumes from Other Slices

- 921: the judged session. If none qualifies the row fails with "no completed session
  to judge", as its sibling rows do.
- 171: `et_day_start`.
- 174: the extended session bounds in `trading_sessions`.

## Success Criteria

### Functional Requirements

- [ ] `mt data health` prints a `minute volume vs daily` row; it counts toward the
  verdict.
- [ ] The rule passes the 2020-06-01 fixture and fails the 2026-12-01 fixture (above)
  and the 2026-12-08 fixture (below), with the shares in the D3 table.
- [ ] `mt data minute-volume` gives the same line as the health row for the same
  session and database, and exits 1 when any named session fails.
- [ ] `mt provider scorecard --source stored` on the backup reports JPM 2026-12-01 at
  ratio 2.09 with a repeated block at 16:10, 18:30 and 19:00, and JPM 2026-12-08 at
  0.56 with no repeated block and bars outside the extended session.
- [ ] `--source eodhd` and `--source polygon` each produce a scorecard from a live
  fetch; `--source eodhd --against polygon` reports the regular-session ratio.
- [ ] The early-close session takes its bounds from the calendar: after-close bars
  start at 13:00 ET and the extended session ends at 17:00 ET.

### Technical Requirements

- [ ] Every numeric threshold, the symbol set and the session set are defined once in
  `constants.py`; the band table once in `minute_volume.py`.
- [ ] Rule and scorecard metrics are pure and unit-tested on the committed fixtures;
  the EODHD and Polygon parsers are tested on the unmodified response bodies.
- [ ] One integration test seeds a throwaway database from the rule fixture, as one
  synthetic minute bar per symbol with volume equal to the fixture's `minute_sum` and
  one daily bar, and runs `fetch_session_ratios`. It also seeds one symbol's bars from
  the scorecard fixture and asserts the stored scorecard ratio equals
  `fetch_session_ratios`'s ratio for that symbol and session.
- [ ] `test_gather_produces_a_session_mass_check_and_no_quota_check`
  (`test/unit/cli/commands/test_data_health.py`) patches `gather_minute_volume` and
  asserts the row is in `gather`'s output.
- [ ] No test reads a provider, the backup or the production URL.
- [ ] Format, lint and typecheck pass; new files stay near 300 lines.
- [ ] README (health rows, the two commands) and CHANGELOG updated.

### Integration Requirements

- [ ] Slice 179 can call the check for any session of any database without change.
- [ ] Adding a provider's band is one entry in `MINUTE_VOLUME_BANDS`.

### Verification Walkthrough

The commands below do not exist yet. Production holds no minute bars, so the stored
runs read the restored backup, as OS user `manta`.

```bash
RESTORE='postgresql://postgres@/trading?host=/data/restore-20261213/conf/sock&port=5499'

# 1. The check on a sound session, a four-copies session and a volume-missing session.
mt data minute-volume --session 2020-06-01 --session 2026-12-01 --session 2026-12-08 --db-url "$RESTORE"
```

Expected: three lines, `OK` for 2020-06-01 (1.8% above, 14.2% below), `FAIL` for
2026-12-01 (39.9% above), `FAIL` for 2026-12-08 (70.9% below); exit 1.

```bash
# 2. The scorecard on stored data.
mt provider scorecard --source stored --db-url "$RESTORE"
```

Expected: 24 blocks (8 symbols, 3 sessions). Ratios measured on the backup, whose daily
bars for these sessions are not final:

| Symbol | 2026-12-01 | 2026-11-27 | 2026-12-08 |
|---|---|---|---|
| JPM | 2.09 | 1.97 | 0.56 |
| XOM | 1.79 | 1.67 | 0.51 |
| KO | 1.59 | 1.52 | 0.50 |
| IBM | 1.78 | 1.57 | 0.54 |
| AAPL | 1.25 | 1.17 | 1.04 |
| MSFT | 1.14 | 1.17 | 0.95 |
| SPY | 1.17 | 1.14 | 0.57 |
| IWM | 1.20 | 1.13 | 0.41 |

JPM, XOM, KO and IBM on 2026-12-01 show a repeated block at 16:10, 18:30 and 19:00; SPY
shows it at 16:10, 18:30 and 20:00. On 2026-11-27 the blocks sit three hours earlier
and no bar is later than 17:00 ET. On 2026-12-08 there is no repeated block and bars
run from 00:00 to 23:59 ET, so the outside count is above zero.

```bash
# 3. The same from each provider, live.
mt provider scorecard --source eodhd
mt provider scorecard --source polygon
```

Expected from `eodhd` on 2026-12-01, against final daily volume: JPM 1.93, XOM 1.76, KO
1.58, IBM 1.73.

```bash
# 4. Regular-session volume, one provider against the other.
mt provider scorecard --source eodhd --against polygon --sessions 2026-12-01,2026-12-08
```

Expected for 4: ratios of 1.000 on 2026-12-01 for seven of the eight symbols (KO
1.067), and 0.41 to 0.71 on 2026-12-08.

```bash
# 5. The health row on production.
sudo mt-run data health
```

Expected: `FAIL minute volume vs daily  <day>: no minute bars`, beside the existing
minute failures, until slice 179 loads history.

### Test Cases

- A liquid symbol with a daily bar and no minute bars: not judged, counted in the
  detail.
- The daily bar stamped 00:00 UTC on the session date joins to that session's minute
  sum; the next day's bar does not.
- Fewer than 200 liquid symbols with minute bars: fail, "too few symbols to judge".
- No minute bars for the day: fail, "no minute bars".
- No daily bars for the day: fail, "no daily bars to compare with".
- No judged session: fail, "no completed session to judge".
- Saturday firing, five sessions collected, one of them failing: the row fails and
  names that day.
- Share above exactly 10%, or below exactly 40%: pass; the limits are inclusive.
- A ratio of exactly 0.80 or 1.25: in band.
- A daily bar with volume 0: not liquid, never divided by.
- Health row, `settings.minute_provider` with no band: the row fails with "no volume
  band for provider X" and the other rows still print.
- `mt data minute-volume --provider` with no band: exit 2.
- `mt data minute-volume --session` on a date with no session (a Saturday): exit 2
  naming the date.
- Health row query exceeds the statement timeout: the run exits 2.
- Two after-close bars within 2% in volume with different open prices: not a repeated
  block.
- Three after-close bars of equal volume, each under 0.5% of daily volume: not a
  repeated block.
- Early close: a bar at 13:10 ET is after the close; a bar at 12:59 ET is regular; a
  bar at 17:30 ET is outside the extended session.
- A scorecard session not in `trading_sessions`: exit 2 naming the session.
- A scorecard symbol and session with no minute bars: the block prints "no minute
  bars", exit 0.
- A source with no daily bar for the symbol and day: exit 2, no ratio printed.
- Polygon response containing `next_url`: error, exit 2.
- Polygon returns 429, or times out: exit 2 naming the source, symbol and day.
- EODHD error whose text contains the request URL: the exit 2 message shows
  `api_token=REDACTED`.
- `--against`: the second source fails after the first succeeded: exit 2, no table.
- Polygon or EODHD key missing for a source that needs it: exit 2 naming the variable.

## Implementation Notes

### Special Considerations

- The scorecard's default run costs 32 EODHD calls (24 intraday, 8 daily) and 48
  Polygon calls; EODHD counts an intraday call as 5 against its daily allowance.
