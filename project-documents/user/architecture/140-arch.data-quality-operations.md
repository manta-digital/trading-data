---
docType: architecture
component: data-quality-operations
project: trading
parent: user/project-guides/001-initiative-plan.trading.md
dependencies:
  - 100-arch.data-storage
  - 120-arch.data-acquisition
relatedReference: user/reference/data-correctness-architecture.md
archIndex: 140
dateCreated: 20260429
dateUpdated: 20261231
status: in_progress
---

# Data Quality & Operations Architecture

## Purpose

Make the data layer transparent and trustworthy for one operator. Answer
three questions on demand:

1. For symbol X, what data do we have, at what granularity, when?
2. Where are the holes?
3. Are the stored prices correct?

Everything in this document exists to answer those three questions
without requiring the operator to read code or run ad-hoc SQL.

## Scope

Equities daily and minute. One provider per granularity (EODHD by
default) for stored data. One operator. Local execution.

*(Amended 2026-12-23, slice 178.)* A second provider may be read as a
comparison source when nothing it returns is stored. Slice 178 reads Alpaca
equity trades this way, to check minute volume against daily volume.

*(Amended 2026-12-26, slice 179.)* Stored minute bars may come from more than one
provider, because no single one is correct for all of history (slice plan entries 179 and
180). Each bar has one provider, named in `minute_ohlcv.provider`. Daily bars carry none.

*(Amended 2026-12-26, slice 180.)* Alpaca's trades are the source of stored minute bars from
2023-06-20 on. EODHD's remain for earlier sessions, and for later ones until they are
replaced. EODHD is no longer fetched for minutes.

*(Amended 2026-12-30, slice 195; in force stage by stage as that slice is released.)* EODHD is
replaced as the source of daily data:

- **Daily stock bars** come from Polygon, read by session for the whole market. Alpaca's raw
  daily bars fill the past of a symbol we never had, and holes in stored history since 2016. A
  symbol has one source that keeps it current, named in `acquisition_state.provider`; the bars
  carry no provider.
- **Splits, dividends and the symbol list** come from Polygon, spin-offs from Alpaca. A company
  is recognised by its FIGI, not by its ticker.
- **Indexes** come from Polygon, Cboe and the US Treasury. `sources.yaml` names the source of
  each; an index not in it is ended and marked so. Indexes are no longer part of the symbol list.
- **Calculated series** are allowed in `daily_ohlcv`: the dollar index, and market breadth under
  symbols ending in `.CALC`, with `CALC` as their venue and the NYSE calendar.
- **Each symbol has one daily state row**, enforced by a unique index.
- **Stored daily volume** stays in today's shares. Our code rescales it when a split is stored,
  corrected or removed, in the same transaction.

Tick data and futures are out of scope here — they re-use the same
mechanisms under initiative 200.

## Design

### One control table

```
data_gaps (
  symbol           text not null,
  granularity      text not null,           -- 'daily' | 'minute'
  gap_start        timestamptz not null,    -- inclusive, normalized to session-open UTC
  gap_end          timestamptz not null,    -- inclusive, normalized to session-close UTC
  fetch_status     text not null,           -- 'UNKNOWN' | 'PROVIDER_HOLE' | 'FAILED_RETRYABLE' | 'RETRY_EXHAUSTED'
  last_attempt_ts  timestamptz,
  attempt_count    int not null default 0,
  primary key (symbol, granularity, gap_start, gap_end)
)
```

`data_gaps` lists only **MISSING** ranges within the in-scope window.
`PRE_LISTING`, `DELISTED`, and `HOLIDAY` ranges are filtered out by the
gap computation — they are never stored.

#### Gap granularity

A "gap" is always **session-granular**, never bar-granular. A session
where the calendar says trading occurred and the data table contains
**zero bars** for the symbol is a gap. A session with any positive bar
count is "present" — light-trading days, sparse symbols, partial
sessions are all considered present. Gap detection asks "is the
session there at all," not "does the session look healthy."

This means a session with 1 bar and a session with 960 bars are both
"present." Quality concerns about under-bar sessions are handled by
audit, not by gap detection. Conflating completeness with quality
produces noise.

#### Timestamp normalization

Both daily and minute gaps express ranges as `[session_open_utc,
session_close_utc]` for the symbol's exchange. The `trading_calendar`
table provides per-(exchange, date) `session_open` and `session_close`
in exchange-local time; these are converted to UTC at gap-computation
time. This makes inclusive-range queries against
`daily_ohlcv.time` and `minute_ohlcv.time` cleanly aligned, with no
off-by-one risk from timezone shifts.

### One status view

```
data_status AS
  per (symbol, granularity):
    first_bar_ts          = MIN(time)  from data table
    last_bar_ts           = MAX(time)  from data table
    bars_stored           = COUNT(*)   from data table
    bars_expected         = expected sessions from trading_calendar within target window
    gap_count             = COUNT(*) from data_gaps within target window
    last_attempt_ts       = LEFT JOIN acquisition_state (NULL if no row)
    last_attempt_outcome  = LEFT JOIN acquisition_state (NULL if no row)
    health                = derived per rules below
```

A view, not a table. Always consistent with the underlying data.

*(Architecture amendment, 2026-07-26 — slice 167.)* The three bar-coverage
fields above — `first_bar_ts`, `last_bar_ts`, `bars_stored` — are **no longer
computed from the data table**. As of slice 167 they derive from two
continuous aggregates, `minute_coverage` (hierarchical, over
`minute_4hour_ohlcv`) and `daily_coverage` (over raw `daily_ohlcv`). The
per-symbol `MIN`/`MAX`/`COUNT` over 4.4B raw minute rows was the residual
cost that kept the full-universe read at 7.8 s against a sub-second NFR; no
chunk tuning removes a full per-symbol aggregate at that scale. Every other
field — `bars_expected`, `gap_count`, `last_attempt_ts`,
`last_attempt_outcome`, `health` — is unchanged, as is the output column
contract.

*(Architecture amendment, 2026-09-12 — slice 922.)* `gap_count` means **open
gaps**: `data_gaps` rows whose `fetch_status` is `UNKNOWN` or
`FAILED_RETRYABLE`, the ones still being asked about. `PROVIDER_HOLE` is the
provider's terminal answer that nothing is there, and `RETRY_EXHAUSTED` a
terminal failure already carried by `has_retry_exhausted` into the `FAILED`
verdict. Counting either made `gap_count` a number that could never reach
zero, so an operator could not act on it. Column names and types are
unchanged (`CREATE OR REPLACE`, migration 056), so the column contract
holds. Readers affected: `mt data status`, and the API's `/api/v1/status`
and `/api/v1/health`, whose `StatusRowRecord.gap_count` docstring states the
new meaning. The `mt data status` footer gains a per-granularity second line
— still asking / holes / exhausted — so the terminal counts stay visible
beside the open one.

Two consequences amend the "always consistent" claim above:

- **Consistency is bounded, not unconditional.** The view is consistent with
  the underlying data only within a documented and asserted staleness bound.

  *(Architecture amendment, 2026-08-13 — slice 169.)* That bound is **one
  coverage bucket width plus the refresh end_offset**, not the two-hop refresh
  lag this paragraph originally stated. The refresh lag was only ever the
  bound on *closed* buckets; the open bucket is never re-materialized while
  open, so a symbol's `last_bar_ts` can trail reality by up to a full bucket.
  Slice 169 narrowed `COVERAGE_BUCKET_INTERVAL` to cut this from ~1 year to
  **7 days** (measured selection, Task B — this paragraph previously said
  ~30 days, the pre-measurement working assumption), and widened
  `COVERAGE_CONTENT_STALENESS` to match at **7 d 4 h** — the previous
  1 d 4 h threshold was unreachable at any width compatible with the NFR, so
  it fired permanently and taught operators to ignore it. The remaining
  display lag is closed to ~8 h by issue #14.

  Two consequences for readers of this architecture:

  - **The freshness budget is now per-view.** The seven pre-167 caggs keep
    `min(start_offset, MAX_COVERAGE_SOURCE_STALENESS) + end_offset`; their
    buckets are small relative to their offsets, so the open bucket always
    falls inside the refresh window and the structural offset genuinely
    cancels. The two coverage caggs add a `COVERAGE_BUCKET_INTERVAL` term,
    resolved per view alongside `COVERAGE_SOURCE_TABLE`. Without it the
    generic bucket-lag check fires permanently on both.
    *(Architecture amendment, 2026-08-14 — slice 169.)* Implemented as
    `COVERAGE_BUCKET_LAG_BUDGET`, a `{view_name: timedelta}` map in
    `constants.py` consulted by `cagg_freshness._resolve_threshold`; views
    with no entry fall through to the generic formula, so the seven pre-167
    caggs are untouched **by construction** rather than by intent. At the
    7-day width the two entries are 8 d 4 h (`minute_coverage`) and
    8 d 1 h (`daily_coverage`).
  - **`/api/v1/symbols` is not subject to this bound.** Slice 187 D2 combines
    a coverage floor with a bounded head probe past the coverage horizon, so
    its ranges stay exact regardless of coverage *head* lag. *(Amendment,
    2026-11-25 — slice 175.)* Stranded history older than the coverage policy
    window is not head lag: it understated `available.1d` for 1,234 daily
    symbols on 2026-11-22. The coverage parity check below catches it. The bound applies to
    `data_status` readers — `mt data status`, `/api/v1/status`,
    `/api/v1/health`. Closing it there requires extending the same
    floor-plus-head-probe shape to `bars_summary` (GitHub issue #14).

  Freshness is asserted in Python at the
  guarded accessor `data/maintenance/status_coverage.py` via slice 168's
  `assert_cagg_fresh`, not in SQL; a stale verdict is *reported* to the
  operator rather than raised or silently presented as current. Every Python
  reader of `data_status` must go through that accessor.
- **Minute timestamps are bucket-truncated.** `first_bar_ts` / `last_bar_ts`
  on the minute branch are truncated to their 4-hour bucket start, so they
  may be up to 4 h earlier than the true first/last bar. The daily branch
  reads raw `daily_ohlcv`, so daily timestamps remain exact. `bars_stored` is
  exact on both branches. The CLI renders dates only, so the coarsening is
  not user-visible there; slice 182's API, at full precision, must decide how
  to present it.

#### Performance pattern

Naive per-row computation of `most_recent_completed_session_close_utc(exchange)`
would invoke a function once per symbol — slow at universe scale
(~57k rows). The view materializes per-exchange completed-session
boundaries into a small lookup CTE before joining:

```
WITH exchange_completed_close AS (
  SELECT exchange,
         MAX(session_close_utc) AS completed_close_ts
  FROM trading_calendar
  WHERE session_close_utc + INTERVAL '30 minutes' < NOW()
  GROUP BY exchange
)
SELECT s.symbol, s.granularity, ...
FROM symbols s
JOIN exchange_completed_close ec
     ON ec.exchange = i.trading_calendar_id
LEFT JOIN acquisition_state ast
     ON ast.symbol = s.symbol AND ast.granularity = s.granularity
...
```

> **Implementation note (slice-142 deferral; slice 144 resolves).** The
> `trading_calendar` table referenced above does **not exist** in the
> implementation today. Sessions are computed in Python by
> `TradingCalendar` from `trading_calendars` + `trading_holidays`.
> Slice 142 ships `data_status` with `target_end_ts = NULL` rather than
> reimplement timezone + holiday + early-close logic in SQL. Slice 144
> lands the materialized `trading_sessions(calendar_id, session_date,
> session_open_utc, session_close_utc)` table that this CTE assumes,
> populated from the calendar + holiday tables by a maintenance job
> with a per-year horizon, and rewrites the view's CTE to project
> `target_end_ts` per arch. Python `TradingCalendar` is refactored at
> the same time to read from `trading_sessions` (single source of
> truth, eliminating Python/SQL drift risk).

The join uses `i.trading_calendar_id`, not `i.venue`. Reason: `venue` is the
trading venue (NASDAQ, NYSE, NYSE_ARCA, BATS, NYSE_MKT, INDX, plus a transient
`'US'` placeholder for symbols whose venue is not yet authoritatively determined),
while `trading_calendar_id` is the authoritative pointer to the session calendar.
An ETF on `NYSE_ARCA` follows the `NYSE` calendar; an unknown-venue symbol with
`venue='US'` falls back to `trading_calendar_id='NYSE'` (the conservative US-equity
calendar, set by slice 141's rebuild). Joining on `trading_calendar_id` makes
`data_status` work for all rows; joining on `venue` would exclude `'US'` rows
entirely.

The CTE returns ~5 rows (one per exchange in our universe).
`target_end` joins from this lookup, avoiding per-row function calls.

*(Architecture amendment, 2026-08-15 — slice 169 criterion 12, PM-approved.)*
This previously read "View latency stays sub-second at full-universe scope."
**That is no longer the bound, and the sub-second figure was measured against a
query no caller issues.** Every real invocation of `mt data status` and
`/api/v1/status` issues two reads — the row fetch plus an always-unfiltered
`GROUP BY health` — where the NFR was stated against
`SELECT count(*) FROM data_status`, which skips projection, sort, and most row
assembly. Measured on a prod-shaped database, the caller-issued pair versus
`count(*)`:

    bucket width   caller-issued   count(*)
        365 d         0.487 s       0.119 s     (pre-169 production)
         30 d         1.716 s       0.670 s
          7 d         2.636 s       0.933 s     (shipped by slice 169)

A one-second bound is therefore reachable **only at the 365-day width that
causes the open-bucket defect** — a fast read of coverage that may be a year
stale is not the property this architecture was protecting. The bound is now a
**no-regression margin against the 7.8 s raw scan slice 167 removed**, with the
absolute number recorded and tracked by
`test/load/test_167_data_status_nfr.py`.

The 2.636 s at the shipped width **is a regression against pre-169 production
and is accepted with its remedy filed**: ~37 % is
`fetch_all_health_counts_with_freshness`, which ignores the caller's symbol
filter and aggregates all 12,040 symbols on every call (issue #16); the row
fetch is issue #17. `/api/v1/health` does not read `data_status` at all, the
daemon never reads it, and `mt data status` is operator-initiated — there is no
hot path paying this.

#### Target window

For each (symbol, granularity), the **target window** is:

```
target_start = max(first_trade_date, today - history_months)
target_end   = most_recent_completed_session_close_utc(exchange)
```

`history_months` is configured per-granularity — `unbounded` for daily.
Minutes are not driven by this window *(amended 2026-12-26, slice 180)*: they are
loaded a session at a time from Alpaca's trades, back to
`ALPACA_MINUTE_FIRST_SESSION` (2023-06-20), and the ledger says what is left. Older
sessions keep EODHD's bars, back to 2004. No setting narrows the history.

`most_recent_completed_session_close_utc(exchange)` returns the close
timestamp of the most recent session whose
`session_close_utc + LATE_BAR_GRACE_PERIOD < now()`. During an active
trading session, this is the *previous* session's close — today's
session is not yet expected, so today's bars not yet existing does
not produce false gaps. After today's close + grace period, today's
session enters the target window and missing bars are flagged.

`LATE_BAR_GRACE_PERIOD` (default 30 min) absorbs vendors that publish
the last bars of a session shortly after close. Configurable.

Status answers "do we have everything we should have within the period
we care about" — not "is what we have internally complete." A symbol
that the daemon has never attempted shows as `STALE` because its
target window is empty of bars, not OK because the empty interval is
internally consistent.

#### Health rules

```
if EXISTS data_gaps row in target window with fetch_status = RETRY_EXHAUSTED:
    health = FAILED
elif last_attempt_ts IS NULL
     OR last_attempt_ts < (today - STALENESS_THRESHOLD):
    health = STALE
elif gap_count > 0:
    health = GAPS
else:
    health = OK
```

The view uses **LEFT JOIN** against `acquisition_state` so a symbol
with no acquisition_state row at all (newly added, daemon hasn't
attempted) gets `last_attempt_ts = NULL` → falls through to STALE.

*(Architecture amendment, 2026-09-12 — slice 922.)* **`STALE` no longer means
"not attempted within a fixed interval". It means "not attempted in the last
recorded universe walk".** The rule is now

```
elif last_attempt_ts IS NULL
     OR last_attempt_ts < (newest walk_anchor_at among ENDED pass_runs rows
                           of this granularity):
    health = STALE
```

Why it changed: the fixed thresholds were written when the minute pass
collected daily. From slice 921 to slice 180 it had one collecting firing a
week, and a one-day minute threshold called every minute symbol `STALE` six
days out of seven. The pass runs nightly again, and the rule stays: a night
without a session, such as a weekend's, attempts no symbol and sets no anchor. A signal that is always on carries no
information, and the operator learns to ignore the column.

The anchor comes from `pass_runs.walk_anchor_at` (migration 055), written
when a pass **opens** and only when that pass owes a full walk. Two
consequences are deliberate: a pass that aborted part-way still moves the
anchor, leaving every symbol it did not reach `STALE` — they were not
attempted; and when no anchored run has ever ended for a granularity the
anchor is NULL, so only never-attempted symbols read `STALE`, because
nothing is known about when a walk last happened.

**Amendment (922 review F010).** The firing day is what `open` can know, and
it is necessary but not sufficient: under `--stop-when-done` one firing can
run several minute cycles before the scope drains, and a later
backfill-only cycle would anchor on the calendar alone, resetting every
symbol's clock without having walked anything. So the claim is withdrawn at
`close` — `clear_walk_anchor` nulls it — when the cycle's report says the
trailing phase was not required after all. The report is the authority; the
calendar was the guess. This does not touch the first consequence above: a
pass that *did* owe a walk and aborted part-way still moves the anchor.

`DAILY_STALENESS_THRESHOLD` and `MINUTE_STALENESS_THRESHOLD` lost their only
consumer and are **deleted** from the Constants section. The view's
`LEFT JOIN` against `acquisition_state` is unchanged, so a symbol with no row
still falls through to `STALE`.

*(Amended 2026-12-26, slice 180.)* The minute pass no longer attempts indexes or
delisted symbols, so their minute rows are never `STALE`. The pass knows from its
ledger whether a session is due before it opens its run, so the withdrawal at
`close` (`clear_walk_anchor`) is gone.

`MAX_RETRY_COUNT` lives in `data_gaps` enforcement only —
`update_data_gaps` promotes a row's `fetch_status` to
`RETRY_EXHAUSTED` when its `attempt_count` reaches the cap. Health
checks for the *existence* of any RETRY_EXHAUSTED row in the
target window; one is enough for the symbol to be FAILED.

### Slimmed `acquisition_state`

```
acquisition_state (
  symbol, granularity, provider,
  last_attempt_ts, last_attempt_outcome,
    -- 'success' | 'partial' | 'empty' | 'transient_failure'
  last_adjusted_ca_snapshot_id    -- references most recent CA snapshot
                                  -- adjustments were computed against
)
```

`retry_count` is intentionally absent from `acquisition_state`. The
authoritative retry tracker is `data_gaps.attempt_count` per gap row.
A symbol-level retry counter would conflate distinct gaps and create
double-bookkeeping. Health rule for FAILED references `data_gaps`
directly, not a separate symbol-level column.

`last_success_ts` is removed. It is now `MAX(time) FROM <data table>`,
queryable directly. The provider-tag conflation that broke status
during the slice 128 dry-run is removed because filtering for status
uses the data tables, not provider-tagged acquisition_state rows.

#### Mapping `last_attempt_outcome` to `data_gaps.fetch_status`

When the daemon or refetch processes a chunk, it emits both an
`acquisition_state.last_attempt_outcome` and updates `data_gaps`
rows for the chunk's range. The mapping is:

| `last_attempt_outcome` | Effect on `data_gaps` |
|---|---|
| `success` | gap rows in chunk range removed (recomputed; result is empty) |
| `partial` | gap rows for filled portion removed; gap rows for missing portion remain with `fetch_status = UNKNOWN` (will retry) |
| `empty` | gap rows in chunk range have `fetch_status = PROVIDER_HOLE`, `attempt_count++` |
| `transient_failure` | gap rows in chunk range have `fetch_status = FAILED_RETRYABLE`, `attempt_count++` |

*(Amended 2026-12-30, slice 195.)* Daily bars are read a session at a time for all
symbols. The mapping holds per symbol and session: a stock absent from a session's
answer is `empty`, and a session that could not be read is `transient_failure` for
every active stock. Such a read does not raise `attempt_count`, because one refusal concerns
all stocks: the gap never becomes `RETRY_EXHAUSTED`. `daily_session_reads` holds the sessions
Polygon has answered for, and a session without a row there is asked for again.

Both states are written in one transaction with the bar inserts for
the chunk. The daemon and refetch never produce a state where the
two disagree.

### One adjustment function

> **Superseded by slice 152.** The adjusted-on-write model described in
> this section and in "Band-based adjustment writes" below is replaced by
> adjusted-on-read. `adj_*` columns, `k_factor`, `adjusted_at`, and
> `last_adjusted_ca_snapshot_id` are dropped from the schema. The
> `compute_k_factor` math is preserved and used by the new `adjusted()`
> function in `src/manta_trading/data/adjustment.py`. See
> [Adjusted-on-read (slice 152)](#adjusted-on-read-slice-152) below.

```
compute_k_factor(symbol, target_date, ca_snapshot) -> Decimal
```

Single source of truth for adjustment math. Used by:
- ingest (writing `adj_*` columns)
- refetch (re-adjusting newly-fetched bars)
- daemon CA-detection recompute (set-based SQL UPDATEs per ex-date band)
- audit Stage A (verifying `abs(stored adj_close - close * stored_k_factor) < EPSILON`)
- audit Stage B (comparing stored k_factor vs vendor's published k)

Deterministic for fixed inputs. Implemented in
`src/manta_trading/data/adjustment/k_factor.py` (existing module from
slice 127). The arch's role here is to spec the math precisely so
every caller agrees on what "k_factor" means.

#### Adjustment model

The k_factor is a **backward-adjustment multiplier** that converts
raw close to EODHD-style `adjusted_close`:

```
adjusted_close = raw_close × k_factor(symbol, target_date)
```

By construction, the most recent close has `k_factor = 1.0` exactly,
and prices on dates earlier than corporate actions are scaled down
to reflect those actions. This matches EODHD's `adjusted_close`
model exactly — that's a hard requirement, not a coincidence. Stage
B audit (`stored_k_factor` vs `vendor's adjusted_close / close`)
only produces meaningful comparisons if the models match.

The factor is the product of contributions from every corporate
action whose `ex_date` is **strictly after** `target_date`:

- **Split** with ratio `ratio_to / ratio_from` (e.g. 4-for-1 has
  ratio_to=4, ratio_from=1) contributes `ratio_from / ratio_to`
  (= 1/4 in this example). A symbol with a 2:1 split tomorrow has
  yesterday's k = 1/2.
- **Cash dividend** of `amount` paid on `ex_date` contributes
  `(prev_close - amount) / prev_close`, where `prev_close` is the
  close on the most recent trading day **strictly before** `ex_date`.

Both contributions are commutative under multiplication; iteration
order doesn't matter. Return value is `Decimal('1')` when no
corporate actions exist after `target_date`.

Decimal arithmetic throughout — no float. `Decimal` is preserved
end-to-end from CA storage (`splits.ratio_to` etc. are NUMERIC) to
the multiplier returned here.

#### `ca_snapshot` shape

```
ca_snapshot = {
  symbol: str,
  splits:    list[{ ex_date, ratio_to, ratio_from, fetched_at }],
  dividends: list[{ ex_date, amount, fetched_at }],
  prev_closes: dict[date, Decimal],   -- close on the most recent
                                      -- trading day before each
                                      -- dividend's ex_date
  snapshot_id: str,    -- stable SHA256 hex of canonicalized snapshot
}
```

`prev_closes` must be populated by the caller for every dividend
ex_date in `dividends`. `compute_k_factor` raises `KeyError` if a
required prev_close is missing. (This matches the existing
`k_factor.py` implementation.) The `current_ca_snapshot(symbol)`
helper assembles all four pieces by querying `splits`, `dividends`,
and (for prev_closes) the daily bar table.

In normal operation, `ca_snapshot` is the **current** snapshot —
all rows in the `splits` and `dividends` tables for the symbol with
their current `fetched_at` values, plus prev_closes derived from
current daily bars. Loaded once per ingest pass for the symbol,
used for every bar in that pass. The `snapshot_id` is recorded on
`acquisition_state.last_adjusted_ca_snapshot_id` so the daemon can
detect when adjustments need to be re-run.

The argument exists in the function signature for **deterministic
replay**: given a historical snapshot (e.g., reconstructed from
audit logs of CA arrivals), recompute what k_factor *would have
been* at ingest time. Used for debugging "why did this row get
k=X." Not exercised in normal operation.

#### `snapshot_id` computation (stable, cross-process)

`snapshot_id` MUST be deterministic across processes and Python
restarts. Python's built-in `hash()` is randomized per process and
MUST NOT be used.

Algorithm:

```
def compute_snapshot_id(splits, dividends):
    splits_canon = sorted(
        [(s.ex_date.isoformat(),
          str(s.ratio_to),         # Decimal serialized as string
          str(s.ratio_from)) for s in splits]
    )
    dividends_canon = sorted(
        [(d.ex_date.isoformat(),
          str(d.amount)) for d in dividends]
    )
    payload = json.dumps(
        {"splits": splits_canon, "dividends": dividends_canon},
        separators=(",", ":"),
        sort_keys=True,
    )
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()
```

Stable across runs because: SHA256 is deterministic; `Decimal` and
`datetime` are serialized as strings, not floats or epoch ints;
sort orders are explicit; JSON output is canonical.

Note: `fetched_at` is intentionally excluded from the canonical tuple.
The ingest path (`upsert_splits` / `upsert_dividends`) sets
`fetched_at = NOW()` on every `ON CONFLICT DO UPDATE`, including no-op
upserts where the ratio or amount did not change. Including `fetched_at`
would cause `snapshot_id` to change on every CA ingest cycle regardless
of whether actual corporate-action data changed, triggering spurious
band-based recomputes in the daemon. The CA identity key is
`(ex_date, ratio_to, ratio_from)` for splits and `(ex_date, amount)`
for dividends; the DB enforces uniqueness on `(symbol, ex_date)` for
both tables, making these tuples sufficient.

#### Band-based adjustment writes

> **Superseded by slice 152.** See [Adjusted-on-read (slice 152)](#adjusted-on-read-slice-152).

Both **ingest** and **CA-detection recompute** write `adj_*` columns
the same way: a small number of `compute_k_factor` calls (one per
ex-date band) plus a small number of SQL UPDATEs. Never per-bar
Python.

Algorithm (used by ingest after a chunk write, and by daemon
CA-detection when the snapshot_id mismatches):

1. Determine the time range covered by this write. For ingest, that
   is the chunk's `[from_ts, to_ts]`. For CA-detection recompute,
   that is `[min(changed_ca.ex_date), now()]` covering all stored
   bars potentially affected by the changed CAs.
2. From `ca_snapshot`, identify the ex-dates falling within the
   range plus the immediate ex-date before the range start (anchors
   the leading band). Between consecutive ex-dates, `k_factor` is
   constant.
3. For each ex-date band `[band_start, band_end)`, compute
   `k_factor_band = compute_k_factor(symbol, band_start - 1 day, ca_snapshot)`
   **once**. (`band_start - 1 day` because `compute_k_factor` looks
   for CAs strictly *after* the target date; bars on `band_start`
   itself are after that band's anchor ex-date.)
4. Issue one UPDATE per band against the appropriate data table
   (`minute_ohlcv` or `daily_ohlcv`):
   ```
   UPDATE <data_table>
   SET k_factor   = :k,
       adj_open   = open  * :k,
       adj_high   = high  * :k,
       adj_low    = low   * :k,
       adj_close  = close * :k,
       adjusted_at = now()
   WHERE symbol = :sym
     AND time >= :band_start
     AND time <  :band_end
   ```
5. After all bands, set `acquisition_state.last_adjusted_ca_snapshot_id
   = current_snapshot_id`.

Number of UPDATEs per write = number of ex-date bands intersecting
the range (typically ≤ a few for an ingest chunk, < 100 for a
multi-year CA-recompute). Rows affected per UPDATE varies; SQL
handles bulk efficiently. There is no per-bar Python loop in either
hot path.

For an ingest chunk that contains zero ex-dates (common case — most
chunks don't straddle a CA), there is exactly one UPDATE.

This is a daemon behavior. Slice 145 reopens 120's daemon code to
add it.

### Operator commands

The operator interacts with the data layer through five command
groups: the long-running daemon (which drives all unattended fetch
work), corporate-actions management, status, refetch, and audit.

#### `mt data daemon run`

```
mt data daemon run [--minute] [--daily] [--symbols X,Y,Z]
                   [--list NAME] [--max-credits N]
                   [--stop-when-done | --forever]
```

The single long-running process that drives all unattended fetch
work. Replaces the slice-145 one-shot `daemon daily` / `daemon
minute` cycles.

**Termination defaults — scoped invocations exit, bare invocations
run forever:**

| Invocation | Default behavior |
|---|---|
| `mt data daemon run --symbols SPY` | runs until SPY is fully backfilled, then exits |
| `mt data daemon run --list priority1` | runs until priority1 list is fully backfilled, then exits |
| `mt data daemon run` | runs forever (the long-running daemon) |
| `mt data daemon run --max-credits N` | runs until budget exhausted, then exits |

`--forever` and `--stop-when-done` are explicit overrides.

**Behavior:**
- Continuous loop. After one cycle finishes, immediately starts the
  next.
- Token-bucket throttling against `EODHD_PER_MINUTE_BURST` (1000
  credits/min, short-window ceiling) and `EODHD_DAILY_QUOTA` (100k
  credits/day rolling).
- Quota accounting per call type: `EODHD_EOD_CALL_COST = 1`, `EODHD_BULK_EOD_BASE_COST = 100`.
- Graceful shutdown on SIGTERM: finishes the current symbol, exits
  cleanly.
- Per-cycle progress logging: symbols processed, credits spent
  today, estimated completion.
- Single-symbol fast path: `mt data daemon run --symbols SPY`
  finishes a 22-year SPY backfill in ~90s of API time (~335
  credits) and exits.

#### Named symbol lists

The operator can define **named lists of symbols** that the daemon
(and `mt data ca update`) can be pointed at via `--list NAME`. Lists
are general-purpose: priority backfill ordering, sector slices,
watchlists, custom test sets — all the same mechanism.

**List config** at `config/symbol-lists.yaml` (or a `symbol_lists`
DB table):

```yaml
lists:
  priority1:
    description: "Hot test set — backfill before anything else"
    symbols: [SPY, QQQ, AAPL, MSFT, NVDA, GOOGL, META, TSLA, AMZN, BRK-B]
  priority2:
    description: "S&P 500 snapshot frozen at refresh time"
    source: file:config/lists/sp500-snapshot.txt
  tech-megacap:
    description: "Top tech names for sector-rotation experiments"
    symbols: [AAPL, MSFT, GOOGL, AMZN, META, NVDA, TSLA]
```

**List management:**

- `mt data lists ls` — show defined lists with member counts
- `mt data lists show NAME` — print the resolved symbol list
- `mt data lists refresh-sp500` — refresh `config/lists/sp500-snapshot.txt`
  from EODHD's `/fundamentals/GSPC.INDX` `Components` array (10 credits).
  *(Removed by slice 195, stage 5, with that snapshot file. The list `sp500` stays.)*

Lists are **operator state**, not instrument state — there is no
`priority_tier` column on `instruments`. The daemon resolves
`--list NAME` to a symbol set and filters its iteration accordingly.

#### `mt data ca` — corporate-actions management

```
mt data ca update [--since DAYS_OR_DATE] [--symbol SYMBOL | --list NAME]
mt data ca show --symbol SYMBOL [--from DATE] [--to DATE]
mt data ca list [--from DATE] [--to DATE]
```

*(Amended 2026-12-30, slice 195.)* From its stage 4 on, `ca update` reads Polygon: the
ex-dates of the last 30 days, or one symbol's full history with `--symbol`. The credit costs
below end with EODHD.

Splits and dividends from EODHD. The default action (`mt data ca
update` with no flags) is **bulk-fetch yesterday's splits +
dividends across the entire exchange** — the daily steady-state
call, 200 credits total, full universe coverage.

`ca update` shapes:

| Invocation | What it does | Cost |
|---|---|---|
| `mt data ca update` | Bulk-fetch yesterday's splits + dividends (full exchange) | 200 credits |
| `mt data ca update --since 7` | Bulk-fetch trailing 7 days, per-day | 1400 credits |
| `mt data ca update --since 2026-04-25` | Bulk-fetch from date through yesterday | 200 × N days |
| `mt data ca update --symbol AAPL` | Per-symbol full CA history backfill | 2 credits |
| `mt data ca update --symbol AAPL --since 2024-01-01` | Per-symbol with client-side post-filter | 2 credits |
| `mt data ca update --list priority2` | Per-symbol full backfill across each list member | 2 × N symbols |

**`--symbol` and `--list` are mutually exclusive.** Either modifies
the path from "bulk-by-day" to "per-symbol-by-symbol." `--since`
modifies whichever path is in effect (bulk: per-day range;
per-symbol: client-side post-filter).

**No `--type` flag** — splits and dividends always travel together
(both 100 credits, both immutable, both should be current).

**No `--date YYYY-MM-DD`** for one specific historical date — no
operator workflow needs that; `--since` and per-symbol scopes cover
the real cases.

**Replaces legacy `mt data adjustment ingest`** — the slice-127
per-symbol command becomes `ca update --symbol X [--since DATE]`.
The `adjustment` Typer sub-app has only this one command and is
deleted in slice 146.

**Verified pricing (EODHD docs, 2026-05-03):**
- `/eod-bulk-last-day/US?type=splits` — 100 credits flat, full
  exchange. Symbols filter not supported for splits/dividends.
- `/eod-bulk-last-day/US?type=dividends` — same.
- `/splits/{ticker}` — 1 credit per call. `/div/{ticker}` — 1 credit.

`mt data ca update` (no flags) typically runs once per UTC day —
either via cron/systemd timer, or as an inline once-per-day guarded
action inside the long-running daemon's main loop. Either is fine;
implementation chooses the one with lower operational surface.

New CAs in `splits`/`dividends` take effect on the next read: prices
are adjusted on read since slice 152, so nothing is recomputed. (The
CA-drift recompute this paragraph used to describe was deleted in
slice 152; see "What changed" below.)

#### `mt data status [--symbol X]`

Reads `data_status` view. Default scope: all symbols in the
instrument registry. With `--symbol`, prints one row of detail plus
the full `data_gaps` listing for that symbol. Rich table by default;
`--json` for machine consumption.

#### `mt data refetch --symbol X --from D1 --to D2`

Fetches the requested window from the configured provider in
provider-sized chunks. Per-chunk processing is specified by
`update_data_gaps` below; refetch passes `force_reset_terminal=True`
so any `PROVIDER_HOLE` or `RETRY_EXHAUSTED` rows in scope are reset
to `UNKNOWN, attempt_count=0` before re-attempting (escape valve
for terminal-state rows). After all chunks process, runs
`coalesce_data_gaps(symbol, granularity)` to merge contiguous gap
rows.

Re-adjustment of stored bars on demand is **not** an operator
command — the daemon's CA-detection mechanism (next cycle) handles
it automatically when corporate actions change.

#### `mt data audit (--symbol X | --symbols-from PATH | --all) [--from D1] [--to D2] [--tolerance EPSILON]`

  Runs Stage A and Stage B over the window:

  - **Stage A** — for each session in window, asserts
    `abs(stored adj_close - close * stored_k_factor) < tolerance`.
    Uses stored k_factor; verifies internal consistency.
  - **Stage B** — for each session in window, fetches vendor's
    `adjusted_close` for that session via the daily endpoint, computes
    `published_k = adjusted_close / close`, asserts
    `abs(stored_k_factor - published_k) < tolerance`. **One vendor
    call per symbol** (a single range-fetch over the audit window
    against the vendor's daily endpoint), not one call per session.
    For `--all` against the active US-equity registry (~13k symbols),
    this is ~13k calls — within EODHD's 100k/day quota with
    headroom but still significant. The interactive confirmation
    prompt (below) reports the symbol count and call estimate before
    proceeding.

  Trading-calendar-aware: non-trading days are SKIP, never FAIL.
  Output: one Rich table, both stages side-by-side per day.

  Scope rules:
  - `--symbol X` — single symbol, runs immediately.
  - `--symbols-from PATH` — one symbol per line, runs immediately.
  - `--all` — full instrument registry. Counts symbols, prints
    "Will audit N symbols, ~N API calls. Continue? [y/N]". Proceeds
    on y. This prevents accidental quota exhaustion.
  - No scope flag — error.

  `--tolerance` overrides the default `ADJUSTMENT_DRIFT_EPSILON`
  per-run.

#### `mt data caggs` — continuous-aggregate maintenance

*(Architecture amendment, 2026-07-20 — slices 154 and 163.)* Slice 154
shipped `mt data caggs {refresh, status}`. Slice 163 extends the group:

```
mt data caggs verify [--granularity 5m|15m|1h|4h|all] [--detail]
mt data caggs repair [--granularity ...] [--dry-run]
mt data caggs rebuild-coverage --family daily|minute --verify   # slice 175
mt data caggs repair-coverage --family daily|minute [--dry-run] # slice 175
```

`verify` is the standing **source-parity detector**: per-year (or
per-window) comparison of each cagg's `SUM(minute_count)` against the raw
bounded `COUNT(*)`. It answers question 3 of this document's Purpose ("are
the stored prices correct?") at the aggregate level — a corrupted cagg's own
bookkeeping reports healthy, so only this direct comparison can detect
silent under-materialization. `repair` is the incremental heal: a per-window
drop → force-refresh → compress sweep whose done-state is the same parity
check. **Standing rule:** after any raw chunk restructuring, run `verify`;
if parity fails, run `repair`. See slice 163 design for mechanism and
pre-flight discipline.

*(Architecture amendment, 2026-10-26 — slices 172 and 173.)* Three changes:

- **The four minute caggs project tape-eligible values, not raw OHLCV.**
  `minute_{5min,15min,hourly,4hour}_ohlcv` aggregate each minute's off-tape
  prices clamped into its eligible range (`eligible_sql`, slice 171); prices
  and volume leave out minutes whose four prices are all marked, and
  `minute_count` still counts every minute, so coverage, accounting and
  `verify` keep their meaning. A bucket of only marked minutes keeps a row
  with NULL prices and volume. Slice 172 built them beside the old ones as
  `_next`; migration 064 (slice 173) renamed them in and dropped the raw set.
  `minute_coverage` sits on the eligible 4h rollup.
- **`get_minute_data` and `/api/v1/bars` default to `prints=eligible`** at
  every granularity. Raw prints (`prints=all`) are served at 1m only; the
  rollup read leaves out NULL-price buckets.
- **`verify` stays the count-parity detector.** It cannot see a rollup whose
  definition drifts from the eligible 1m path, so `mt data health` has a
  `value parity` check: over the judged session's ET day, every 5m rollup row
  of the symbol with the most marked minutes equals the 1m bars rolled up
  again from the same rendered expressions, every column compared.

### Gap function (the core invariant)

The gap state in `data_gaps` is maintained by two pure functions plus
one transactional writer. All three are specified concretely; nothing
hand-waved.

#### `compute_missing_ranges(symbol, granularity, from_ts, to_ts) -> list[GapRange]`

Pure function. Reads `trading_calendar`, `instruments`, and the data
table (`daily_ohlcv` or `minute_ohlcv`). Returns missing session ranges
within `[from_ts, to_ts]`, normalized as `[session_open_utc,
session_close_utc]` per session.

Algorithm:

1. From `instruments`, get the symbol's effective lifecycle dates:
   `effective_start = COALESCE(first_listing_date, first_data_date)`
   and `effective_end = delisted_date` (NULL for active symbols).
   If `from_ts < effective_start`, raise `from_ts` to
   `effective_start`. If `effective_end IS NOT NULL AND
   to_ts > effective_end`, lower `to_ts` to `effective_end`. Return
   empty if range is empty after clamping. (Symbols with both
   `first_listing_date` and `first_data_date` NULL — neither Finnhub
   nor backfill has populated them — cannot have ranges computed
   and return empty; slice 145's status surfaces them as STALE.)
2. From `trading_calendar`, get all sessions in the (clamped) range
   for the symbol's exchange as an **ordered list** of trading dates
   `[T_1, T_2, ..., T_n]`.
3. From the data table, get the set of `date(time)` for stored bars
   in the (clamped) range: `stored_dates`.
4. Walk the ordered list. For each `T_i`, compute
   `is_missing = T_i NOT IN stored_dates`. Start a new range when
   `is_missing` becomes true; close the range when it becomes false
   (or the list ends). The result is a list of contiguous runs of
   missing trading sessions.
5. Friday-missing + weekend + Monday-missing produces a single range
   from Friday to Monday because Friday and Monday are adjacent in
   the ordered trading-session list (the weekend is not in the list
   to begin with).
6. For each range, return `(symbol, granularity,
   session_open_utc(T_first), session_close_utc(T_last))`.

`HOLIDAY`, `PRE_LISTING`, `DELISTED` are excluded by construction —
step 1 handles `PRE_LISTING`/`DELISTED`; step 2 only returns trading
sessions, so `HOLIDAY` cannot appear in the ordered list.

#### `update_data_gaps(symbol, granularity, from_ts, to_ts, fetch_status_for_unfilled)` — transactional writer

Runs in a single transaction. Acquires PostgreSQL advisory lock on
`(symbol, granularity)` for the duration. Concurrent callers serialize
on the same scope; disjoint scopes proceed in parallel.

Function signature:

```
update_data_gaps(symbol, granularity, from_ts, to_ts,
                 fetch_status_for_unfilled,
                 force_reset_terminal=False)
```

`force_reset_terminal` is set by `mt data refetch` (operator-driven)
to clear `PROVIDER_HOLE` and `RETRY_EXHAUSTED` rows in scope before
re-attempting. The daemon never sets this flag.

Algorithm:

1. **Snapshot prior state**. `prior_rows = SELECT gap_start, gap_end,
   fetch_status, attempt_count FROM data_gaps WHERE symbol = X AND
   granularity = G AND gap_start <= to_ts AND gap_end >= from_ts`.
   Read into memory as a list. This survives the delete in step 2.
2. **Force-reset terminal rows (if flagged)**. If
   `force_reset_terminal=True`, set every prior row whose
   `fetch_status IN ('PROVIDER_HOLE', 'RETRY_EXHAUSTED')` to logical
   state `attempt_count = 0, fetch_status = UNKNOWN` in the
   in-memory snapshot before step 4 consults it. Carry-forward at
   step 4 then sees `UNKNOWN` rather than the terminal status,
   preserving the operator's intent to re-attempt.
3. **Delete contained rows**. `DELETE FROM data_gaps WHERE symbol
   = X AND granularity = G AND gap_start >= from_ts AND gap_end <=
   to_ts`, except `PROVIDER_HOLE` and `RETRY_EXHAUSTED` rows. Handles
   partial-fill splitting: a 30-day gap whose middle 10 days got filled
   has its original row deleted, and step 5 inserts the head and tail as
   two new rows.
4. **Compute new ranges**. `new_gaps = compute_missing_ranges(symbol,
   granularity, from_ts, to_ts)`.
5. **Insert with carried-forward attempt_count**. For each `new_gap`:
   - Find any prior row (from the post-reset snapshot) whose
     `[gap_start, gap_end]` overlaps `new_gap`. If the matched
     prior's `fetch_status` matches `fetch_status_for_unfilled`,
     take the maximum `attempt_count` among matching prior rows;
     otherwise treat as a first attempt.
   - INSERT new row with `last_attempt_ts = now()` and
     `attempt_count = max_prior_count + 1` if a matching prior row
     existed, else `1` (this is the first attempt).
6. **Promote to RETRY_EXHAUSTED**. After insert, for any newly-
   inserted row with `fetch_status = FAILED_RETRYABLE` and
   `attempt_count >= MAX_RETRY_COUNT`, update `fetch_status` to
   `RETRY_EXHAUSTED`. The row stays; the operator decides whether to
   retry it via `mt data refetch` (which calls back in with
   `force_reset_terminal=True`).
7. **Update acquisition_state**. Set `last_attempt_ts = now()` and
   `last_attempt_outcome` to the caller's outcome. (No retry_count;
   per-gap counts live in `data_gaps`.)

`fetch_status_for_unfilled` is determined by the caller per the
`last_attempt_outcome` mapping table:

| `last_attempt_outcome` | `fetch_status_for_unfilled` |
|---|---|
| `success` | (no unfilled rows; range is covered) |
| `partial` | `UNKNOWN` (caller will retry the unfilled portion) |
| `empty` | `PROVIDER_HOLE` |
| `transient_failure` | `FAILED_RETRYABLE` |

A prior `PROVIDER_HOLE` row whose range is overlapped by a new fetch
returning bars is *replaced* by `success` — the bars now exist. We do
not preserve `PROVIDER_HOLE` against evidence to the contrary. A prior
`PROVIDER_HOLE` whose range still has no bars after the new fetch
keeps `PROVIDER_HOLE` (attempt_count carries forward unchanged — we
don't reattempt confirmed holes).

#### `coalesce_data_gaps(symbol, granularity)` — post-refetch cleanup

Holds the advisory lock on `(symbol, granularity)` for its duration.

Single-pass, sorted-list, accumulator algorithm. **O(n)** in the
number of gap rows.

Two `data_gaps` rows A (preceding) and B are **adjacent** iff:
- `A.fetch_status == B.fetch_status` (mixed-status rows never merge —
  `PROVIDER_HOLE` next to `UNKNOWN` are semantically different).
- `next_trading_session_after(A.gap_end) == B.gap_start` —
  i.e. B's first session is exactly the next trading session after
  A's last. This is a single function call, not an iteration over
  candidate sessions.

`compute_missing_ranges` produces non-overlapping, calendar-correct
ranges by construction (it walks the ordered trading-session list
and groups consecutive missing ones). After every
`update_data_gaps` write, ranges within a scope are correct. The
only reason adjacent same-status rows can exist is that
`update_data_gaps` operates on bounded sub-ranges (chunks); rows
from successive chunks may abut. `coalesce` merges them.

Algorithm:

1. `rows = SELECT * FROM data_gaps WHERE symbol=:s AND
   granularity=:g ORDER BY gap_start`. Single query.
2. Walk `rows` once with an accumulator `current`:
   - Initialize `current = rows[0]`.
   - For each subsequent `r in rows[1:]`:
     - If `current` is adjacent to `r` (per definition above), set
       `current.gap_end = r.gap_end`, carry forward
       `last_attempt_ts = MIN(current, r)` and
       `attempt_count = MAX(current, r)`.
     - Else, emit `current` to the output list, set `current = r`.
   - After the loop, emit `current`.
3. If the output list is unchanged from `rows`, no writes — early
   return.
4. Otherwise: `DELETE` all rows for the scope, `INSERT` the merged
   set in one statement. Single transaction.

Idempotent: re-running on already-coalesced state walks the list,
finds no merges, and exits without writes. O(n) per call.

#### Concurrency

`update_data_gaps` and `coalesce_data_gaps` both acquire a PostgreSQL
advisory lock keyed on `(symbol, granularity)` for the duration of
their work. Daemon, refetch, and backtest are all callers; the lock
serializes them on the same scope. Disjoint scopes proceed in
parallel.

**Daemon lock discipline (deadlock-free by construction):** The
daemon holds **at most one (symbol, granularity) lock at any time**.
Its main loop is:

```
for (symbol, granularity) in scheduled_work:
    acquire_lock(symbol, granularity)
    try:
        do_work(symbol, granularity)   # update_data_gaps and friends
    finally:
        release_lock(symbol, granularity)
```

The daemon never holds two locks simultaneously, so it cannot block
on its own lock acquisition. This is a design constraint, not an
emergent property — slice 145's daemon implementation must enforce
it.

**Backtest lock discipline:** A backtest may need locks on many
`(symbol, granularity)` scopes simultaneously. It acquires them in
a deterministic sorted order (by `(symbol, granularity)`) so that
two concurrent backtests cannot deadlock each other. Combined with
the daemon's one-lock-at-a-time rule, no daemon-vs-backtest deadlock
is possible: at any instant the daemon holds at most one lock, and
a backtest waiting on that lock will eventually proceed when the
daemon releases.

*(Amended 2026-12-26, slice 180.)* A minute session is published for all symbols in one
transaction. It takes one key of its own (`MINUTE_PUBLISH_LOCK_KEY`, 180_000_001)
exclusively, and every `(symbol, 'minute')` lock first takes that key shared. So the daemon
still holds one symbol lock. The off-tape sweep, which takes no symbol lock, takes the key
shared too. So publishing excludes all other minute writers.

Backtests trigger an `update_data_gaps` recompute (within their
held lock) if `data_gaps` is older than `MAX_GAP_STALENESS` for the
scope, then read `data_gaps` and release. See Backtest contract
below.

In single-operator practice, contention is rare — daemon processes
symbols one at a time, refetch operates on the operator's named
symbol, backtests operate on a declared scope. The lock is cheap
when uncontended and correct when contended.

### Backtest contract

A backtest declares a window and a symbol set, then verifies its data
scope before reading bars.

Three policies, default **strict**:

- `strict` — any gap row in scope causes the backtest to halt with
  an error listing the missing ranges.
- `skip-and-mark` — proceed without the missing bars; result includes
  metadata enumerating skipped ranges.
- `forbid-symbol` — drop symbols with any gap in window from the
  candidate universe before running.

The backtest uses `read_data_gaps_consistent_for(symbols, window)`,
specified as:

1. Acquire advisory lock on `(symbol, granularity)` for each symbol
   in scope (acquired in sorted order to prevent deadlock).
2. For each symbol, check `acquisition_state.last_attempt_ts`
   against the symbol's window end. If the most recent gap-state
   write is older than `MAX_GAP_STALENESS` (default 5 min), call
   `update_data_gaps(symbol, granularity, window_start, window_end,
   UNKNOWN)` to refresh — the writer reads current bars and
   recomputes gap rows under the same lock.
3. Read all `data_gaps` rows for `(symbol, granularity)` whose
   `[gap_start, gap_end]` intersects `window`.
4. Release locks.
5. Return the gap rows as a structured result.

After reading, the backtest applies its policy:
- `strict` — any gap row in scope causes immediate halt with an
  error listing the missing ranges.
- `skip-and-mark` — proceed without the missing bars; result
  includes metadata enumerating skipped ranges.
- `forbid-symbol` — drop symbols with any gap in window from the
  candidate universe before running.

The shared `data_gaps` table is the source of truth for both daemon
and backtest. There is no separate ephemeral gap representation.
The advisory lock ensures the daemon and backtest never observe a
partially-written gap state. Concurrent backtests over disjoint
scopes proceed in parallel.

The daemon also recomputes after every ingest, but the backtest does
not trust that — its own staleness check and conditional recompute
is part of the contract.

## Backfill behavior

### Daily

Two paths:

**Backfill path** (cold start or `mt data refetch`): one call per
symbol via `/eod` with `output_size=full`. Provider returns full
history. Store everything. Populate
`instruments.first_data_date = MIN(date)` of returned bars (one-time
on first successful backfill). For symbols on the EODHD delisted list
(`instruments.delisted_at_eodhd = true`), populate
`instruments.delisted_date = MAX(date)` of returned bars. Call
`update_data_gaps(symbol, 'daily', first_data_date, target_end,
fetch_status_for_unfilled)` per the outcome mapping. If any sessions
in the range are missing in the store, they become gap rows.

*(Amended 2026-12-31, slice 195.)* The steady-state path below is replaced for stocks. The
daily pass reads whole sessions from Polygon (`daemon/market_days.py`): all sessions still
owed, newest first within a limit per pass, and the trailing sessions again. The table
`daily_session_reads` records which sessions were answered; a session is recorded only after
its bars are stored for every stock. A stock absent from an answered session gets a
`PROVIDER_HOLE`. The per-symbol path remains for the history of a new stock and for
`mt data pull 1d`. The bulk call to EODHD is gone.

**Steady-state path** (daily daemon cycles after initial backfill is
done): the *target* steady-state is a single
`/eod-bulk-last-day/US` call per cycle (one 100-credit call covers
the whole exchange in a single response, instead of ~13,000
individual `/eod` calls). The bulk response is iterated to write
yesterday's bar (or the most recent completed session's bar) for
every symbol present. Per-symbol `update_data_gaps` runs over the
cycle's range only.

The bulk endpoint returns rows for symbols not in our `instruments`
table; these are silently dropped. It does not return rows for
delisted-after-the-cycle symbols; those naturally accumulate gaps in
`data_gaps` until either the next universe rebuild marks them
`delisted_at_eodhd` or operator manual intervention.

**Implementation note (2026-05-03):** The bulk-EOD steady-state path
was originally bundled into slice 146 but was split out to slice 152
because its mode-selection edge cases (newly-added symbols mid-day,
mixed-mode cycles when only some scope members are caught up,
bulk-response routing into the per-symbol band-write path) deserve
their own design pass. Slice 146 ships the long-running daemon, named
lists, `mt data ca`, and CA-drift recompute on top of slice 145's
per-symbol `/eod` daily path. At ~13k symbols × 1 credit/call =
~13k credits/day, per-symbol steady-state is comfortably under the
100k/day quota — the bulk switch is a quota optimization, not a
correctness requirement. Slice 152 lands the bulk-EOD switch and at
that point per-symbol `/eod` becomes used **only** for backfill and
refetch, matching the target steady-state described above.

### Minute

*(Replaced 2026-12-26 by slice 180; see "Minute bars from trades" below. The loop described
here fetched EODHD's bars per symbol and is removed with that fetch.)*

Most-recent-chunk-first loop, driven by `data_gaps`:

1. Compute target window: `[max(first_trade_date, today - history_months), most_recent_completed_session_close_utc]`.
2. Initial recompute: `update_data_gaps(symbol, 'minute', target_start, target_end, UNKNOWN)`.
   This writes one row per missing session-range in the window.
3. Loop: pick the most recent **actionable** gap (see below),
   determine the provider-sized chunk covering it, fetch.
4. Process per chunk: store bars, call `update_data_gaps` for the
   chunk's range with the appropriate `fetch_status` for the outcome.
5. Continue until no actionable gaps remain.
6. After loop: `coalesce_data_gaps`.

**Actionable gap** = `fetch_status IN ('UNKNOWN', 'FAILED_RETRYABLE')`.
- `UNKNOWN` means we haven't tried this range yet.
- `FAILED_RETRYABLE` means we tried, hit a transient error, and have
  not yet exhausted retries (`attempt_count < MAX_RETRY_COUNT`).
  `update_data_gaps` automatically promotes a row to
  `RETRY_EXHAUSTED` when its retry count hits the cap.
- `PROVIDER_HOLE` is **not** actionable — vendor confirmed empty.
  The daemon does not retry these. (Operator can manually trigger
  retry via `mt data refetch`, which resets the rows to `UNKNOWN`.)
- `RETRY_EXHAUSTED` is **not** actionable — too many transient
  failures. Operator decides whether to manually `mt data refetch`
  (which resets to `UNKNOWN, attempt_count = 0`) or accept the gap.

Provider-sized chunk: `provider_max_chunk_days` for the configured
provider (e.g. 120 for EODHD minute). The fetch range is
`[max(gap_start, gap_end - provider_max_chunk_days),
gap_end]` so we always fetch the most recent chunk-sized slice of
the gap first.

Steady state: `data_gaps` contains only `PROVIDER_HOLE` and
`RETRY_EXHAUSTED` rows (terminal states). Daemon checks once per
cycle whether the most recent expected session is missing and
fetches it. Manual retry via `mt data refetch` is the escape valve
for terminal-state rows.

This is a new daemon behavior introduced by this initiative. Slice 145
reopens 120's daemon code to add it.

## Universe at time T

Derived from `instruments` table lifecycle. No new table.

`instruments` carries three date columns relevant to point-in-time
queries:

- `first_listing_date` — IPO date when known (Finnhub-sourced).
  Authoritative when populated; NULL when Finnhub didn't return one.
- `first_data_date` — earliest date for which we have a stored
  daily bar from EODHD. Practical lower bound on what we can serve
  for a backtest.
- `delisted_date` — last date for which we have a stored daily bar
  for symbols where `delisted_at_eodhd = true`. Practical upper
  bound for delisted symbols. NULL for active symbols.

```
symbols_active_on(date D) =
  SELECT symbol FROM instruments
  WHERE COALESCE(first_listing_date, first_data_date) <= D
    AND (delisted_date IS NULL OR delisted_date > D)
```

`COALESCE(first_listing_date, first_data_date)` falls back to the
data-derived earliest date when Finnhub didn't supply an IPO date.
This is honest about what we know: the IPO date if available, else
"the earliest date we have data for."

Survivorship-bias-free by construction. Backtests filter their
candidate universe through this query before requesting bars.

Index-membership-at-time-T (e.g. "what was in SP500 on 2024-03-15") is
out of scope until needed — that requires vendor index-constituents
data and a separate slice. When it lands, `mt data audit --group SP500`
becomes natural.

## Constants

Defined once, in `manta_trading.constants` or equivalent. Referenced
by every module that needs them.

*(Architecture amendment, 2026-09-12 — slice 922.)* Two constants were
removed: `DAILY_STALENESS_THRESHOLD` and `MINUTE_STALENESS_THRESHOLD`. The
`STALE` verdict they governed now reads the last recorded universe walk
instead (see the amendment under *Health rules*), so they had no remaining
consumer. `LATE_BAR_GRACE_PERIOD` below is unaffected and still renders the
`target_end` grace in the same view.

```
ADJUSTMENT_DRIFT_EPSILON = 1e-6   -- absolute, in price units
                                  -- used by Stage A and Stage B audit

MAX_RETRY_COUNT          = 5      -- transient_failure retries before
                                  -- fetch_status promotes to RETRY_EXHAUSTED

-- DAILY_STALENESS_THRESHOLD and MINUTE_STALENESS_THRESHOLD were DELETED
-- by slice 922; see the amendment under Health rules. STALE is now
-- measured from pass_runs.walk_anchor_at, not a fixed interval.

DAILY_HISTORY_MONTHS  = unbounded  -- full provider history

-- Minute history has no month-count constant and no setting (slice 180).
-- Minutes are built from ALPACA_MINUTE_FIRST_SESSION (2023-06-20) on;
-- older sessions keep EODHD's bars, back to 2004.

LATE_BAR_GRACE_PERIOD = 30 minutes  -- absorbs vendors that publish
                                    -- last bars of a session shortly
                                    -- after close; affects target_end
                                    -- of `data_status` view

MAX_GAP_STALENESS     = 5 minutes   -- backtests trigger an
                                    -- update_data_gaps recompute when
                                    -- prior gap-state write is older
                                    -- than this

-- Cagg-backed data_status coverage (slice 167).
MINUTE_COVERAGE_VIEW = "minute_coverage"
DAILY_COVERAGE_VIEW  = "daily_coverage"
    -- The two continuous aggregates the `data_status` view reads instead
    -- of scanning raw. minute_coverage is hierarchical (derives from
    -- minute_4hour_ohlcv); daily_coverage reads raw daily_ohlcv directly,
    -- which is why daily timestamps in `data_status` stay exact while
    -- minute first/last are truncated to the 4-hour parent bucket start.

COVERAGE_BUCKET_INTERVAL = 7 days   -- was 365 days; see slice 169 amendment
    -- time_bucket width for both coverage caggs. Sized so bars_summary
    -- groups a bounded number of rows rather than scanning 4.4 billion raw
    -- rows, which is what held the full-universe data_status read at 7.8 s.
    -- Grouping at this size stays well inside the NFR *regardless of the
    -- parent cagg's chunk count* — the durability argument for the
    -- hierarchical structure.
    -- A timedelta, not a calendar year: time_bucket takes a fixed-width
    -- interval and these buckets are a bookkeeping device, not a reporting
    -- calendar. This width sets a hard floor on the refresh policies'
    -- start_offset (see COVERAGE_REFRESH_MIN_WINDOW_BUCKETS) — narrowing it
    -- relaxes that floor.
    --
    -- *(Architecture amendment, 2026-08-13 — slice 169.)* Narrowed from
    -- 365 days. The original width made the refresh policy structurally
    -- unable to materialize the head: a policy window is truncated to whole
    -- buckets, so with a year-wide bucket the open bucket was dropped from
    -- every refresh and written only once, at cagg creation. Measured on
    -- prod 2026-08-11, both coverage caggs were pinned at 2025-12-26 while
    -- raw ran to 2026-08-07.
    -- The open bucket is still never refreshed while open — nothing changes
    -- that — so the width now sets the WORST-CASE COVERAGE LAG directly:
    --     worst-case lag = COVERAGE_BUCKET_INTERVAL + end_offset
    -- At 7 days that is 7 d 4 h, down from up to a full year.
    --
    -- *(Architecture amendment, 2026-08-14 — slice 169 Task B.)* The width is
    -- 7 days, MEASURED, superseding this block's earlier 30-day working
    -- assumption. Row count scales as 1/width; measured actuals on a
    -- prod-shaped database (12,040 daily symbols over 1962-2026; 5,871 minute
    -- symbols over 2004-2026, non-uniform listing dates):
    --     width   minute_coverage   daily_coverage
    --      365 d       ~15 k (measured, slice 167)
    --       30 d      708,568         3,914,188
    --        7 d    3,019,870        16,742,957
    -- The ~15k figure this block previously cited was a measured actual for
    -- the 365-day width and no longer applies. Read cost is linear in these
    -- rows and SATURATES AT ONE PARALLEL WORKER (measured flat from 1 to 16),
    -- so this is a straight volume trade, not a parallelism cliff.
    -- 7 days was chosen over 30 despite costing ~3.5x on the interactive path
    -- because ~99% of that cost is the unfiltered health-count scan (issue
    -- #16), which is a separate, already-planned fix -- whereas the width is
    -- structural and changing it later is a full drop/rebuild.
    -- The NFR gate is the full-universe data_status read, not the
    -- bars_summary CTE in isolation. NOTE (issue #17): the NFR as written
    -- ("SELECT count(*) FROM data_status") is a query no caller issues and
    -- understates real cost; it needs restating against a real read shape.

COVERAGE_SOURCE_TABLE = {minute_coverage: minute_ohlcv,
                         daily_coverage:  daily_ohlcv}
    -- The table each coverage cagg's freshness is measured against, supplied
    -- to slice 168's assert_cagg_fresh through its source_table seam.
    -- GRANULARITY_SOURCE maps granularities to base hypertables and has no
    -- entry for these caggs; the coverage caggs are not a granularity, so
    -- the seam is used rather than widening that map.
    -- Both entries are RAW hypertables, including the hierarchical minute
    -- one. Mechanically, _raw_max probes max(time) and a cagg's time column
    -- is time_bucket, so a cagg source cannot be probed. Substantively, an
    -- operator needs to know how far coverage trails *reality*, not an
    -- intermediate — measuring against raw makes the verdict cover the whole
    -- two-hop chain. A stalled parent would otherwise leave minute_coverage
    -- looking fresh while data_status reported months-old coverage.

COVERAGE_REFRESH_MIN_WINDOW_BUCKETS = 2
    -- TimescaleDB rejects a policy unless
    -- start_offset - end_offset >= this * bucket ("policy refresh window
    -- too small"). A refresh only re-materializes buckets *fully contained*
    -- in the window, so a narrower window can slide into a position that
    -- fully contains nothing and silently refresh zero rows. Measured on
    -- TimescaleDB 2.21.3 with a 365-day bucket and 4 h end_offset: 730 days
    -- rejected, 731 accepted. A constant so the constants test asserts the
    -- real engine constraint, and so changing COVERAGE_BUCKET_INTERVAL fails
    -- at test time rather than at migration time.
    --
    -- *(Architecture amendment, 2026-08-14 — slice 169.)* Re-verified at the
    -- narrowed width on TimescaleDB 2.29.1, 7-day bucket, 4 h end_offset:
    -- 14 days REJECTED, 14 days 4 hours accepted. Note what that pins down --
    -- the floor is on the WINDOW (start_offset - end_offset), so the smallest
    -- usable start_offset is 2*bucket + end_offset, NOT 2*bucket. Slice 169
    -- initially set 14 days and the constants test caught it before it
    -- reached a database, which is exactly the job this constant exists for.

MINUTE_COVERAGE_REFRESH_START_OFFSET = 365 days   -- measured, not the floor
MINUTE_COVERAGE_REFRESH_END_OFFSET   = 4 hours    -- one parent bucket
MINUTE_COVERAGE_REFRESH_SCHEDULE_INTERVAL = 1 hour
DAILY_COVERAGE_REFRESH_START_OFFSET  = 365 days
DAILY_COVERAGE_REFRESH_END_OFFSET    = 1 hour
DAILY_COVERAGE_REFRESH_SCHEDULE_INTERVAL  = 1 hour
    -- Refresh policies for the two coverage caggs (migrations 047/052).
    -- MAX_COVERAGE_SOURCE_STALENESS below caps the staleness budget; that
    -- cap was load-bearing when start_offset was 750 days and remains the
    -- ceiling term in the per-view budget.
    --
    -- *(Architecture amendment, 2026-08-14 — slice 169 D4a.)* start_offset
    -- was 750 days on BOTH views. That value was FORCED by the 365-day
    -- width's 731-day engine floor, not independently motivated, so
    -- narrowing the bucket left it a leftover rather than a constraint.
    -- Leaving it would not have been neutral: both hourly policies had been
    -- successful no-ops since creation, so after the repair they begin doing
    -- real work every hour -- a 750-day window over 12,040 daily and 5,871
    -- minute symbols, on a host that also runs the daemon. A policy that
    -- overruns its schedule interval re-creates the perpetually-behind head
    -- slice 169 exists to fix.
    -- THAT WORRY WAS MEASURED AND DOES NOT BIND. Policy run cost vs
    -- start_offset at the 7-day width, with real invalidations seeded before
    -- each run (a quiescent database refreshes nothing, so the earlier flat
    -- 0.023 s reading proved nothing):
    --     start_offset   head-only   deep backfill
    --         16 d        0.058 s       0.064 s
    --         90 d        0.063 s       1.028 s
    --        180 d        0.065 s       1.934 s
    --        365 d        0.067 s       3.588 s
    --        750 d        0.072 s       5.400 s
    -- head-only is the STEADY STATE (daemon appends recent bars, dirtying
    -- only the open bucket) and is FLAT across a 47x window increase --
    -- invalidation tracking makes window size nearly free when only the head
    -- is dirty. The deep-backfill column dirtied 500 symbols at ~20 scattered
    -- points across the WHOLE window; even that costs 0.1% of the 1-hour
    -- schedule interval at 365 days.
    -- 365 days is therefore chosen by MEASURED COST, not by the engine floor
    -- (14 d 4 h). The floor is not free: start_offset also bounds how far
    -- back a deep backfill can be healed by the scheduled policy, and at 9 ms
    -- of steady-state cost there is no reason to buy a two-week horizon when
    -- a one-year horizon costs the same. 750 d rejected -- double the
    -- deep-backfill cost for no practical gain.
    -- STRANDING BOUNDARY: a refresh policy never revisits data older than
    -- start_offset, so a backfill or restatement older than ~1 year (was
    -- ~2 years at 750 d) is never counted by the policy. assert_cagg_fresh
    -- compares EDGES, so it cannot see that hole in the middle.
    -- *(Architecture amendment, 2026-11-25 — slice 175, issue #18.)* That
    -- stranding is now detected and repaired: `mt data caggs
    -- rebuild-coverage --verify` compares each coverage cagg per window with
    -- its source over the history older than the policy window, `mt data
    -- health` judges the same thing hourly (`coverage parity minute|daily`),
    -- and `mt data caggs repair-coverage --family F` refreshes only the
    -- PENDING windows. See "Coverage cagg parity (slice 175)" below.
    -- Measured on a quiescent host; part 2 (Task G) confirms under live
    -- ingest.
    --
    -- *(Architecture amendment, 2026-08-13 — slice 169.)* This block
    -- previously stated that coverage "trails raw ingest by at most the
    -- two-hop refresh interval." THAT WAS WRONG, and was wrong from slice
    -- 167 onward: it bounds only *closed* buckets. The open bucket is never
    -- re-materialized while open, so the real bound adds a full
    -- COVERAGE_BUCKET_INTERVAL (see that constant's amendment above).
    -- Migration 048's COMMENT ON VIEW rendered the same wrong formula from
    -- the schedule intervals alone — "2 hours total" against a real bound of
    -- months on prod — and slice 169 corrects the formula, not just the
    -- numbers. The two-bucket floor also moves with the width; it is
    -- asserted from the constants rather than restated here.

-- Cagg freshness assertion for derived-data readers (slice 168).
MAX_COVERAGE_SOURCE_STALENESS = 1 day
    -- Ceiling on how far a continuous aggregate may lag its raw source
    -- before a reader refuses to trust it. REQUIRED, not belt-and-braces:
    -- the staleness budget is min(start_offset, this) + end_offset, and
    -- without the ceiling the daily caggs' 21/90/270-day start_offsets
    -- would let a daily cagg stalled 100 days pass every
    -- start_offset-relative check. One ceiling serves both the acquisition
    -- path (build_minute_coverage_index) and 167's status path. Matches
    -- MINUTE_STALENESS_THRESHOLD's convention and sits a full refresh cycle
    -- above every minute policy's 1-day start_offset, so it never fires on
    -- a healthy cagg.
    --
    -- Bucket width is NOT part of the budget. The raw edge is bucketed to
    -- the cagg's own grid before comparison, so the structural offset
    -- cancels exactly. Measured on prod 2026-07-26 before that fix, healthy
    -- caggs read as 4d / 42d / 72d "behind" purely from bucket width.
    --
    -- *(Architecture amendment, 2026-08-13 — slice 169.)* That cancellation
    -- holds only while the cagg's HEAD BUCKET IS MATERIALIZED. It is not
    -- universal: a refresh policy's window is truncated to whole buckets, so
    -- a cagg whose bucket is large relative to its offsets never
    -- materializes its open bucket, and the "structural offset" stops being
    -- symmetric — the cagg sits at the last CLOSED bucket while raw is
    -- bucketed to the OPEN one, leaving a permanent one-bucket lag.
    -- THE BUDGET IS THEREFORE PER-VIEW. The seven pre-167 caggs keep the
    -- formula above (their buckets are small relative to their offsets, so
    -- the open bucket is always inside the refresh window and the
    -- cancellation genuinely holds). The two COVERAGE caggs add a
    -- COVERAGE_BUCKET_INTERVAL term, resolved per view alongside
    -- COVERAGE_SOURCE_TABLE. Without it the generic check fires permanently
    -- on both. See the COVERAGE_BUCKET_INTERVAL amendment above.

-- *(Architecture amendment, 2026-08-14 — slice 169.)* The two derived values
-- below were previously stated only in prose. They are the thresholds an
-- operator's staleness banner actually fires on, so they belong in the
-- constants block. BOTH ARE DERIVED, never chosen: they move with
-- COVERAGE_BUCKET_INTERVAL by construction, and unit tests assert the
-- derivation so neither can be hand-edited back to a literal.

COVERAGE_CONTENT_STALENESS = COVERAGE_BUCKET_INTERVAL + max(end_offset)
                           = 7 days 4 hours
    -- How far a coverage cagg's CONTENT edge (max(last_bucket), no bucket
    -- alignment) may trail max(time) on its raw source before
    -- check_coverage_freshness reports stale. Slice 187 D6 introduced the
    -- check; slice 169 D3 re-derived the threshold.
    -- The pre-169 value (MAX_COVERAGE_SOURCE_STALENESS + end_offset =
    -- 1 d 4 h) omitted the bucket-width term and was therefore UNREACHABLE at
    -- any width compatible with slice 167's purpose — a ~1-day bound needs a
    -- ~1-day bucket, which puts daily_coverage near 280 M rows. It fired
    -- permanently, and a permanently-firing signal is indistinguishable from
    -- a broken one. Widening it to describe the guarantee the architecture
    -- actually provides is a correction, not a loosening: a genuine stall
    -- still exceeds one bucket width and still fires.

COVERAGE_BUCKET_LAG_BUDGET = {minute_coverage: 8 days 4 hours,
                              daily_coverage:  8 days 1 hour}
    -- Per-view override of the GENERIC bucket-lag budget (D3a), resolved by
    -- cagg_freshness._resolve_threshold. Each entry is
    -- COVERAGE_BUCKET_INTERVAL + min(start_offset,
    -- MAX_COVERAGE_SOURCE_STALENESS) + end_offset.
    -- Views with no entry — including all seven pre-167 caggs — fall through
    -- to the unchanged generic formula, so they are untouched BY
    -- CONSTRUCTION rather than by intent. A regression test asserts that
    -- directly.
    -- Note the budgets do NOT move when start_offset does:
    -- MAX_COVERAGE_SOURCE_STALENESS caps that term, so the 750 -> 365 day
    -- change left both at 8 days. That ceiling is the reason widening the
    -- refresh window cannot loosen the staleness guard.

CAGG_FRESHNESS_CACHE_TTL = 60 seconds
    -- TTL for the process-local assert_cagg_fresh verdict cache (D6). Two
    -- orders of magnitude below MAX_COVERAGE_SOURCE_STALENESS, so a cached
    -- verdict can never mask a lag the uncached check would catch. Stale
    -- verdicts cache on the same terms as fresh ones — the cache never
    -- converts a refusal into a pass. Not for maintenance decisions:
    -- cagg_repair.preflight() stays uncached and always probes.

CAGG_FRESHNESS_PROBE_STATEMENT_TIMEOUT = 10s
    -- statement_timeout for the freshness catalog read and the two max()
    -- edge probes. A small multiple of measured cost (0.37-2.14 s/cagg on
    -- prod). Plain SET, never SET LOCAL: under autocommit each statement is
    -- its own transaction, so SET LOCAL is discarded and the timeout would
    -- silently stay 0 (unlimited). On timeout the check degrades to a
    -- refusal (PROBE_FAILED) rather than stalling the reader.
    --
    -- *(Architecture amendment, 2026-08-14 — slice 169 D3b/Task B.)* Slice 169
    -- perturbs this path: the CONTENT-edge probe reads max(last_bucket), a
    -- plain aggregate column rather than a time_bucket, so it is NOT
    -- chunk-excludable, over caggs that grow ~1,100x at the narrowed width.
    -- MEASURED at the selected 7-day width on a prod-shaped database
    -- (12,040 daily / 5,871 minute symbols over prod's real spans):
    --     minute_coverage  0.068 s     daily_coverage  0.220 s
    -- i.e. worst case 2% of the 10 s budget, ~45x margin. Also measured at
    -- 30 d (0.076 s) and 90 d (0.040 s); the probe was never the binding
    -- constraint at any candidate width.
    -- D3b's rule stands for future changes: a width that pushes this NEAR the
    -- budget is REJECTED ON NFR GROUNDS, not accommodated by raising the
    -- timeout — that constant is a bound on reader latency, and widening it
    -- trades a refusal for a stall on every status read. Re-checkable via
    -- test/load/test_169_coverage_freshness_probe_nfr.py, which asserts a
    -- 25% ceiling rather than a bare "under 10 s".

EODHD_DAILY_QUOTA           = 100_000  -- credits/day rolling cap
EODHD_PER_MINUTE_BURST      = 1_000    -- credits/min short-window ceiling
EODHD_EOD_CALL_COST         = 1        -- credits per /eod call
EODHD_BULK_EOD_BASE_COST    = 100      -- credits per /eod-bulk-last-day call
                                       -- (full exchange; +1/symbol if symbols
                                       -- filter used; symbols filter NOT
                                       -- supported for splits/dividends)
```

CLI overrides where applicable (`--tolerance`, etc.) are explicit.

## Migration from current state

Current state has:
- 61.8M minute_ohlcv rows for 660 symbols (uneven, partly AV-era)
- 13k daily symbols (varying coverage)
- Old `acquisition_state` with `last_success_ts` and provider tags
  that conflated ingest-source with responsibility-going-forward
- `coverage_gaps` table from slice 128 (orphan after this redesign)
- `instruments` table populated from AV's universe (~8k active
  symbols, no delisted, no listing dates, no type metadata beyond
  `equity`)

Migration is **rebuild universe, then wipe and refetch**, with
explicit pre-flight verification and progress-tracking. We are not
preserving AV-era data because the AV pipeline had its own
correctness issues (slice 127 known bugs, mistagged provider on
minute rows). Honest re-derivation from EODHD is preferred to
inherited noise.

### Sequencing

The migration runs as **two distinct operator-invoked steps**, with
the second strict-blocked on the first completing successfully.

#### Step 1 — Universe rebuild (slice 141)

`mt data instruments rebuild [--dry-run] [--skip-finnhub]`. Adds
schema columns (`first_listing_date`, `first_data_date`,
`delisted_date`, `eodhd_type`, `eodhd_exchange`, `delisted_at_eodhd`),
drops `active` boolean (now derived). Fetches EODHD bulk lists,
filters by Type to `('Common Stock', 'ETF', 'Preferred Stock',
'INDEX')`, upserts into `instruments`. The `eodhd_exchange` column
records the raw EODHD provider field (`'US'` or `'INDX'`) — kept
distinct from `venue` (the authoritative trading venue: NASDAQ,
NYSE, NYSE_ARCA, BATS, NYSE_MKT, INDX). Optionally enriches
`first_listing_date` and authoritative `venue` from Finnhub
`/stock/profile2` (60/min rate limit, ~17 hours for the v1 universe;
resumable; skipped under `--skip-finnhub`).

After upsert, rows in the prior AV-seeded baseline that EODHD does
not know about are deleted (the orchestrator reports the count and
sample first; 5-second confirmation gate). This is the only
destructive action on `instruments` in this step. Slice 141's D10
covers the rationale.

`first_data_date` and `delisted_date` are left NULL by this step;
they are populated by the daily backfill (slice 145) as a side
effect of fetching history.

Bar tables and acquisition state are untouched. Re-running with no
upstream changes is a no-op.

#### Step 2 — Schema migration + TRUNCATE (slice 142)

Pre-flight checks before TRUNCATE:

1. Verify slice 141 has run successfully: `instruments.eodhd_type`
   column populated for all rows; row count is in the expected
   ~50,000–60,000 range (not zero, not the AV-era ~8k).
2. Verify EODHD daily access works for a sample of symbols (small
   probe; fetch, store, gap recompute, status). Halt on failure.

Wipe (single transaction):

1. New schema lands (`data_gaps`, slimmed `acquisition_state`,
   `data_status` view, constants migration).
2. `TRUNCATE minute_ohlcv, daily_ohlcv, acquisition_state,
   coverage_gaps`.

### Refetch

Daemon cold-starts in stages (slice 145):

1. **Daily backfill**: per-symbol `/eod?output_size=full` for every
   symbol in `instruments`. With ~57k symbols (Common Stock + ETF +
   Preferred Stock + USA-relevant INDEX) at EODHD's per-minute rate
   limit of **1000 calls/minute** and 100k/day quota, this completes
   in approximately **57 minutes of wall-clock time** within a
   single quota-day. Populates `first_data_date` and (where
   applicable) `delisted_date` as a side effect.
2. **Minute backfill**: chunked per the loop above. With 660
   currently-tracked minute symbols and ~120-day chunks over 24
   months of history (≈ 730 days / 120 days/chunk = ~6 chunks per
   symbol), this is approximately **3,960 calls** (~4 minutes at
   1000/min). Well within EODHD's 100k/day quota. Configurable; a
   wider universe or deeper history can run over multiple quota
   days.

*(Until slice 195; stocks are now read from Polygon by session.)*
After backfill, the daily steady-state path *will* use
`/eod-bulk-last-day/US` (single 100-credit call per cycle) — an
order-of-magnitude saving on quota. This is delivered by slice 152;
slices 145 and 146 ship per-symbol `/eod` for the steady-state path
(~13k credits/day, well under quota).

### Known provider-data limitations (EODHD)

These are not migration steps; they are data realities the system
must surface honestly via `data_gaps`:

- **Daily for delisted symbols**: available across the historical
  archive (verified back to 1999 via probe of `AAAB`, delisted 2003).
- **Intraday (minute) for delisted symbols**: only available for
  symbols delisted after 2021. Pre-2021 delisted symbols will return
  empty for minute fetches; their `data_gaps` rows become
  `PROVIDER_HOLE`. This is a known constraint, not a defect.
- **Symbol-specific historical holes**: occasional, per-symbol gaps
  exist (e.g. TSLA Q1 2024, NVDA post-2024-split window). These
  manifest as `PROVIDER_HOLE` in `data_gaps` after a fetch attempt
  returns empty for an expected range.

Backtests under `strict` policy halt loudly when scope intersects
these holes — exactly the right behavior. Nothing in the system
silently substitutes for missing vendor data.

### Progress tracking

`mt data status` is the progress query. Run it during backfill to see
fresh counts of bars stored and remaining gap counts. The same
command serves operations and migration.

### Provider hole acceptance

Some sessions EODHD doesn't have. They become `PROVIDER_HOLE` and
remain so. We do not fall back to AV (deprecated) or any other
secondary in this design — multi-provider hole-filling is future work
and explicitly not in scope here. Honest gaps are preferred to
inherited stale data.

*(Amended 2026-12-30, slice 195.)* One exception: a daily stock bar since 2016 that is missing
here and present at Alpaca is stored, after a report, when both histories are the same company
by the price check's test. It is a repair run by a script, not a fall-through in the daily pass.

## Out of scope

The following were considered and dropped to keep the system at
operator-scale:

- Quality validator protocol with registry-driven extension. (Use a
  function call. Add a new audit by editing the audit function.)
- Recovery coordinator with report → fix → verify workflow.
  (Replaced by `mt data refetch` directly; operator decides what to
  refetch.)
- Persistent JSON quality reports as artifacts. (Replaced by
  `mt data status` running on demand.)
- `acquisition_gap_targets` table. (Replaced by `data_gaps` driving
  the daemon directly.)
- `coverage_gaps` table. (Replaced by `data_gaps`.)
- Scope resolver with `--symbols-from <table>` (file path is
  supported per audit; tables aren't because we don't have universe
  membership tables yet).
- Scheduled quality runner. (Use cron if needed.)
- Light-trading-day detection beyond gap detection. (Sessions with
  any positive bar count are present; sub-session quality is audit
  territory if needed at all.)
- Multi-provider hole-filling. (A second minute provider replaces a symbol's
  whole session, slice 180; it does not fill holes inside another's. A symbol
  it has no matching bars for keeps the old ones.)
- Threshold-based session presence. (Replaced by zero-bar test:
  any positive bar count = session present.)

These are not deferred — they are designed out. If a use case for one
of them emerges, the bar to add it back is "name an operator pain
that the current system does not solve."

## Future work

- **Cross-vendor audit option for `mt data audit`** — `--vendor yahoo`
  flag that compares stored adj_close against a second vendor's
  published adjusted close. Single function extension, no protocol.
  Add when a second vendor is integrated.
- **Materialized `data_status`** — only if `mt data status` becomes
  too slow at full-universe scope. Measurement-driven.
- **`mt data refetch --auto`** — daemon-driven gap repair without
  manual symbol selection. Add when manual refetch shows operator
  pain.
- **Tick-granularity extension** — initiative 200. Tick uses its own
  storage (parquet + QuestDB or similar) and its own gap-tracking
  table (`tick_gaps`) keyed by sequence-number ranges, not session
  timestamps — `data_gaps` is **not** reused for tick because the
  semantics differ. What transfers from this initiative is the
  *pattern*: a single gap-tracking table, a status view, a
  `compute_missing_ranges` analog over sequence numbers, the same
  three operator commands shape (`mt data tick status / refetch /
  audit`), and the strict-by-default backtest gap policy. The
  ticks-as-pattern-not-table reuse is intentional; equity ticks are
  out of scope and futures ticks have a different universe and feed
  shape.
- **Multi-provider hole-filling** — auto-fall-through to a secondary
  provider on `PROVIDER_HOLE`. Requires deciding which provider is
  authoritative when they disagree. Separate design conversation.
- **Index-membership-at-time-T** — point-in-time SP500 / NDX / etc.
  membership for backtest scope filtering. Vendor data buy plus
  schema slice.

## Adjusted-on-read (slice 152)

Slice 152 replaces the adjusted-on-write model with adjusted-on-read.
This section is authoritative for the post-152 architecture.

**A rollup whose period holds an ex-date** (issue #28): one factor cannot adjust a
weekly, monthly or quarterly bar that mixes prices from before and after a split or
dividend. Its open, high, low and close come from the period's adjusted daily bars
(`data/adjustment/_rollups.py`). The stored rollups serve all other bars.

### What changed

- `adj_open`, `adj_high`, `adj_low`, `adj_close`, `k_factor`,
  `adjusted_at` are dropped from `daily_ohlcv` and `minute_ohlcv`.
- `acquisition_state.last_adjusted_ca_snapshot_id` is dropped.
- `ADJUSTMENT_DRIFT_EPSILON` constant is removed.
- The `data/adjustment/` package (band_writer, verify, verify_eod,
  audit, context) is deleted.
- `daemon/ca_drift.py` and its CA-detection recompute cycle are deleted.
- MarketDB is removed. `splits` and `dividends` live in TimescaleDB only.
- AlphaVantage is removed. EODHD is the sole OHLCV provider. *(Until slices 180 and 195; see
  Scope.)*
- The `backtest/` directory is deleted.

### What stays

`compute_k_factor` math is preserved. `splits` and `dividends` tables
exist in TimescaleDB with the same shape as before. The daemon still
fetches CA data via `mt data ca update`.

### New adjustment contract

One function in `src/manta_trading/data/adjustment.py`:

```python
def adjusted(bars, symbol, conn, *, ca_snapshot=None) -> bars
```

- Reads `splits` and `dividends` from TimescaleDB for the symbol and
  date range of `bars`.
- Looks up `prev_close` from `daily_ohlcv` for each dividend ex-date.
- Applies `compute_k_factor` per bar's date. Returns bars unchanged if
  no CAs exist for the symbol.
- Raises `KeyError` if `prev_close` is missing for a CA date.
- Pure function. No side effects. Optional `ca_snapshot` for replay.

### Read API

`TimescaleMinuteDataDB.get_minute_data` and `TimescaleDailyDataDB.get_daily_data`
both accept `adjusted: bool = True`. When `True` they call `adjusted()`
before returning. Default is `True` — callers get adjusted bars unless
they explicitly opt out with `adjusted=False`.

### Continuous aggregates

7 caggs in the post-152 schema, all projecting raw OHLCV:

- 4 over `minute_ohlcv`: `minute_5min_ohlcv`, `minute_15min_ohlcv`,
  `minute_hourly_ohlcv`, `minute_4hour_ohlcv`
- 3 over `daily_ohlcv`: `daily_weekly_ohlcv`, `daily_monthly_ohlcv`,
  `daily_quarterly_ohlcv`

Adjustment is applied at read time by the caller via `adjusted()`.
Caggs do not store adjusted prices.

## Off-tape marks (slice 171)

*(Architecture amendment, 2026-10-16 — slice 171.)* EODHD's 1-minute bars
include trades the consolidated tape keeps out of a bar's high, low and last
price (late-reported, average-price, prior-reference). They appear as tall
isolated wicks and survive into every rollup.

### Storage

- `minute_ohlcv.off_tape smallint`, nullable (migration 062): the
  `OffTape` bitmask (`OPEN=1, HIGH=2, LOW=4, CLOSE=8, ALL=15`) of which prices
  are off-tape. `NULL` = not evaluated, `0` = evaluated and clean.
- Raw prices are never modified; the mask is an annotation (see the amended
  "Outlier handling — Non-Goal" in
  [120-arch-adjustment-policy.md](120-arch-adjustment-policy.md)).
- A bar's mask is a function of its symbol's whole ET day (the calendar date
  in America/New_York) and nothing else. Both minute insert paths re-mark every
  ET day a frame touches, in the insert transaction; `mt data off-tape sweep`
  marks history chunk by chunk. Both produce the same masks.
- *(Amended 2026-12-26, slice 180.)* This holds for EODHD's bars. A bar built from trades takes
  its mask from the trades' sale conditions: 15 when no trade in the minute may set a price,
  otherwise 0. The sweep skips such bars.

### Read API

`TimescaleMinuteDataDB.get_minute_data` gains `prints: PrintMode = ALL`.
`ELIGIBLE` clamps each marked price into the range of the bar's unmarked
prices and drops all-marked minutes (price and volume); adjustment applies
after the clamp. `ELIGIBLE` is 1m-only until slice 172 builds eligible
rollups. `/api/v1/bars` exposes the same choice as `prints`. The SQL is
rendered once, in `market/schema/eligible_sql.py`, from `OffTape`.

### Health

`mt data health` fails when the last collected session's ET day holds any
`NULL` mark, or when its marked share lies outside
`[OFF_TAPE_SHARE_FLOOR, OFF_TAPE_SHARE_CEILING]` (measured 2026-10-16).

## Session-aligned equity bars and the calendar (slice 174)

### Equity rollups and session reads

The four eligible minute rollups (`minute_{5min,15min,hourly,4hour}_ohlcv`) stay
UTC-bucketed and keep serving `session=utc`. `session=regular|extended` reads
bypass them: `TimescaleMinuteDataDB.get_session_bars` builds bars at read time
from eligible 1m bars over the phases in `trading_sessions` (pre
`[extended_open, open)`, regular `[open, close)`, post `[close, extended_close)`),
each bucketed from its own start with `date_bin`, so no bar crosses a phase.
The phase rule lives once, in `market/session_phases.py`; the statement
(`market/session_bars_sql.py`) takes the phase intervals as arrays and
aggregates minutes through the same eligible expressions as the rollups
(`eligible_ohlcv_select`). No new caggs.

### `prints=all`

`prints=all` (raw bars) is served at `1m` only for `session=utc`, because the
rollups hold eligible values. In session mode it is served at every intraday
size: session bars are built from 1m bars either way.

### `adjusted()` date rule

`adjusted(df, symbol, conn, *, dates_in)` takes each bar's factor from its date
in `dates_in`, a required keyword. Intraday reads pass the symbol's calendar
timezone (`data/base/symbol_calendar.py`), so a bar's factor date is its
exchange-local date: winter post-market minutes after 19:00 ET (the next UTC
day) take their own session's factor. Daily reads pass UTC, since daily bars and
their rollups are stamped 00:00 UTC on the session date. A symbol with no
instrument row raises `UnknownSymbolError` (the API's 404); an instrument with
no calendar raises `ValueError`.

### Calendar contract

- `trading_sessions` gains `extended_open_utc` and `extended_close_utc`
  (nullable `timestamptz`), written by `populate_trading_sessions` when the
  calendar row carries `has_extended_hours` and by `extend_calendar_sessions`
  once the columns exist. Every NYSE/NASDAQ row has both after migration 068; a
  calendar without extended hours (the CME calendars) has `NULL`.
- `trading_holidays` gains `extended_close_time`: an early close's late session
  ends then (17:00 ET for NYSE/NASDAQ) and it overrides the calendar's extended
  close.
- NYSE/NASDAQ holidays are explicit dated rows for 2020-2028
  (`market/schema/nyse_calendar_history.py`, sourced from NYSE's published
  schedule), not a rule; `holidays_seeded_through` is 2028-12-31. Against the
  old rule, 2021-12-31 opens, 2025-01-09 closes, and 2020-07-02 and 2026-07-02
  are full days. `generate_holidays` remains only for migrations 007/008.
- Gap rows over dates whose session status changed are reconciled through
  `update_data_gaps` by `scripts/cutover_174_calendar.py`, each date over its own
  ET day (`data/gaps/calendar_reconcile.py`).

## Coverage cagg parity (slice 175)

*(Architecture amendment, 2026-11-25 — slice 175, issue #18.)*

### Detector and repair

- `rebuild-coverage --verify` compares `minute_coverage` and `daily_coverage`
  with their sources, per window, over the history older than the refresh
  policy window. The windows are `coverage_rebuild.plan_windows` windows on
  the coverage bucket grid, so the check prints exactly what the repair
  refreshes. Per window the coverage side is `SUM(bars)`; the source side is
  `COUNT(*)` of `daily_ohlcv` (daily) or `SUM(minute_count)` of
  `minute_4hour_ohlcv` (minute). Exit 0 when every judged window matches (or
  the source is empty, or holds no history older than the boundary), 1 when a
  window is PENDING, 5 when it could not run.
- `repair-coverage --family F` takes the coverage repair lock, pauses the
  family's coverage jobs, refreshes the PENDING windows, resumes the jobs
  unconditionally and re-checks. This is a refresh under a pause, a different
  operation from the rollup `caggs repair` (drop, force-refresh, compress per
  70-day window). Unlike `rebuild-coverage` and `caggs repair`, which refuse
  until the operator pauses the jobs, it pauses them itself: the lock, the
  unconditional resume and the hourly health line bound a crash to an hour.
- **Standing rule, extended.** After any raw minute chunk restructuring, run
  `caggs verify` and, on failure, `caggs repair`. After any backfill or
  restatement older than the coverage policy window (365 days), or after the
  rollup repair, run `rebuild-coverage --verify` for the family and, on exit
  1, `repair-coverage`.

### The minute check stops at the 4h rollup

`COVERAGE_SOURCE_TABLE` names raw `minute_ohlcv` as the minute coverage
source for the freshness edge. The parity check deliberately departs from
that whole-chain rule and compares `minute_coverage` with its own parent, the
4h rollup. A raw comparison would `COUNT` 4.6 billion minute rows every hour,
the scan slice 163 exists to avoid. A minute backfill older than the
rollup's 10-day policy window therefore strands in the rollup first, and
coverage built from that rollup matches it; that is the rollup detector's job
(`caggs verify`). An hourly rollup parity check is a plan follow-up.

### Health

`mt data health` gains `coverage parity minute` and `coverage parity daily`.
Each fails on the first PENDING window, or on a coverage job left unscheduled
while no session holds the repair lock, naming the fix
(`uv run mt data caggs repair-coverage --family F`, run from the
trading-data checkout). While the lock is held it passes with
`repair in progress`. A parity statement timeout
(`COVERAGE_PARITY_STATEMENT_TIMEOUT`, 90 s) is a failing line, never a pass.

### Concurrency

`COVERAGE_REPAIR_LOCK_KEYS` holds one session advisory lock per family:
175_000_001 for minute, 175_000_002 for daily. A `repair-coverage` or
(non-dry-run) `rebuild-coverage` holds its family's lock for the whole run, so
the two cannot overlap on one family: a second invocation of either exits 2.
The families lock independently, so a daily repair never makes the minute
health line read "repair in progress". The keys are clear of the other
advisory keys in the primary database (220_000_001, 220_000_002,
262_000_001). Health reads it from `pg_locks` in the same statement as the
job states, so a repair starting or ending between two reads cannot give a
false failure.

## Daily symbol list (slice 176)

*(Architecture amendment, 2026-12-14 — slice 176, issue #87.)*

The daily update of the EODHD symbol list replaces `mt data instruments
rebuild` as what adds rows to `instruments` and marks delistings. It is the
first step of the daily pass (`Runner` calls it before opening the daily run),
and `mt data instruments update [--dry-run]` runs the same code by hand.
`instruments rebuild` survives only as `--only-finnhub`, the Finnhub IPO-date
enrichment; without that flag it exits non-zero and changes nothing.

- **Nothing deletes from `instruments`.** A ticker EODHD no longer lists is
  marked delisted (`delisted_at_eodhd`), with `delisted_date` set from the last
  stored daily bar; a relisted ticker is marked active again. A source test
  fails on any `DELETE` on `instruments` outside the applied migrations.
- **A reused ticker is separated, not overwritten.** When EODHD serves the
  stored bars under a `_old` twin and no longer under the ticker, the old
  company's row and stored data move to the twin (`X` becomes `X_old`, `_old1`,
  …) and the ticker gets a new row. Where the old and new company's bars
  overlap in time the data is split at the old company's last bar.
- **Guard.** A run that would mark more than 20% of the active rows delisted
  writes nothing and closes `FAILED`.
- **Records.** Each run writes a `symbols` `pass_runs` row. `mt data health`
  has a `symbol list` check on it, and on any `rollup_refresh_pending` row that
  has waited too long (`mt data caggs refresh --pending` clears them).
- **Locks.** The run lock is session advisory key 176_000_001. A move takes
  its tables' locks in sorted order, as "several locks in sorted order"
  callers do; it is not daemon scheduled work, so the Concurrency section is
  unchanged.

## Minute volume against daily volume (slice 178)

*(Architecture amendment, 2026-12-24 — slice 178, issue #93.)*

Two provider faults went unseen for months because nothing compared stored minute bars
with an independent figure. This rule does. `mt data health` applies it to the last
collected session, and `mt data minute-volume` to any session.

- **What is divided.** A symbol's minute volume over the session's span, divided by its
  daily volume in shares as traded that day. EODHD restates daily volume in current
  shares, so the stored figure is multiplied by `compute_k_factor` for the splits since,
  without dividends. Every stored bar is summed, off-tape marks included: the rule
  judges what was stored.
- **The span.** Before 2026-12-07 (`OVERNIGHT_VOLUME_FIRST_SESSION`) it is the ET
  calendar day. From that session on it runs from the previous session's extended close
  to this session's, because the daily bar has counted US overnight trading since then.
  Monday therefore takes in Sunday evening. The span of 2026-12-04 ends at its extended
  close, because its evening belongs to 2026-12-07 (slice 180).
- **Who is judged.** Stocks and ETFs with at least 1,000,000 shares of daily volume that
  have minute bars. Indices are left out. Fewer than 500 such symbols is too few to
  judge, and fails.
- **The band and the limit.** A symbol is in band from 0.95 to 1.05. A session fails when
  more than 25% of the judged symbols are out of band. The daily bar's own revisions
  reach 8.1%; the least wrong faulty session measured is at 52.8%.
- **One band for every provider**, centred on 1. Minute volume matches daily volume or it
  is wrong. A provider whose bars do not add up fails; it does not get its own band.
- **Completeness stays with `minute session mass`.** This rule judges quality only. A
  liquid symbol without bars is counted in the detail and does not affect the verdict. A
  session without any minute bars is informational in this row, and a failure in
  `mt data minute-volume`, where the caller asked for it by name.

`mt data minute-scorecard` looks at five symbols closely and does not judge. Its minutes
come from stored bars or from Alpaca's trades, the comparison source the Scope section
allows. `counts_toward_volume` (`data/historical_minute/alpaca_trades.py`) says which of
those trades a daily volume counts: all but the official open and close reports and trades
later canceled or marked incorrect.

The thresholds are in `constants.py` (`MINUTE_VOLUME_*`, `SCORECARD_*`). The measurements
behind them are in the slice 178 design, decisions D1 to D3.

## Minute bar provider (slice 179)

*(Architecture amendment, 2026-12-26 — slice 179.)*

`minute_ohlcv.provider text NOT NULL` (migration 073) names the source of each bar, a
`MinuteProviderName` value. It has no default, so a writer that names no provider fails.
A bar that is already stored keeps its provider. The rollups do not carry the column, and
the API does not serve it.

Restored history ends at the session of 2026-12-04. The sessions after it are recorded in
`data_gaps` as `UNKNOWN`, for every listed symbol the minute pass has fetched before (not
indexes), until slice 180's pass loads them from Alpaca's trades.

## Minute bars from trades (slice 180)

*(Architecture amendment, 2026-12-26 — slice 180.)*

One-minute bars from 2023-06-20 on are built from Alpaca's trades, because no provider's
ready-made minute bars add up to daily volume. Sessions the ledger lists as `kept` stay as
EODHD delivered them.

- **The unit is a session, not a symbol's gap.** All symbols of a session are pulled into
  staging tables and published in one transaction; the history publishes all sessions of a
  database week in one. `minute_session_loads` holds one row per finished session and
  decides what is left. `data_gaps` is written at publishing and no longer drives the fetch.
- **Volume** counts every trade that slice 178's rule counts. **Prices** come from trades
  that may set a price, then from odd lots. A minute with neither is stored and marked
  off-tape on all four prices.
- **Overnight trades** are stored at their real times. `1m` and `session=utc` include them;
  `regular` and `extended` do not. A session's span is the one of slice 178.
- **The history** runs backward from 2026-12-04. A session is replaced only when fewer
  symbols are out of band than before, and a symbol only when its high and low match its
  daily bar. What is not replaced keeps EODHD's bars.
- **Rollups** of sessions older than the policies' 10-day window are refreshed by a
  TimescaleDB job owned by the migration role, which reads the ledger every 10 minutes. It
  holds the minute coverage repair lock while it works, and waits while a repair holds it or
  has paused a policy. The application's role has no right to refresh.
- **The nightly pass** fires at 01:25 UTC every day, loads what is due and then continues the
  history until 30 minutes before the next firing. It can be stopped at any time.
- **The walk anchor** is set by a pass that has a session to load. The weekly firing of slice
  921 and its setting are gone.
- Trades are not kept.

## References

- [data-correctness-architecture.md](../reference/data-correctness-architecture.md) — invariants this initiative closes
- [120-arch.data-acquisition.md](120-arch.data-acquisition.md) — daemon code is reopened by slice 145 to add the gap-driven backfill loop; slice 146 adds the long-running daemon, named lists, `mt data ca`, and CA-detection; slice 152 removes CA-detection recompute and switches to adjusted-on-read
- [100-arch.data-storage.md](100-arch.data-storage.md) — storage tables and trading_calendar (consumed unchanged)
