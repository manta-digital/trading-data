"""Project-wide constants for the manta_trading data platform.

Single source of truth for all threshold values, history limits, and
grace periods used by the data acquisition and quality pipelines.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import UTC, date, datetime, time, timedelta
from decimal import Decimal
from enum import IntFlag, StrEnum
from typing import Final
from zoneinfo import ZoneInfo

DISTRIBUTION_NAME: Final[str] = "manta-trading-data"
"""PyPI distribution name for this package (slice 908).

This is the *distribution* name only — the import package is
``manta_trading`` (renamed by slice 911) and the config paths (see
``config/manager.py``) deliberately do not track it (slice 908 D8).
"""

# -- Self-update (`mt update`, slice 909) -------------------------------------

PYPI_JSON_URL_TEMPLATE: Final[str] = "https://pypi.org/pypi/{name}/json"
"""PyPI JSON API endpoint template for a distribution (slice 909 D2).

Format with ``name=DISTRIBUTION_NAME``. ``info.version`` in the response is
the latest *non-yanked* release, which is exactly what ``mt update`` offers.
"""

PYPI_REGISTRY_TIMEOUT: Final[float] = 10.0
"""Seconds allowed for the PyPI registry query (slice 909 D2).

Named for the package index specifically — "registry" alone is ambiguous in
this codebase, which also has a provider registry (review 909 F005).

Mirrors the 10 s budget of the ported ``cf update`` implementation. On expiry
``fetch_latest_version`` returns ``None`` rather than raising.
"""

UPGRADE_TIMEOUT: Final[float] = 600.0
"""Seconds allowed for the ``uv tool install --upgrade`` subprocess (909 D5).

A cold-cache clean install of this distribution measured 7.25 s wall
(2026-08-02, full dependency download plus venv build), so 600 s is ~80x the
measured cost: room for slow links and future wheel growth while still
bounding a genuine hang on the unattended ``--yes`` path.
"""

UPDATE_VERSION_PROBE_TIMEOUT: Final[float] = 10.0
"""Seconds allowed for the post-upgrade ``mt --version`` probe (909 D5).

Three timed runs of ``mt --version`` from a uv tool install measured
0.42 / 0.45 / 0.44 s wall (2026-08-02) — CLI import cost only, no network and
no database — so 10 s is ~20x the measured cost. On expiry the update reports
success without a verified version rather than failing.
"""

UPDATE_MIGRATE_PROBE_TIMEOUT: Final[float] = 30.0
"""Seconds allowed for the post-upgrade migration-status probe (909 D6).

Three timed runs of ``mt data migrate status --json`` against production
mid-backfill (2026-08-02) measured 0.58 / 1.93 / 6.90 s wall, so 30 s is ~4x
the worst sample. Its primary job is bounding an *unreachable* database
(libpq's default ``connect_timeout`` is unlimited); firing early costs only
the generic pointer line, never a wrong count.
"""

MAX_RETRY_COUNT: int = 5
"""Maximum number of fetch retries before a gap is marked RETRY_EXHAUSTED."""

PULL_MAX_CONSECUTIVE_PROVIDER_ERRORS: int = 5
"""``mt data pull`` aborts after this many consecutive provider (non-retriable
4xx) errors. One symbol's bad response is skipped and counted; a streak is the
signature of an account-wide condition (HTTP 402 quota exhausted) where every
further request is wasted."""

# --- mt data health thresholds (slice 919) -------------------------------
# One command answers "does anything need a human?"; these are the only
# numbers it judges against. Each is the loosest value that still catches the
# failure it names within one working day.

HEALTH_MINUTE_RAW_STALE_AFTER: timedelta = timedelta(days=10)
"""Newest raw ``minute_ohlcv`` bar older than this fails the check. Sized for
the widest cadence ``MT_MINUTE_FIRING_DAYS`` allows (weekly): a Saturday
firing lands Friday's session, so the newest bar is up to 7 days old the
next Friday evening, plus a Monday holiday and the day the firing itself
takes. Under a daily cadence 4 days was enough (weekend plus holiday)."""

HEALTH_DAILY_RAW_STALE_AFTER: timedelta = timedelta(days=5)
"""Newest raw ``daily_ohlcv`` bar older than this fails the check."""

HEALTH_KALSHI_PHASE_STALE_AFTER: timedelta = timedelta(hours=3)
"""A Kalshi phase (catalog, candles, trades) whose last completion is older
than this fails the check — the pass fires hourly and a drain pass runs ~15
minutes, so three hours means two missed firings."""

# --- mt data health: backup roots (slice 924) -----------------------------
# The files backup_health_cron.sh writes under each cluster root. The cron
# template (deploy/cron.d/manta-trading-backup.cluster) renders the same names;
# a parity test holds the two together.

BACKUP_STALE_FLAG: str = "BACKUP-STALE"
"""Present while a backup tier (weekly base, system backup) is stale or cannot
be checked, or the pg_wal filesystem is low on space."""

BACKUP_GROWTH_FLAG: str = "GROWTH-ANOMALY"
"""Present while WAL, database or filesystem growth over the last 24 hours is far
above normal, or cannot be sampled."""

BACKUP_HEALTH_LOG: str = "backup-health.log"
"""One line appended per checker run; its mtime is the last run's time."""

HEALTH_BACKUP_CHECKER_QUIET_AFTER: timedelta = timedelta(hours=2)
"""A ``backup-health.log`` older than this fails the root: the checker has
stopped. The cron runs ``*/30`` (deploy/cron.d/manta-trading-backup.cluster),
so two hours is four missed runs."""

BACKUP_ROOTS_SEPARATOR: str = ","
"""Separator between roots in ``MT_BACKUP_ROOTS``. deploy/lib/env_add_keys.sh
joins the cluster table's roots with the same character."""

# --- mt data health: minute session mass (slice 921) ----------------------
# The 2026-09-07 failure was invisible because the check judged the newest
# bar's AGE, not how much data the session holds: the universe was collecting
# ~45k bars/day for ~10.8k symbols against ~2.0M/day through 2026-08-27, and
# `mt data health` still reported minute data OK. These thresholds judge the
# quantity that failed.

US_EQUITY_CALENDAR_ID: str = "NYSE"
"""The trading calendar US equities and US indices are assigned (NYSE and NASDAQ
hold identical hours and holidays). Issue #46: indices get it too."""

HEALTH_MINUTE_SESSION_CALENDAR: str = US_EQUITY_CALENDAR_ID
"""Trading calendar whose sessions the minute-mass check judges.

One calendar, not the union: the equity universe this platform collects is
overwhelmingly US-listed and shares NYSE's session bounds, so a single
calendar gives one unambiguous judged session per day. A symbol on another
calendar is still collected; it is simply not what this check measures."""

HEALTH_MINUTE_SESSION_COLLECTION_LAG: timedelta = timedelta(hours=3)
"""Grace after the collecting firing before its session is judged.

A session is only judged once the pass that collects it has had time to
finish. Sized from the measured pass duration plus headroom; with the 13:05
UTC firing this puts a regular 20:00 close's verdict at 16:05 the next day.
Matches HEALTH_KALSHI_PHASE_STALE_AFTER's three-hour convention."""

HEALTH_MINUTE_SESSION_MIN_BARS_PER_MINUTE: int = 2_500
"""Fail when the judged session holds fewer bars per session-minute.

Half the measured healthy rate: 2026-08-27 collected ~5,100 bars per session
minute across the universe. Half leaves room for a genuinely quiet session or
a partial provider outage while still catching the 2026-09-07 collapse, which
ran roughly two orders of magnitude below this."""

HEALTH_MINUTE_SESSION_MIN_SYMBOLS: int = 5_000
"""Fail when fewer symbols reached HEALTH_MINUTE_SESSION_SYMBOL_MIN_BARS bars
in the judged session.

Measured against 7,259 symbols on a healthy session. The floor sits well below
that so ordinary delistings and quiet names do not trip it, and well above the
collapsed state, where the truncation left most symbols at a single bar."""

HEALTH_MINUTE_SESSION_SYMBOL_MIN_BARS: int = 30
"""Bars a symbol needs in the judged session to count toward the symbol floor.

Thirty minutes of a 390-minute session. Low enough to include thinly traded
names that genuinely have few bars, high enough to exclude the one-bar
signature of the session-open truncation this slice removes."""

HEALTH_MINUTE_SESSION_STATEMENT_TIMEOUT: str = "30s"
"""PostgreSQL statement_timeout for the minute-mass read.

Sibling of CAGG_FRESHNESS_PROBE_STATEMENT_TIMEOUT. The read is a grouped scan
of one session's buckets in the coarse minute cagg, never raw minute_ohlcv
(the §166/§167 latency cliff). On timeout the check exits 2 like every other
919 check rather than reporting a mass it did not measure."""

MINUTE_TRUNCATION_LOOKBACK: timedelta = timedelta(days=60)
"""How far back the minute pass scans for truncated sessions before seeding.

The seed deletes the UNKNOWN rows in its window and re-creates only the
sessions it considers missing, so a truncated session outside this scan is
erased from the gap table rather than fetched — the 2026-09-10 repair's
rows for anything older than the 7-day trailing floor vanished on the next
walk (#22). Must cover the repair window (REPAIR_921_WINDOW_START and
forward); 60 days does today. Measured 77 s universe-wide."""

MINUTE_PROVIDER_PUBLICATION_LAG: timedelta = timedelta(hours=16)
"""How long after a session's close EODHD may still be publishing its bars.

A session missing from a response that carried bars is one of two things,
told apart only by the clock: closed longer ago than this — the provider
answered and the session had no trades (recorded as PROVIDER_HOLE so nothing
asks again) — or closed more recently — not published yet (the row stays
open and the next firing asks again). EODHD documents "2-3 hours after
after-hours close" (00:00 UTC); measured: 2026-09-10 a 01:21 UTC pass got
nothing for the day, 2026-09-11 a 04:05-05:35 UTC pass got nothing for
7,719 symbols, 11:27 UTC had the day in full, and the 13:05 UTC firing has
collected the previous day for months. Sixteen hours puts the boundary at
12:00 UTC for a 20:00 close — after the last observed "not yet", before the
firing that is known to work. A six-hour value (from the documentation)
marked 7,719 real sessions as holes on 2026-09-11 (#22)."""


MINUTE_TRAILING_COMPLETE_LINE: str = "trailing phase complete: {count} symbols"
"""The journal line the minute pass emits ONLY when its trailing phase walked
the whole universe. The 921 cutover stops the firing on this line, so the
emitter (``run_minute_cycle``) and the matcher (``cutover_921_minute_sessions``)
share the text here rather than each holding a copy (#22 review F003)."""

MINUTE_UNIVERSE_LABEL: str = "minute universe"
"""The label the accounting summary names itself with.

``summary_line`` prefixes its text with this, and the overview strips the
prefix because its own row is already labelled — so the writer and the
reader share the word here rather than each holding a copy. Rewording it in
one place used to make the overview print the label twice, with no test
failing: a user-visible label doing the work of logical structure, which the
project rules name as fragile (922 review F007). The precedent is
:data:`MINUTE_TRAILING_COMPLETE_LINE` just above."""

MINUTE_PASS_FIRING_TIMES_UTC: tuple[time, ...] = (time(13, 5),)
"""When the minute acquisition pass fires, as UTC times of day.

Single source of truth, read by BOTH the health check (to know when a
session's collecting firing has finished) and the timer drift guard (to assert
deploy/systemd/mt-minute-pass.timer still says the same thing). The check and
the timer disagreeing is exactly how a stale verdict becomes invisible, so
they are not allowed to hold separate copies of these times.

One firing, after the provider has published the previous session (see
MINUTE_PROVIDER_PUBLICATION_LAG for the evidence): 13:05 UTC is the firing
that has collected the previous day for months. An earlier second firing
was tried twice — 01:05 and 04:05 — and both asked before EODHD had the day,
spending the daily allowance on unpublished sessions (#22). With one firing
the whole 100k/day allowance is available to it: ~65k for the previous
session across the universe, the rest for backfill.

Which of these daily firings actually run is the operator's
``MT_MINUTE_FIRING_DAYS`` (``Settings.minute_firing_days``): ``daily``, or
weekday names such as ``Sat`` for one collecting firing a week. On any other
day the firing is backfill only (no trailing phase, no seeding) and the
health check waits for the next firing day — see
``manta_trading.firing_schedule``."""


DAILY_PASS_FIRING_TIMES_UTC: tuple[time, ...] = (time(0, 35), time(12, 35))
"""When the daily acquisition pass fires, as UTC times of day.

Must match ``deploy/systemd/mt-daily-pass.timer``; a drift test in
``test/unit/deploy/test_units.py`` asserts it. The overview reads this to say
when the next daily pass is due, so a constant that disagreed with the timer
would print a time nothing happens at.
"""

KALSHI_PASS_FIRING_MINUTE: int = 20
"""The minute past each hour at which the Kalshi pass fires.

Must match ``deploy/systemd/mt-kalshi-pass.timer`` (``*:20:00``); a drift
test asserts it.
"""

HEALTH_FIRING_MINUTE: int = 50
"""The minute past each hour at which the health check fires.

Must match ``deploy/systemd/mt-health.timer`` (``*:50:00``); a drift test
asserts it.
"""

ACCOUNTING_PASS_FIRING_TIMES_UTC: tuple[time, ...] = (time(16, 30),)
"""When the minute-accounting pass fires, as UTC times of day (slice 922).

Must match ``deploy/systemd/mt-accounting-pass.timer``; a drift test asserts
it. After the 13:05 minute firing has had time to finish, so the universe
line the overview prints reflects the day's collection rather than
yesterday's.
"""


PASS_RUN_DB_CONNECT_TIMEOUT_SECONDS: int = 5
"""How long pass-run bookkeeping waits for a database connection (slice 922).

Deliberately short. Recording a pass is best-effort: a pass whose database
is unreachable must still do its real work and report its own result, so the
recorder gives up quickly rather than delaying the pass it is describing.
"""


EODHD_USER_ENDPOINT: str = "https://eodhd.com/api/user"
"""EODHD account endpoint; returns ``apiRequests``, ``dailyRateLimit``,
``extraLimit``.

Renamed from ``HEALTH_EODHD_USER_ENDPOINT`` in slice 922: the health check
dropped its quota floor in 921, leaving the constant orphaned, and its only
consumer now is the overview's credit line. The health prefix would have
named a reader that no longer exists.
"""

KALSHI_CANDLES_TABLE: str = "kalshi.candlesticks"
"""The Kalshi candlestick hypertable, created by the kalshi migration track."""

KALSHI_CANDLES_TIME_COLUMN: str = "end_period_ts"
"""The candlestick table's time column."""

KALSHI_TRADES_TABLE: str = "kalshi.trades"
"""The Kalshi trades hypertable, created by the kalshi migration track."""

KALSHI_TRADES_TIME_COLUMN: str = "created_time"
"""The trades table's time column."""

EODHD_ACCOUNT_TIMEOUT_SECONDS: float = 5.0
"""How long the overview waits for the EODHD account endpoint (slice 922).

Half of the overview's ten-second budget; the database gets the other half,
bounded by :data:`OVERVIEW_DB_CONNECT_TIMEOUT_SECONDS`. A status line is not
worth making the operator wait for.
"""

OVERVIEW_DB_CONNECT_TIMEOUT_SECONDS: int = 5
"""The database half of the overview's ten-second budget (slice 922).

The overview used to connect with the Kalshi commands' shared
``DB_CONNECT_TIMEOUT_SECONDS`` (10 s), so the half the docstring above
promised was not enforced: an unreachable database consumed the whole budget
before a query ran, and the load tier's guard compared constants to each
other rather than to what the command actually passed (922 re-review F001).

Deliberately its own constant rather than a reuse of
:data:`PASS_RUN_DB_CONNECT_TIMEOUT_SECONDS`: the two are equal today by
coincidence of arithmetic, not because bookkeeping and this screen share a
requirement.
"""

MAX_COVERAGE_SOURCE_STALENESS: timedelta = timedelta(days=1)
"""Absolute ceiling on how far a derived read (continuous aggregate) may lag its
raw source before the reader refuses to trust it (slice 168).

One ceiling serves both the acquisition path (``build_minute_coverage_index``)
and slice 167's status path: a derived read older than a full trading day is
stale for either purpose. (It once matched a ``MINUTE_STALENESS_THRESHOLD``
constant; slice 922 deleted that one, since ``data_status`` now measures
staleness from the last recorded universe walk rather than a fixed interval.)

The ceiling is **required**, not belt-and-braces. The staleness threshold is
``min(start_offset, MAX_COVERAGE_SOURCE_STALENESS)`` — without it, the daily
caggs' 21/90/270-day ``start_offset`` values mean a daily cagg stalled 100 days
would pass every ``start_offset``-relative check. It is also a full refresh
cycle above every minute policy's 1-day ``start_offset``, so it never fires on
a healthy cagg.
"""

COVERAGE_PARITY_STATEMENT_TIMEOUT: str = "90s"
"""PostgreSQL statement_timeout for the coverage parity check (slice 175).

Over 3x the measured 26 s daily parity cost on production (2026-11-22; the
minute check took 3 s). Both sides of the comparison are cheap grouped
aggregates (slice 175 D2: no sampling), so a timeout means something is wrong
and is reported as a failure, never as a pass.
"""

CAGG_FRESHNESS_PROBE_STATEMENT_TIMEOUT: str = "10s"
"""PostgreSQL statement_timeout for the ``assert_cagg_fresh`` catalog read and
the two ``max()`` edge probes (slice 168).

Precedent: ``MINUTE_COVERAGE_INDEX_STATEMENT_TIMEOUT``. A small multiple of the
measured probe cost on prod (~0.19 s for the cagg edge, ~0.75 s for the raw
edge). Both probes are bounded ``max(time)`` index scans, not expression
aggregates over compressed chunks — this is not the query shape behind the
2026-07-20 incident — but the timeout discipline applies regardless: on timeout
the freshness check degrades to a refusal (``PROBE_FAILED``) rather than
stalling the reader that called it.
"""

CAGG_FRESHNESS_CACHE_TTL: timedelta = timedelta(seconds=60)
"""TTL for the process-local ``assert_cagg_fresh`` verdict cache (slice 168 D6).

Two orders of magnitude below ``MAX_COVERAGE_SOURCE_STALENESS``, so a cached
verdict can never mask a lag the uncached check would catch. Stale verdicts are
cached on the same terms as fresh ones — the cache never converts a refusal
into a pass.
"""

DAILY_HISTORY_MONTHS: int | None = None
"""Maximum history depth for daily bars. None means unbounded (all available)."""

EODHD_INTRADAY_HORIZON: date = date(2004, 1, 1)
"""Earliest date for which EODHD provides 1-minute bars.

Used as the absolute floor when computing per-symbol minute-history
windows. The effective floor for a symbol is
``max(EODHD_INTRADAY_HORIZON, settings.minute_history_start,
instruments.first_listing_date or instruments.first_data_date)``.
Override per-deployment via the ``MT_MINUTE_HISTORY_START`` env var.
"""

DAILY_HISTORY_FLOOR: date = date(1970, 1, 1)
"""Earliest date used as the start of a daily-bar fetch when no per-symbol
lifecycle anchor (first_listing_date / first_data_date) is available.

Single source of truth — replaces the three scattered ``datetime(1970,1,1)``
literals in the daily acquisition paths.
"""

MINUTE_OHLCV_CHUNK_INTERVAL: timedelta = timedelta(days=7)
"""TimescaleDB ``chunk_time_interval`` for the ``minute_ohlcv`` hypertable.

Single source of truth (slice 166). The original 4-hour interval (slice 156)
produced 25,256 chunks over 22.5 years; planning any un-pruned query against
that many chunks took ~14 minutes and fragmented compression batches (85 GB
TOAST overhead). 7 days was derived from the wall-clock rule (span ÷ target
chunk count) and matches the ``compress_after = 7 days`` policy cadence.
Referenced by the create-hypertable migration (001c), migration 043, and the
rechunk registry's ``MINUTE`` target — never restate the value as a literal
elsewhere.
"""

DAILY_OHLCV_CHUNK_INTERVAL: timedelta = timedelta(days=70)
"""TimescaleDB ``chunk_time_interval`` for the ``daily_ohlcv`` hypertable.

Single source of truth (slice 170). Derived from the same wall-clock rule as
the minute interval — chunk interval = wall-clock span ÷ target chunk count,
never data volume: 22.6 years ÷ 70 days ≈ 118 chunks. The 7-day interval set
at creation (slice 143) was never revisited and produced 3,371 chunks over only
~34.7 M rows, the same over-chunking pathology slices 166 and 163 repaired
elsewhere: ``SELECT MAX(time)`` exceeded 30 s and a 31k-symbol ``ANY``
aggregate could not finish planning in 120 s.

70 = 10 × 7, so the existing 7-day chunks nest **exactly** inside the
epoch-aligned 70-day grid. Every target window therefore contains only whole
chunks and collapses to exactly one chunk, which is what makes the rechunk
rewrite safe (slice 166's grid-alignment caveat is satisfied by construction).

Referenced by the create-hypertable migration (023), migration 050, and the
rechunk registry's ``DAILY`` target — never restate the value as a literal
elsewhere.
"""

LATE_BAR_GRACE_PERIOD: timedelta = timedelta(minutes=30)
"""Grace period after session_close_utc before a day is considered completed.

Used by the ``data_status`` view and migration 043. This is a *session-close*
offset. It is NOT the daemon's daily-pass start gate — see
``DAILY_CYCLE_START_OFFSET``, which the daemon uses and which happens to carry
the same duration today (slice 912 D3).
"""

DAILY_CYCLE_START_OFFSET: timedelta = timedelta(minutes=30)
"""How long after UTC midnight the daemon waits before starting a daily pass.

The wait exists so the provider has published its late bars for the completed
session before the cycle asks for them. This is an offset from **UTC midnight**,
not from any session close — the two are different clocks, and a symbol's
session close has no fixed relationship to UTC midnight.

Split out from ``LATE_BAR_GRACE_PERIOD`` in slice 912 (D3), which the daemon
previously borrowed. It also equals ``DAILY_CYCLE_RETRY_INTERVAL`` as of the
912 review. All three values are equal today; that is coincidence and nothing
may rely on it. Tuning one must not drag the others along.
"""

DAILY_CYCLE_RETRY_INTERVAL: timedelta = timedelta(minutes=30)
"""Default spacing between daily-cycle attempts — a busy-loop guard only.

Slice 912 (D2) moved the "is there daily work?" question out of the runner's
timer and into ``run_daily_cycle``, which derives it from
``acquisition_state``. The runner therefore no longer needs a once-per-day
gate; it needs only to avoid spinning. This constant is that guard, and it is
NOT a statement about how often daily data changes.

Only the **default**: the operator overrides it with
``MT_DAILY_CYCLE_RETRY_MINUTES`` or ``--daily-retry-minutes``. It is tunable
because the right value is empirical, not derivable — a shorter interval
resumes an interrupted pass sooner, while a longer one spends fewer credits
when the provider is failing, since each retry re-issues the bulk EOD call and
``eodhd_get`` consumes the bucket once per retry attempt.

Raised from 15 to 30 minutes after the slice 912 code review (F002): observed
catch-up once a provider recovers is under two hours, so polling every 15
minutes bought no recovery speed the fetch itself did not already bound, while
doubling the worst-case outage spend. A fully-drained scope now costs ~47 no-op
ticks per day, each a small-table read with no provider call.

Equal to ``DAILY_CYCLE_START_OFFSET`` and ``LATE_BAR_GRACE_PERIOD`` today. All
three are coincidences of value, not of meaning — this one is a retry cadence,
that one a start gate, the third a session-close offset. Nothing may collapse
them, and ``test_constants.py`` asserts each independently for that reason.
"""

RUNNER_WAIT_PROGRESS_INTERVAL: timedelta = timedelta(minutes=5)
"""How often the runner restates that it is deliberately waiting on a gate.

A `--stop-when-done` run that meets a closed cadence gate sleeps rather than
exiting (912 D5). Announcing that once and then falling silent for up to half an
hour is indistinguishable from a hang to whoever is watching, so the wait
repeats at this interval with the remaining time. Long enough not to be noise at
the 60s sleep cap; short enough that silence never outlasts an operator's
patience.
"""

MAX_GAP_STALENESS: timedelta = timedelta(minutes=5)
"""Maximum age of a data_gaps row before the gap is considered stale metadata."""

TRADING_SESSIONS_EXTENSION_YEARS: int = 2
"""Number of years beyond the current year to populate in trading_sessions.

The populated horizon is current_year + TRADING_SESSIONS_EXTENSION_YEARS.
Run ``mt data --extend`` to extend the horizon when it lapses.
"""

TRADING_SESSIONS_HORIZON_WARN_DAYS: int = 90
"""``mt data --extend --strict`` exits non-zero when any calendar's
MAX(session_date) is within this many days of today.
"""

DAEMON_LOCK_TIMEOUT: str = "30s"
"""PostgreSQL lock_timeout for advisory lock acquisition in the data daemon.

See slice 145 failure-modes table (PG advisory lock § lock_timeout exceeded):
a daemon iteration that can't acquire the lock within this budget is classified
as transient_failure and retried on the next cycle rather than blocking
indefinitely.
"""

MINUTE_COVERAGE_INDEX_STATEMENT_TIMEOUT: str = "300s"
"""PostgreSQL statement_timeout for the minute coverage queries
(slice 162 ``build_minute_coverage_index``, slice 165
``build_symbol_minute_coverage``).

Originally 30s, "a small multiple of the measured ~3s" universe scan of the
``minute_4hour_ohlcv`` cagg (slice-162 prep, 2.4M symbol-day pairs). Set to
300s in slice 165 from an end-to-end measurement, not a server-side one:
``statement_timeout`` keeps counting while the server STREAMS rows to the
client, and the universe build transfers every (symbol, day) pair. At the
2026-07-28 audit (``user/reference/prod-scale-and-coverage-scan-baseline.md``)
the server-side aggregation alone is ~18s, but the full app path —
aggregation + streaming 22,687,901 rows + psycopg parsing — measured
152.2s (9.4x pair growth from backfill since slice 162; growth, not
regression). 300s covers the measured cost plus the converging plateau
(~1.5x more pairs at full backfill; history bounded at 2004, universe
~11.6k symbols) and load variance. Transfer dominating aggregation is the
key sizing input — a day-grain coverage cagg (issue #3) fixes the
aggregation but NOT the transfer, so per-symbol reads or a compact
(array_agg) wire format are the long-term fixes if this cost ever matters.

On timeout the coverage build fails safe: coverage-aware seeding is skipped
for that cycle rather than falling back to the old full-window
`[history_start, today]` seed.
"""

MINUTE_SEED_PROGRESS_LOG_INTERVAL: int = 250
"""Emit a minute-seed progress INFO line every this many symbols scanned.

The universe-wide seed pass (slice 162) runs silently otherwise; this bounds
how often the daemon reports `seeded N/<total> symbols, M gaps` during a
long-running cycle.
"""

REPAIR_921_WINDOW_START: date = date(2026, 7, 16)
"""Earliest session the slice-921 minute repair touches.

The day the coverage-aware seeder shipped, and therefore the first day whose
minute ranges could have been cut at the session open. Rows before it were
seeded by the legacy midnight-anchored path, are not truncated by this
mechanism, and are deliberately never touched: re-seeding them would reset
genuine provider holes accumulated over years of backfill and spend the
rationed quota re-fetching them.
"""

MINUTE_TRAILING_PRIORITY_WINDOW: timedelta = timedelta(days=7)
"""How far back a minute gap counts as "trailing" for the priority phase
(slice 921).

The minute cycle walks the universe twice: a trailing phase that attempts
every symbol's gaps ending within this window (one chunk each), then a
backfill phase for everything older. Sized from the failure it exists to
prevent: on 2026-09-07 the 13:05 UTC pass spent its whole run on deep
backfill and never reached the current session, so the nightly data simply
did not arrive. A week is wide enough to absorb a multi-day outage or a long
holiday weekend and still re-attempt those sessions at priority, and narrow
enough that the trailing phase stays one chunk per active symbol (~13k
requests) rather than growing into a second backfill.
"""

MINUTE_TRAILING_MAX_CHUNKS_PER_SYMBOL: int = 1
"""Chunks the trailing phase requests per symbol before moving on (slice 921).

One. The trailing phase exists to attempt every symbol's current session
before any deep backfill, so it must not linger on one symbol's backlog — at
~13k active symbols, a second chunk each is another ~13k requests (65k
credits) ahead of the symbols still waiting for their first. Anything deeper
is backfill work and belongs to the backfill phase, which is unbounded.
"""

MINUTE_PASS_MAX_CONSECUTIVE_PROVIDER_FAILURES: int = 5
"""Consecutive provider failures that abort a minute pass (slice 921).

Precedent and value: ``PULL_MAX_CONSECUTIVE_PROVIDER_ERRORS``. One symbol's
failed response is skipped and counted; a streak is the signature of an
account- or provider-wide condition (quota exhaustion, an EODHD outage) where
every further request spends credits to learn the same thing. Counted only
for failures the provider caused — a database or lock failure must not trip
it, which is why the failure kind is threaded up the return path rather than
inferred from a collapsed TRANSIENT_FAILURE.
"""

MINUTE_CAGG_CHUNK_INTERVAL: timedelta = timedelta(days=70)
"""TimescaleDB ``chunk_time_interval`` for the four minute continuous
aggregates' materialized hypertables (slice 163).

Single source of truth. Derived from the journal wall-clock rule — chunk
interval = wall-clock span ÷ target chunk count, never data volume: 22.5 years
÷ 70 days ≈ 117 chunks per cagg, matching the healthy ``daily_*`` caggs
(70 days / ~300 chunks). Replaces the ~1.67-day interval TimescaleDB assigned
by defaulting to 10× ``minute_ohlcv``'s then-4-hour source interval, which
produced ~4,236 chunks per cagg. Rendered into migration 044 and asserted by
the ``mt data caggs repair`` pre-flight — never restate the value as a literal
elsewhere. On a cold start this is naturally satisfied: TimescaleDB sizes a new
cagg's mat hypertable at 10× the source interval, and post-043 ``minute_ohlcv``
is 7 days → 70 days automatic (migration 044 then a verified no-op).
"""

MINUTE_CAGG_COMPRESS_AFTER: timedelta = timedelta(days=14)
"""``compress_after`` for the four minute caggs' columnstore policies (slice 163).

Must be strictly **greater than** ``MINUTE_CAGG_REFRESH_START_OFFSET`` so the
columnstore policy never compresses inside the actively-refreshed head, where
the trailing refresh still rewrites rows. Was 7 days; raised to 14 when the
refresh window widened to 10 days for the weekly minute cadence. Rendered into
migrations 045 and 061 — never restate as a literal.
"""

MINUTE_COVERAGE_VIEW: str = "minute_coverage"
"""Name of the hierarchical coverage continuous aggregate over
``minute_4hour_ohlcv`` (slice 167).

Single source of truth: passed to ``assert_cagg_fresh``, rendered into
migrations 046/047/048, and referenced by tests. Never restate as a literal.
"""

DAILY_COVERAGE_VIEW: str = "daily_coverage"
"""Name of the coverage continuous aggregate over raw ``daily_ohlcv`` (slice 167).

Unlike ``MINUTE_COVERAGE_VIEW`` this one is **not** hierarchical — its source is
the raw hypertable — so the timestamps it yields are exact rather than truncated
to a parent bucket. See slice 167 D3/D7.
"""

COVERAGE_BUCKET_INTERVAL: timedelta = timedelta(days=7)
"""``time_bucket`` width for both coverage continuous aggregates (slice 167,
narrowed from 365 days by slice 169).

**Why it is no longer a year.** A refresh policy's window is truncated to whole
buckets and only re-materializes buckets *fully contained* in it, so the open
(current) bucket is never written by the policy — it is materialized once at
cagg creation and then not again until it closes. At a 365-day width that made
both hourly policies successful no-ops for 205 consecutive runs: measured on
prod 2026-08-11, both coverage caggs sat at 2025-12-26 while raw ran to
2026-08-07, and a forced full-span refresh did not move the head.

Narrowing does **not** make a policy refresh an open bucket. An explicit refresh
whose window covers the open bucket does fill it (probed on TimescaleDB 2.29.1);
the job of slice 180 does that for sessions built from trades. Narrowing bounds
how much data the policy's limitation can hide. The width therefore sets the
worst-case coverage lag of the policy directly:

    worst-case coverage lag = COVERAGE_BUCKET_INTERVAL + end_offset

At 7 days that is 7 d 4 h, down from up to a year. ``COVERAGE_CONTENT_STALENESS``
and ``COVERAGE_BUCKET_LAG_BUDGET`` are both derived from it for exactly this
reason.

**Row-count trade, measured (slice 169 Task B, not worst-case estimates).** Row
count scales as 1/width. On a prod-shaped database (12,040 daily symbols over
1962-2026; 5,871 minute symbols over 2004-2026) the actuals are:

    width   minute_coverage   daily_coverage
     365 d      ~15 k (measured, slice 167)
      30 d      708,568         3,914,188
       7 d    3,019,870        16,742,957

Read cost is linear in those rows and saturates at **one** parallel worker
(measured: flat from 1 to 16 workers), so this is a straight volume trade, not
a parallelism cliff. The 4.4-billion-row raw scan slice 167 escaped is still
two orders of magnitude away.

``timedelta`` rather than a calendar interval: TimescaleDB's ``time_bucket`` on
a ``timestamptz`` column takes a fixed-width interval, and bucket boundaries
need not align to a calendar — the buckets are a grouping device for coverage
bookkeeping, not a reporting calendar. Whole days also nest cleanly inside
``minute_coverage``'s 4-hour parent buckets.

**This width sets a hard floor on the refresh policies' ``start_offset``** —
see ``COVERAGE_REFRESH_MIN_WINDOW_BUCKETS``. Changing it moves that floor;
narrowing *relaxes* it (the floor drops from 731 days to 14 d 4 h, the one
constraint that got easier — though the offsets themselves are set by measured
cost, not by the floor).

Changing this value is a **drop-and-rebuild**, not an ``ALTER``: the width is
compiled into each cagg's view definition and TimescaleDB has no re-bucket
operation, so both caggs must be dropped, recreated, and re-materialized over
full history (migrations 051/052).
"""

COVERAGE_BUCKET_ORIGIN: datetime = datetime(2000, 1, 3, tzinfo=UTC)
"""The instant TimescaleDB's ``time_bucket`` grid is anchored to (slice 169).

The coverage caggs call ``time_bucket(interval, time)`` with no ``origin``
argument, so buckets align to the engine's documented default for day/week
intervals: 2000-01-03 00:00 UTC (a Monday). Verified empirically on
TimescaleDB 2.29.1: ``time_bucket('7 days', '2000-01-03Z')`` returns itself.

Anything that aligns refresh windows to bucket boundaries must snap to *this*
grid, not a midnight-of-2000-01-01 one: a grid offset by even a day puts every
window boundary mid-bucket, and a refresh only materializes buckets fully
contained in its window — each misaligned boundary silently strands a bucket
(measured: a 12-bucket rebuild sweep materialized 9).
"""

COVERAGE_SOURCE_TABLE: dict[str, str] = {
    MINUTE_COVERAGE_VIEW: "minute_ohlcv",
    DAILY_COVERAGE_VIEW: "daily_ohlcv",
}
"""The table each coverage cagg's freshness is measured against (slice 167).

``assert_cagg_fresh`` resolves a view's source from ``GRANULARITY_SOURCE``,
which maps granularities to *base* hypertables and therefore has no entry for
the coverage caggs. Rather than widen that map — the coverage caggs are not a
granularity — this slice supplies the source explicitly through the helper's
``source_table`` seam, consuming slice 168's helper unchanged.

**Both entries are raw hypertables, including the hierarchical minute one.**
``minute_coverage`` derives from ``minute_4hour_ohlcv``, so measuring against
its immediate parent looks more natural — but two things argue for raw. First,
mechanically: slice 168's ``_raw_max`` probes ``max(time)`` on the source, and
a cagg's time column is ``time_bucket``, so a cagg source cannot be probed.
Second, and the reason this is right rather than merely expedient: what an
operator needs from ``data_status`` is how far coverage trails *reality*, not
how far it trails an intermediate. Measuring against raw makes the verdict cover
the whole two-hop chain — exactly the bound migration 048's ``COMMENT ON VIEW``
documents. A stalled parent would otherwise leave ``minute_coverage`` looking
fresh while ``data_status`` reported months-old coverage.

The futures counterpart is not an entry here (slice 305 D1): a futures family's
tables are not caggs. ``FAMILY_PUBLICATION_LAG`` and ``source_edge`` in
``data/tick/family_edges.py`` give each futures family its source edge.
"""

COVERAGE_REFRESH_MIN_WINDOW_BUCKETS: int = 2
"""TimescaleDB's minimum refresh-window width, in buckets (slice 167 D4).

``add_continuous_aggregate_policy`` rejects a policy unless
``start_offset - end_offset >= COVERAGE_REFRESH_MIN_WINDOW_BUCKETS * bucket``,
raising ``InvalidParameterValue: policy refresh window too small``.

The engine requires it because a refresh only re-materializes buckets *fully
contained* in ``[now - start_offset, now - end_offset]``; a partially covered
bucket at either edge is skipped rather than written with a half-computed
aggregate. A window narrower than two buckets can therefore slide into a
position where it fully contains nothing and the policy silently refreshes zero
rows. Two buckets guarantees at least one is always wholly inside.

Measured on TimescaleDB 2.21.3 with a 365-day bucket and a 4 h ``end_offset``:
730 days is rejected, 731 days accepted. Recorded as a constant so the
constants test asserts the real engine constraint rather than a remembered
number, and so a future change to ``COVERAGE_BUCKET_INTERVAL`` fails loudly at
test time instead of at migration time.

This constraint never bound the pre-167 caggs: each has a bucket far smaller
than its offsets (4 h bucket / 1 day offset; 3-month bucket / 270-day offset).
The 365-day coverage bucket was the first one large relative to any sane
refresh window — which is precisely why its open bucket was never
re-materialized (slice 169). At the narrowed 7-day width the coverage caggs
rejoin the well-behaved group: the floor drops from 731 days to 14.
"""

MINUTE_CAGG_REFRESH_START_OFFSET: timedelta = timedelta(days=10)
"""``start_offset`` of the four minute caggs' own refresh policies.

Bars are materialized only if their timestamps fall inside
``[now - start_offset, now - end_offset]`` at policy time, so this must cover
the oldest bar a minute firing can write. Under the weekly
``MT_MINUTE_FIRING_DAYS`` cadence a Saturday firing lands the whole Mon-Fri
week, so Monday's bars arrive ~5.5 days old; the old 3-day window left every
Monday, Tuesday and early Wednesday unmaterialized in all four caggs from
2026-09-14 on, with the policies reporting Success. 10 days matches
``HEALTH_MINUTE_RAW_STALE_AFTER``'s sizing for the same cadence (week plus a
Monday holiday plus the firing day). A 2-hour window once froze the 5m/15m
caggs for 24 days the same way (issue #20). Incremental refresh only touches
invalidated regions, so the wider window costs ~nothing per run. Also the
**parent** window slice 167's hierarchical coverage policy must exceed (the
constants test asserts the coverage ``start_offset`` against it), and it must
stay below ``MINUTE_CAGG_COMPRESS_AFTER``. Rendered into migrations 035, 053
and 061 — one value, one source.
"""

DAILY_MONTHLY_REFRESH_START_OFFSET: timedelta = timedelta(days=120)
"""``start_offset`` of ``daily_monthly_ohlcv``'s refresh policy. The window is
``start_offset − end_offset`` (end_offset stays 30 days) and TimescaleDB
refuses a window narrower than two buckets (SQLSTATE 22023 "refresh window
too small"); the original 90 days left a 60-day window, shorter than two
31-day months, so the policy failed on month boundaries (issue #20). 120 days
leaves 90 — never fewer than two months. Rendered by migrations 035 and 054.
"""

MINUTE_CAGG_REFRESH_SCHEDULE_INTERVAL: timedelta = timedelta(hours=1)
"""``schedule_interval`` of the 1h and 4h minute caggs' refresh policies.

Measured on prod 2026-07-26 (jobs 1002/1003). Recorded here as the **parent**
hop of slice 167's two-hop coverage lag bound: raw ingest → parent cagg →
coverage cagg. Migration 048's ``COMMENT ON VIEW`` renders the documented bound
from this constant plus the coverage cadence, so the comment cannot drift from
the policies actually installed. Migration 035 owns the parent policy itself.
"""

MINUTE_COVERAGE_REFRESH_START_OFFSET: timedelta = timedelta(days=365)
"""``start_offset`` for the ``minute_coverage`` refresh policy (slice 167 D4,
re-derived at the narrowed width by slice 169 D4a).

Three constraints bind here, and the engine's is still the largest:

1. **Floor from the parent** (measured on prod 2026-07-26): the parent
   ``minute_4hour_ohlcv`` policy (job 1003) runs ``schedule_interval`` 1 h with
   ``start_offset`` 1 day, ``end_offset`` 4 h. A hierarchical cagg must
   re-materialize any parent bucket that changed since it last ran, so its
   window must exceed the parent's entire refresh window, with margin.
   365 days clears this by more than two orders of magnitude.
2. **Floor from TimescaleDB** (the binding one): ``start_offset - end_offset``
   must be at least ``COVERAGE_REFRESH_MIN_WINDOW_BUCKETS`` × the bucket width.
   At 7 days that is 14 days *of window*, so the smallest usable
   ``start_offset`` is 14 d + ``end_offset`` — not 14 d flat. Verified against
   TimescaleDB 2.29.1 with a 7-day bucket and a 4 h ``end_offset``: 14 days is
   rejected, 14 days 4 hours is the first value accepted.
   ``test_coverage_refresh_window_satisfies_timescale_minimum`` asserts this
   from the constants, so a width change fails at test time rather than against
   a live database — it caught exactly this off-by-one-end_offset during 169.
3. **Measured runtime must fit the schedule interval** (new in 169 D4a).

**Constraint 3 was measured, and it does not bind.** Slice 169 Task B measured
policy run cost against ``start_offset`` at the 7-day width, seeding real
invalidations before each run (a quiescent database has nothing to refresh, so
the earlier flat 0.023 s reading proved nothing):

    start_offset   head-only   deep backfill   nothing pending
        16 d        0.058 s       0.064 s          0.011 s
        90 d        0.063 s       1.028 s          0.128 s
       180 d        0.065 s       1.934 s          0.011 s
       365 d        0.067 s       3.588 s          0.011 s
       750 d        0.072 s       5.400 s          0.011 s

"head-only" is the steady state — the daemon appending recent bars, dirtying
only the open bucket — and it is **flat across a 47x window increase**
(0.058 → 0.072 s). That is invalidation tracking doing exactly what it claims:
window size costs nothing when only the head is dirty. "deep backfill" dirtied
500 symbols at ~20 scattered points across the *entire* window before each run;
even that adversarial shape costs 3.6 s here, **0.1% of the 1-hour schedule
interval**.

So D4a's worry — that a previously-no-op policy would overrun its interval once
it began doing real work — does not survive measurement at any candidate value.

**365 days chosen over the 14 d 4 h engine floor** because the floor is not
free: ``start_offset`` also bounds how far back a *deep backfill* can be healed
by the scheduled policy (see the residual below), and at 9 ms of steady-state
cost there is no reason to buy a two-week horizon when a one-year horizon costs
the same. 750 days was rejected: it doubles the deep-backfill run for no
additional practical coverage.

**Why the value moved at all.** 750 days was *forced* by the 365-day width's
731-day engine floor — not independently motivated — so narrowing the bucket
left it a leftover rather than a constraint, and it had to be re-derived rather
than inherited. It lands back at 365 days by measurement rather than by
accident: the number above is chosen from the cost table, not carried over.

**Caveat on the measurements.** They were taken on a quiescent host. Prod runs
the daemon concurrently, which would scale every column — but the head-only
column's *flatness* across 47x of window is a structural property of
invalidation tracking, not an artifact of an idle box. Slice 169 part 2
(Task G) takes the confirming measurement under live ingest.

This is a bound on how far back the policy will *look*, not work performed per
run: refresh is driven by TimescaleDB's invalidation tracking, so a run rewrites
only the buckets that actually changed — in steady state the current bucket for
the symbols that got new bars, ~1-2 rows per affected symbol.

**Residual hazard, deliberately accepted — and larger at this width.** A bucket
older than the window that is rewritten by a deep backfill will not be picked up
by the scheduled policy. That is the same stranding shape that produced the ~79%
under-materialization slice 163 repaired. Moving ``start_offset`` from 750 to
365 days halves that horizon, so a backfill older than one year now strands
coverage where previously one older than two years would.

This is the deliberate trade for constraint 3: an hourly policy that reliably
keeps the head current beats a wide one that may overrun its interval.

**Detected and repaired by slice 175 (issue #18).** ``assert_cagg_fresh``
compares *edges*, so a cagg with a current head and a hole in its middle
reports fresh, and ``mt data caggs verify``/``repair`` cover the minute rollup
caggs only. Slice 175 adds the coverage pair:

- ``mt data caggs rebuild-coverage --family F --verify`` compares the coverage
  cagg per window with its source over the history older than this window
  (exit 1 on any PENDING window);
- ``mt data health``'s ``coverage parity minute`` and ``coverage parity daily``
  lines judge the same thing hourly;
- ``mt data caggs repair-coverage --family F`` refreshes only the PENDING
  windows, pausing and resuming the coverage jobs itself.

At 365 days the exposure is a backfill older than one year, which is why this
value was chosen over the engine floor: at equal steady-state cost, a wider
window strands less and leaves less for the repair.
"""

MINUTE_COVERAGE_REFRESH_END_OFFSET: timedelta = timedelta(hours=4)
"""``end_offset`` for the ``minute_coverage`` refresh policy (slice 167 D4).

Matches the parent 4h cagg's own ``end_offset`` (measured: 4 h). Refreshing
closer to now than the parent itself materializes would read buckets the parent
has not yet filled, producing coverage that undercounts the trailing edge.
"""

MINUTE_COVERAGE_REFRESH_SCHEDULE_INTERVAL: timedelta = timedelta(hours=1)
"""``schedule_interval`` for the ``minute_coverage`` refresh policy (slice 167 D4).

Matches the parent's 1 h cadence (measured, job 1003). Refreshing more often than
the parent produces no new data; less often widens the documented lag bound for
no benefit.
"""

DAILY_COVERAGE_REFRESH_START_OFFSET: timedelta = timedelta(days=365)
"""``start_offset`` for the ``daily_coverage`` refresh policy (slice 167 D4,
re-derived at the narrowed width by slice 169 D4a).

``daily_coverage``'s source is the **raw** ``daily_ohlcv`` hypertable, which has
no refresh policy of its own (measured, prod 2026-07-26 — only a compression
policy, ``compress_after`` 7 days). So there is no parent refresh window to
clear; the binding constraint is TimescaleDB's two-bucket minimum window (see
``COVERAGE_REFRESH_MIN_WINDOW_BUCKETS``), identical to the minute side because
the bucket width is the same.

Matching the minute side keeps one operator-visible number rather than two.
See ``MINUTE_COVERAGE_REFRESH_START_OFFSET`` for the full derivation of why
750 days was retired: it was forced by the 365-day width's 731-day engine
floor, and leaving it would have had both hourly policies — no-ops until this
slice — begin doing real work over a 750-day window every hour.

**Covers the daily revision window.** Provider restatements and adjustment
rebasing are the reason this needs to look back at all; daily bars are expected
to stop changing after the 7-day compression horizon, so a one-year window
covers the routine case with wide margin. Older bars do arrive (the daily pass
fetches whole histories and inserts what the provider newly publishes), so
migration 069 adds a second policy from the start of history up to this offset.
The ``coverage parity daily`` health line checks the result, and
``repair-coverage --family daily`` is the manual repair (slice 175). See
``MINUTE_COVERAGE_REFRESH_START_OFFSET`` for the measured cost table behind this
value and the full statement of the residual.
"""

DAILY_COVERAGE_REFRESH_END_OFFSET: timedelta = timedelta(hours=1)
"""``end_offset`` for the ``daily_coverage`` refresh policy (slice 167 D4).

The raw source has no materialization lag to wait on, so this need only keep the
refresh off the actively-written head. 1 h is the smallest of the existing
minute-side end offsets and is well inside daily bars' once-per-session cadence.
"""

DAILY_COVERAGE_REFRESH_SCHEDULE_INTERVAL: timedelta = timedelta(hours=1)
"""``schedule_interval`` for the ``daily_coverage`` refresh policy (slice 167 D4).

Matches the minute coverage cadence. Daily bars land once per session, so this is
far more often than strictly required; the refresh is cheap (one bucket per
symbol) and a uniform cadence keeps the documented lag bound uniform.
"""

COVERAGE_CONTENT_STALENESS: timedelta = COVERAGE_BUCKET_INTERVAL + max(
    MINUTE_COVERAGE_REFRESH_END_OFFSET, DAILY_COVERAGE_REFRESH_END_OFFSET
)
"""How far a coverage cagg's **content edge** may trail its raw source before
``check_coverage_freshness`` reports it stale (slice 187 D6, re-derived by
slice 169 D3).

Distinct from ``MAX_COVERAGE_SOURCE_STALENESS``, which the generic guard applies
to *bucket* lag — ``time_bucket(width, max(time))`` on raw versus
``max(time_bucket)`` on the cagg. Both sides of that comparison are bucket
starts, so no lag smaller than one bucket width is observable (see
``cagg_freshness._raw_max``). At the old 365-day width the generic check was
outright vacuous for these two views: prod returned ``is_fresh=True, lag=0``
over a 52-day staleness on 2026-08-04.

This threshold is applied to a different measurement — ``max(last_bucket)`` on
the cagg against ``max(time)`` on its source, with **no** bucket alignment.
``last_bucket`` is a content timestamp rather than a bucket start, so the lag it
yields is real rather than structural, and no bucket width can cancel it.

Derivation, computed from the constants rather than restated (D3/D5):

    COVERAGE_BUCKET_INTERVAL                              (7 days)
  + max(end_offset) over both coverage refresh policies   (4 h)
  = 7 days 4 h

**Why the bucket width replaced ``MAX_COVERAGE_SOURCE_STALENESS`` here.** The
previous derivation (1 day + 4 h) was written for the bucket-lag check and never
accounted for the open bucket. A refresh policy's window is truncated to whole
buckets, so the open bucket is never re-materialized while open — and *no*
bucket width compatible with slice 167's purpose delivers 1-day-fresh coverage
(a ~1-day bound needs a ~1-day bucket, putting ``daily_coverage`` near 280 M
rows). The old threshold was therefore unreachable by construction and fired
permanently. A permanently-firing staleness signal is indistinguishable from a
broken one and trains operators to ignore it.

So this is a **widening**, which normally deserves suspicion — the justification
is that it corrects the threshold to describe a bound the architecture actually
provides, rather than leaving it at one the architecture can never meet. It is
*derived* from the width, not chosen: a genuine stall — a dead refresh policy, a
cagg that stops materializing — still exceeds one bucket width and still fires.
Narrowing the width from 365 to 7 days cut this threshold from a nominal
1 d 4 h that never held to a real 7 d 4 h that does.

``end_offset`` is added because a policy deliberately declines to materialize
the most recent ``end_offset`` of data — that much lag is configured, not stale.
The **larger** of the two policies' offsets is used so one threshold serves both
views without firing on a healthy one. Measured on prod ``trading`` 2026-08-04,
jobs 1107/1108: ``minute_coverage`` end_offset 4 h, ``daily_coverage`` 1 h.

**Operator consequence (PM-accepted, 2026-08-13/14, provisional not permanent):**
``mt data status`` can show a ``last_bar_ts`` up to one bucket width behind
reality without the staleness banner firing. ``/api/v1/symbols`` ranges are
unaffected — slice 187 D2's per-symbol head probe reads past the coverage
horizon. The path to a genuinely good (~8 h) bound is the floor-plus-head-probe
reshape of ``bars_summary``, GitHub issue #14, out of scope here.
"""

COVERAGE_BUCKET_LAG_BUDGET: dict[str, timedelta] = {
    MINUTE_COVERAGE_VIEW: (
        COVERAGE_BUCKET_INTERVAL
        + min(MINUTE_COVERAGE_REFRESH_START_OFFSET, MAX_COVERAGE_SOURCE_STALENESS)
        + MINUTE_COVERAGE_REFRESH_END_OFFSET
    ),
    DAILY_COVERAGE_VIEW: (
        COVERAGE_BUCKET_INTERVAL
        + min(DAILY_COVERAGE_REFRESH_START_OFFSET, MAX_COVERAGE_SOURCE_STALENESS)
        + DAILY_COVERAGE_REFRESH_END_OFFSET
    ),
}
"""Per-view override of the **generic bucket-lag** staleness budget (slice 169 D3a).

``cagg_freshness._resolve_threshold`` computes
``min(start_offset, MAX_COVERAGE_SOURCE_STALENESS) + end_offset`` and
deliberately omits a bucket-width term, because ``_raw_max`` buckets the raw
edge onto the cagg's own grid before comparing — so the structural offset
cancels exactly. **That cancellation holds only while the cagg's head bucket is
materialized.**

A refresh policy's window is truncated to whole buckets, so a cagg whose bucket
is large relative to its offsets never materializes its *open* bucket. Its
``max(time_bucket)`` then sits at the last **closed** bucket while the bucketed
raw edge sits in the **open** one, and the generic lag pins at exactly one
bucket width — permanently. Before slice 169 this did not fire only by accident:
the 365-day head bucket was written once at cagg creation, so both sides
happened to agree and the check reported ``lag=0`` over a 52-day staleness
(prod, 2026-08-04) — the false negative slice 187 D6's content-edge check was
built to work around. Narrowing the bucket removes that accident, so without
this term ``LAG_EXCEEDS_THRESHOLD`` would fire on every read of both views
forever.

    coverage bucket-lag budget = COVERAGE_BUCKET_INTERVAL
                               + min(start_offset, MAX_COVERAGE_SOURCE_STALENESS)
                               + end_offset

**Applied per view, never globally.** The seven pre-167 caggs have no entry here
and fall back to ``_resolve_threshold``'s existing formula, untouched by
construction. Their buckets are small relative to their offsets, so the open
bucket is always inside the refresh window and the cancellation genuinely holds
— widening the budget globally would blunt a real guard on seven healthy caggs
to accommodate two exceptional ones.

Carries the **value**, not a mode switch: a boolean "open-bucket tolerant" flag
was rejected (D3a) because it encodes *why* rather than *what*, leaving the
width term to be derived somewhere else, and a second view needing a different
budget for a different reason would need a second flag.

This does **not** suppress the bucket-lag signal for these views. That would
remove a real guard (a genuinely stalled or unscheduled policy) to silence a
structural offset, and the content-edge check does not subsume it — they detect
different failures, and 168 D1's ``NOT_SCHEDULED``/``LAST_RUN_FAILED`` signals
ride the same path. A genuine stall still exceeds one bucket width and fires.
"""

MINUTE_CAGG_MAINTENANCE_STATEMENT_TIMEOUT: str = "1800s"
"""PostgreSQL statement_timeout for the ``mt data caggs verify``/``repair``
prod parity and sweep queries (slice 163).

Precedent: ``MINUTE_COVERAGE_INDEX_STATEMENT_TIMEOUT``. Must exceed the cost of
a single-window ``refresh_continuous_aggregate`` + parity ``COUNT(*)`` over one
70-day window on the 4.4-billion-row raw table.

**Sized from measurement, not estimate.** The original 300s was set from the 4h
cagg (17-62 s/window) and held for 1h (max 181 s) and 15m (max ~200 s), but the
5m sweep crossed it on prod at window 103/119: per-window cost climbed
268.8 s -> 287.5 s -> 305.7 s with raw volume and the refresh INSERT was
cancelled mid-sweep. Per-window cost scales with both raw volume *and* bucket
density, so the ceiling must clear the worst case — the finest granularity over
the densest years — not the granularity that happened to be measured first.
1800s leaves ~5x headroom over the observed 5m peak.

This bounds a single statement, not the sweep: a genuinely stuck query still
gets cancelled, just not a legitimately slow one. On timeout or client
interrupt, the maintenance code cancels the server-side backend (journal
20260720 discipline) before raising — never leaves a runaway query on prod.
"""

EODHD_DAILY_QUOTA: int = 100_000
"""EODHD All-In-One plan: maximum API credits per UTC day."""

EODHD_PER_MINUTE_BURST: int = 1000
"""EODHD All-In-One plan: maximum API credits per rolling 60-second window.

Bursting up to this rate is allowed at any time, subject to the daily quota
above. Daemon throttling targets this as the short-window ceiling — NOT a
flattened average like 14/min or 70/min, which is the daily quota divided
by minutes-per-day and is not a meaningful operational limit.
"""

EODHD_INTRADAY_CALL_COST: int = 5
"""Credits charged per /intraday call (1-minute bars, ≤120-day window)."""

EODHD_EOD_CALL_COST: int = 1
"""Credits charged per /eod call (per-symbol daily history)."""

EODHD_BULK_EOD_BASE_COST: int = 100
"""Credits charged per /eod-bulk-last-day call covering a full exchange.

Note: when the ``symbols`` parameter is used, an ADDITIONAL 1 credit per
requested ticker is charged (e.g. 10 symbols = 110 credits). The
``symbols`` parameter is NOT supported for ``type=splits`` or
``type=dividends`` — those calls cover the entire exchange and cost a
flat 100 credits.
"""

DAILY_REFRESH_TRAILING_SESSIONS: int = 5
"""Completed sessions the steady-state daily pass re-reads on every run.

EODHD's volume for a session is not final when the pass first stores it, a
few hours after the close: of the bars stored one day after their session,
16% to 52% of the large names were more than 0.5% short of the final figure
(five sessions, 2026-09 to 2026-12), while bars stored three or more days
after were right. Each re-read session is one dated bulk call
(``EODHD_BULK_EOD_BASE_COST`` credits).
"""

DAILY_BAR_REVISION_DAYS: int = 14
"""How far back from the newest fetched bar a stored daily bar may be rewritten.

A bar stored the evening of its session is preliminary: on 2026-10-19 and
2026-12-01 about one stock in ten had an open, high or low that EODHD later
changed, and the later value agreed with a second provider 97% of the time.
Bars older than this keep their stored values: the weekly, monthly and
quarterly rollups are refreshed by policy only over recent windows, so a
rewrite of older history would leave them stale with nothing to say so.
"""


class DailyMode(StrEnum):
    """Operating mode for the daemon's daily acquisition cycle."""

    BACKFILL = "BACKFILL"
    """Per-symbol /eod calls: used when any scope member has unresolved gaps."""

    STEADY_STATE = "STEADY_STATE"
    """One /eod-bulk-last-day call for the full exchange: used when all scope
    members are caught up (no UNKNOWN gaps)."""


class FetchEntryPoint(StrEnum):
    """Which entry point drove a daemon fetch — the `via=` log marker (slice 165).

    A log-field discriminator only: nothing branches on it. StrEnum rather
    than bare str so the two valid values live in one place and a typo'd
    call site is a type error, not a silently wrong log field
    (code review 165 F002; same pattern as DailyMode above).
    """

    CYCLE = "cycle"
    """Long-running daemon cycle (`run_minute_cycle` / `run_daily_cycle`)."""

    REFETCH = "refetch"
    """Single-shot operator command (`run_minute_refetch` / `run_daily_refetch`,
    i.e. `mt data pull 1m|1d`)."""


class MinutePassPhase(StrEnum):
    """Which phase of a minute pass is running (slice 921).

    A minute pass walks the active universe twice: TRAILING attempts every
    symbol's current session first (bounded to
    ``MINUTE_TRAILING_MAX_CHUNKS_PER_SYMBOL`` and floored at
    ``MINUTE_TRAILING_PRIORITY_WINDOW``), then BACKFILL walks everything older
    without either bound. The phase is a value, not a log string: the pass
    outcome and the process exit code both depend on WHICH phase aborted, so
    it must be comparable rather than reconstructed from log text.
    """

    TRAILING = "trailing"
    """Current-session priority walk. Seeds; one chunk per symbol."""

    BACKFILL = "backfill"
    """Deep-history walk. Does not seed (the trailing walk already did) and is
    unbounded in chunks per symbol."""


class CycleGranularity(StrEnum):
    """Granularity tokens for daemon cycles and acquisition bookkeeping.

    These are the values stored in ``data_gaps.granularity`` and
    ``acquisition_state.granularity``, and the members of the runner's
    ``RunnerConfig.granularities`` set.

    **Not interchangeable with :class:`Granularity`**, which carries OHLCV
    *request* tokens (``"1d"``, ``"1m"``) for the query layer. The two
    vocabularies overlap conceptually and share nothing textually; conflating
    them produces a silent no-match rather than an error. Introduced by slice
    912 because these values were previously bare literals at every comparison
    site, which the project's single-definition-site rule forbids.
    """

    DAILY = "daily"
    MINUTE = "minute"


class Granularity(StrEnum):
    """Canonical granularity tokens for OHLCV data requests.

    See :class:`CycleGranularity` for the daemon/bookkeeping vocabulary; these
    are request tokens and the two are not interchangeable.
    """

    M1 = "1m"
    M5 = "5m"
    M15 = "15m"
    H1 = "1h"
    H4 = "4h"
    D1 = "1d"
    W1 = "1w"
    MO1 = "1mo"
    Q1 = "1q"


GRANULARITY_SOURCE: dict[Granularity, str] = {
    Granularity.M1: "minute_ohlcv",
    Granularity.M5: "minute_5min_ohlcv",
    Granularity.M15: "minute_15min_ohlcv",
    Granularity.H1: "minute_hourly_ohlcv",
    Granularity.H4: "minute_4hour_ohlcv",
    Granularity.D1: "daily_ohlcv",
    Granularity.W1: "daily_weekly_ohlcv",
    Granularity.MO1: "daily_monthly_ohlcv",
    Granularity.Q1: "daily_quarterly_ohlcv",
}

CAGG_BASE_GRANULARITY: dict[Granularity, Granularity] = {
    Granularity.M1: Granularity.M1,
    Granularity.M5: Granularity.M1,
    Granularity.M15: Granularity.M1,
    Granularity.H1: Granularity.M1,
    Granularity.H4: Granularity.M1,
    Granularity.D1: Granularity.D1,
    Granularity.W1: Granularity.D1,
    Granularity.MO1: Granularity.D1,
    Granularity.Q1: Granularity.D1,
}
"""The raw hypertable each granularity derives from, as a granularity.

The four minute caggs materialize from ``minute_ohlcv``; the three daily caggs
from ``daily_ohlcv``. The two base granularities map to themselves, which is how
callers distinguish "this is a cagg" from "this is the source" without parsing
view names. Used with GRANULARITY_SOURCE to resolve a cagg view to the raw table
its freshness is measured against (slice 168) — never infer this from a name
prefix.
"""

MINUTE_OHLCV_TABLE: str = GRANULARITY_SOURCE[Granularity.M1]
"""The raw minute hypertable — the source of truth all four minute caggs derive
from. Derived from GRANULARITY_SOURCE so the name has exactly one definition."""

MINUTE_CAGG_GRANULARITIES: tuple[Granularity, ...] = (
    Granularity.M5,
    Granularity.M15,
    Granularity.H1,
    Granularity.H4,
)
"""The four minute continuous aggregates, in ascending bucket width — the
canonical order for reporting and for resolving user granularity input. This is
NOT a repair sweep order; per-granularity repair sequencing is an operator
decision (see cagg_repair.REPAIR_RUN_ORDER)."""

DAILY_OHLCV_TABLE: str = GRANULARITY_SOURCE[Granularity.D1]
"""The raw daily hypertable — the source of truth the three daily rollup caggs
and ``daily_coverage`` derive from. Derived from GRANULARITY_SOURCE so the name
has exactly one definition."""

MINUTE_CAGG_BUCKET_WIDTH: Final[dict[Granularity, timedelta]] = {
    Granularity.M5: timedelta(minutes=5),
    Granularity.M15: timedelta(minutes=15),
    Granularity.H1: timedelta(hours=1),
    Granularity.H4: timedelta(hours=4),
}
"""``time_bucket`` width of each minute rollup. Migration 033 spelled these out
for the current rollups; the eligible ``_next`` rollups (slice 172) render
them, and their refresh ``end_offset``, from here."""

CAGG_NEXT_SUFFIX: Final[str] = "_next"
"""Suffix of the eligible replacement minute caggs built beside the current
ones (slice 172). Never spell a ``_next`` name out; use ``target_view_name``."""

CAGG_PREV_SUFFIX: Final[str] = "_prev"
"""Suffix the replaced minute caggs carry between migration 064's renames and
its drops (slice 173)."""


class CaggTarget(StrEnum):
    """Which set of minute caggs a maintenance command acts on (slice 172)."""

    CURRENT = "current"
    NEXT = "next"


class RepairOrder(StrEnum):
    """Window order of a ``caggs repair`` sweep (slice 172)."""

    OLDEST_FIRST = "oldest-first"
    NEWEST_FIRST = "newest-first"


def target_view_name(view: str, target: CaggTarget) -> str:
    """The name of ``view`` in ``target``'s set: unchanged for CURRENT, with
    ``CAGG_NEXT_SUFFIX`` for NEXT (slice 172)."""
    return view + CAGG_NEXT_SUFFIX if target is CaggTarget.NEXT else view


DAILY_CAGG_GRANULARITIES: tuple[Granularity, ...] = (
    Granularity.W1,
    Granularity.MO1,
    Granularity.Q1,
)
"""The three daily rollup continuous aggregates, in ascending bucket width —
the same canonical ordering as MINUTE_CAGG_GRANULARITIES. Does NOT include
``daily_coverage``: coverage is not a granularity rollup and has no Granularity
member, so callers needing the full set of caggs materializing from
``daily_ohlcv`` must add DAILY_COVERAGE_VIEW explicitly."""


@dataclass(frozen=True)
class DbSessionSettings:
    """Per-connection session settings applied by a pool's ``configure`` hook.

    Only the two values that differ between workload shapes are carried here;
    every other ``SET`` a DB class issues is a property of that class, not of
    the workload, and is deliberately not parameterized (slice 186 D1).
    """

    work_mem: str
    statement_timeout: str


DB_BULK_SESSION: Final[DbSessionSettings] = DbSessionSettings(
    work_mem="512MB", statement_timeout="300s"
)
"""Session settings for bulk and analytics paths — CLI, daemon, backfills.

These are the values every DB class has used since slice 152; naming them
changes nothing. They remain the default for every consumer that does not ask
for something else, which is what keeps the API's tighter budget (see
:data:`API_SERVING_SESSION`) from leaking into a COPY or a universe-wide scan.
"""

API_SERVING_SESSION: Final[DbSessionSettings] = DbSessionSettings(
    work_mem="64MB", statement_timeout="20s"
)
"""Session settings for the serving API's three connection pools (186 D1).

``statement_timeout`` 20s: every serving read path is sub-second to a few
seconds after slices 163/166/167 — bars ``1d`` over five years measured 2–4 s,
a cold ``/health`` coverage probe 3.19 s — and
:data:`API_MAX_BARS_PER_REQUEST` bounds the largest admitted request. 20 s is a
comfortable multiple of the worst legitimate call and still fails fast enough
to be a real limit. Operator-settable via ``MT_API_STATEMENT_TIMEOUT``.

``work_mem`` 64MB: allocated *per sort/hash/materialize node per query*, not
per connection, so the 512 MB bulk value understates rather than overstates its
ceiling across 26 pooled connections. 512 MB was chosen for bulk COPY and
universe-wide aggregation; a single-symbol windowed read sorts a bounded row
set, for which 64 MB is ample. Not operator-settable (D9).
"""

API_GZIP_LEVEL: Final[int] = 1
"""gzip level for API responses, measured (2026-11-01) on a ceiling-sized ES
tick response (14.3 MB msgpack): level 1 → 1.70 MB in 199 ms, 6 → 1.32 MB in
441 ms, 9 (Starlette's default) → 1.17 MB in 1,112 ms. Level 1 takes most of
the size cut at a fifth of the CPU. Time-series bodies are compressed off the
event loop (``serialization.send_timeseries``); every other response goes
through ``GZipMiddleware`` at this level.
"""

API_MAX_BARS_PER_REQUEST: Final[int] = 75_000
"""Default ceiling on the rows a single API response may carry (186 D4, 188 D8).

One ceiling for the whole API: equity bars, Kalshi candlesticks and trades, and
the scoped Kalshi catalog lists. A second setting with the same number would be
two things to keep in step.

**Two enforcement styles, for a measured reason.** The bars path estimates from
the request window alone (``api_server/routes/bars.py``), so a rejected request
costs one comparison and touches no database. The Kalshi paths take an exact
``count(*)`` first and refuse on the real number (188 D4): their row density is
not a function of the window — a quiet market yields no candle for a period it
was nonetheless asked for, and a market's trade rate varies by orders of
magnitude — so a window estimate would be wrong in both directions. The count is
milliseconds against an indexed range, and it lets the 422 quote the actual
number of rows the client asked for.

A worst-case dense bars response at this ceiling is roughly 8–10 MB JSON /
3.5–4 MB msgpack; a ceiling-sized Kalshi candle response measured 34.80 MB
(2026-09-13), because a candle carries sixteen decimal strings where a bar
carries five floats. The ceiling bounds rows, not bytes.

**The environment variable keeps its historical ``BARS`` name** —
``MT_API_MAX_BARS_PER_REQUEST`` — deliberately. It is an operator-facing name
that predates the Kalshi routes; renaming it would break existing deployments
for a cosmetic gain. Do not rename it.

75,000 is the agreed compromise (PM, 2026-08-03): it puts ``1m`` at ~113 days —
more than a single call needs for a three-month chart — while leaving ``5m``
and coarser effectively unbounded for normal use. Operator-settable via
``MT_API_MAX_BARS_PER_REQUEST``; this is a policy starting point, not a
commitment.
"""

MAX_SESSION_MINUTES_PER_REQUEST: Final[int] = 195_000
"""Default ceiling on the minutes a session bars request reads (slice 174 D6).

A ``session=regular|extended`` request is built at read time from 1m bars, so its
cost follows the phase minutes it covers, not the bars it returns. Measured on
production 2026-11-20 (``user/notes/174-session-minute-measurement.md``): SPY,
``1h`` regular, adjusted, 20 runs per window ending 2026-11-13, p95 0.53 s at 3
months (25,350 minutes), 1.04 s at 12 months (97,740), 2.65 s at 24 months
(195,090), 5.28 s at 36 months (293,010). The default is the largest measured
count with p95 within 5 s (a quarter of the 20 s statement timeout), rounded
down. Operator-settable via ``MT_API_MAX_SESSION_MINUTES``. The row ceiling
(:data:`API_MAX_BARS_PER_REQUEST`) applies as well.
"""

API_MAX_TICK_BAR_TRADES: Final[int] = 2_000_000
"""Default ceiling on the stored trades one tick-bar request may scan (308 D5).

A tick-bar request is admitted on its work, which the ingest ledger gives
exactly before anything is read; the bars it returns stay bounded by
:data:`API_MAX_BARS_PER_REQUEST` while cutting. 2,000,000 is about five median
ES sessions or about 24 GC sessions. It is lowered if the Phase 7 measurement
at the limit (issue #75) misses the 10 s bound. Operator-settable via
``MT_API_MAX_TICK_BAR_TRADES``.
"""

API_MAX_TIME_BAR_TRADES: Final[int] = 2_000_000
"""Default ceiling on the stored trades one request may cut into time bars (309).

A time-bar request whose sessions are cut from ticks is admitted on the trades
it reads, from the ingest ledger, before any tick is read. Measured on
production 2026-11-15 (``user/notes/309-time-bar-measurement.md``): ES ``c.0``
at ``1m``, the run 2024-11-25..2024-12-03 (7 sessions, 1,995,794 trades) cut in
1.09-1.14 s against the 10 s bound; a median session (346,615 trades) in 0.18 s.
So the 308 value holds. Operator-settable via ``MT_API_MAX_TIME_BAR_TRADES``.
"""

# -- Batch latest quotes (`GET /api/v1/quotes`, slice 191) ---------------------
# Plain ints, not timedeltas: callers wrap them in ``timedelta(...)`` where they
# are used, so the doc gate's ``<!-- from: -->`` markers match the values.


class AssetClass(StrEnum):
    """``instruments.asset_class`` values the universe rebuild writes.

    Stocks and ETFs are both ``equity``; quotes serves only that class (191).
    """

    EQUITY = "equity"
    INDEX = "index"


class QuoteStatus(StrEnum):
    """A quote row's status, checked in this order, first match wins (191 D3)."""

    UNKNOWN_SYMBOL = "unknown_symbol"
    NO_RECENT_CLOSE = "no_recent_close"
    REALTIME_UNAVAILABLE = "realtime_unavailable"
    OK = "ok"


class QuoteBasis(StrEnum):
    """What a filled quote row's prices are (191 D3)."""

    DAILY_CLOSE = "daily_close"
    """Raw latest close, split-adjusted previous close (191 D2, a third price
    basis beside ``/bars`` ``adjusted=true`` and ``adjusted=false``)."""


API_MAX_QUOTE_SYMBOLS: Final[int] = 100
"""Most distinct symbols one ``/api/v1/quotes`` request may name (191 D5)."""

QUOTE_LOOKBACK_DAYS: Final[int] = 31
"""Days back a quote looks for daily bars; a known equity with none in this
window is ``no_recent_close`` (191 D1, D3)."""

DAILY_CLOSE_PUBLICATION_ALLOWANCE_HOURS: Final[int] = 9
"""Hours after a session's close by which its daily close should be stored (191 D8).

Production, 2026-11-19: the 00:35 UTC daily pass wrote the first rows 3.6 h after a
21:00 UTC close and was complete by about 01:35 UTC. ``MINUTE_PROVIDER_PUBLICATION_LAG``
measures the intraday endpoint and does not apply."""

EXPECTED_SESSION_SEARCH_DAYS: Final[int] = 14
"""Days back the expected-session lookup searches the calendar (191 D8)."""

INTRADAY_MINUTES_PER_TRADING_DAY: Final[int] = 960
"""Minutes of intraday coverage in a dense trading day, measured (not assumed).

Queried on prod ``trading`` 2026-08-03 for 2024-06-10: the store covers
**08:00–23:59 UTC** (16 h — EODHD US intraday includes extended hours). AAPL
returned 960 ``1m`` bars that day, SPY 724 (sparse minutes), SPY 187 ``5m``
bars against a 192-bucket ceiling. The dense case is the one an admission cap
must survive, so 960 is the input — deliberately **not** the 390-minute regular
session, which would understate a real request by 2.5x.
"""

GRANULARITY_BAR_MINUTES: Final[dict[Granularity, int]] = {
    Granularity.M1: 1,
    Granularity.M5: 5,
    Granularity.M15: 15,
    Granularity.H1: 60,
    Granularity.H4: 240,
}
"""Bucket width in minutes for the five intraday granularities.

Daily and coarser grains are excluded on purpose: their bar counts do not
derive from a minute width. See :data:`BARS_PER_TRADING_DAY`.
"""


TRADING_DAYS_PER_CALENDAR_DAY: Final[float] = 252 / 365
"""US equity trading days per calendar day — the span estimator's conversion."""

BARS_PER_TRADING_DAY: Final[dict[Granularity, float]] = {
    **{
        granularity: INTRADAY_MINUTES_PER_TRADING_DAY / minutes
        for granularity, minutes in GRANULARITY_BAR_MINUTES.items()
    },
    Granularity.D1: 1.0,
    Granularity.W1: 1 / 5,
    Granularity.MO1: 1 / 21,
    Granularity.Q1: 1 / 63,
}
"""Bars a dense symbol produces per trading day, for every granularity.

Intraday values are **derived** from
:data:`INTRADAY_MINUTES_PER_TRADING_DAY` / :data:`GRANULARITY_BAR_MINUTES`, so
correcting the measurement corrects every span limit at once. Daily and coarser
values are the calendar's own ratios. No per-granularity maximum span is
written anywhere — it is computed from this table and the live ceiling.
"""


# -- Off-tape prints (slice 171) ----------------------------------------------


class OffTape(IntFlag):
    """Which of a minute bar's prices are off-tape (slice 171).

    Stored in ``minute_ohlcv.off_tape``: ``NULL`` = not evaluated, ``0`` =
    evaluated and clean. The eligible-value SQL renders from these bits.
    """

    OPEN = 1
    HIGH = 2
    LOW = 4
    CLOSE = 8
    ALL = 15


OFF_TAPE_PRICE_BITS: Final[dict[str, OffTape]] = {
    "open": OffTape.OPEN,
    "high": OffTape.HIGH,
    "low": OffTape.LOW,
    "close": OffTape.CLOSE,
}
"""Each ``minute_ohlcv`` price column and the bit that marks it (slice 171)."""


class PrintMode(StrEnum):
    """Which prints a bars read serves (slice 171): raw or tape-eligible."""

    ALL = "all"
    ELIGIBLE = "eligible"


class SessionMode(StrEnum):
    """How intraday bars are bucketed (slice 174).

    ``utc``: UTC-aligned buckets from the rollups (the default). ``regular``:
    buckets anchored at the regular open, regular hours only. ``extended``:
    pre, regular and post phases, each bucketed from its own start.
    """

    UTC = "utc"
    REGULAR = "regular"
    EXTENDED = "extended"


class BarStamp(StrEnum):
    """Which end of its period a bar or candle row's stamp is; a response states
    it once, beside the bar width."""

    PERIOD_START = "period_start"
    PERIOD_END = "period_end"


class SessionPhase(StrEnum):
    """A part of an exchange session; a session bar never crosses one (174 D2)."""

    PRE = "pre"
    REGULAR = "regular"
    POST = "post"


OFF_TAPE_DAY_TZ: Final[ZoneInfo] = ZoneInfo("America/New_York")
"""Timezone whose calendar date defines a detector day (slice 171)."""

OFF_TAPE_REGULAR_MINUTES_ET: Final[tuple[int, int]] = (9 * 60 + 30, 16 * 60)
"""Regular hours as ET minutes of the day, ``[start, end)``; for reporting
regular-hours marks in calibration and tests (slice 171)."""

OFF_TAPE_WINDOW_BARS: Final[int] = 10
"""Detector K: bars on each side whose median close forms the envelope (171)."""

OFF_TAPE_SCALE_MULTIPLE: Final[float] = 12.0
"""Detector M: threshold multiple of the median |close change| (slice 171).

Calibrated 2026-10-16: the starting 10 marked META 2026-07-29 16:04's real
earnings low; 11-20 pass every fixture.
"""

OFF_TAPE_MIN_FRACTION: Final[float] = 0.003
"""Detector R: threshold floor as a fraction of the close (slice 171)."""

OFF_TAPE_MIN_ABSOLUTE: Final[float] = 0.02
"""Detector threshold floor in dollars (slice 171, PM decision 2026-10-16).

Tick-bound prices have a zero median close change, so without it the
threshold fell to about two ticks and marked slow real dips in illiquid names.
"""

OFF_TAPE_SHARE_FLOOR: Final[float] = 0.0017
"""Lowest healthy share of a day's bars with an off-tape mark (slice 180 D2).

The check judges the newest session, so this is for bars built from trades, which
are marked by sale condition. Half the lowest share (0.35%) measured 2026-12-26
over three sessions: 2023-07-12, 2024-06-12 and 2026-12-08.
"""

OFF_TAPE_SHARE_CEILING: Final[float] = 0.0126
"""Highest healthy share of a day's bars with an off-tape mark (slice 180 D2).

Twice the highest share in the same measurement (0.63%).
"""

OFF_TAPE_SWEEP_LOCK_TIMEOUT: Final[str] = "30s"
"""lock_timeout for one chunk rewrite in the off-tape sweep (slice 171)."""

OFF_TAPE_SWEEP_STATEMENT_TIMEOUT: Final[str] = "30min"
"""statement_timeout for each statement of one off-tape sweep chunk rewrite
(#36). The longest statement is the UPDATE or recompression of one chunk; a
whole production-sized chunk (10.1 M rows) measured about 400 s on the test
cluster, so 30 min is a 4x margin that still ends a hung statement."""

OFF_TAPE_SWEEP_KEEPALIVE_IDLE_SECONDS: Final[int] = 60
OFF_TAPE_SWEEP_KEEPALIVE_INTERVAL_SECONDS: Final[int] = 10
OFF_TAPE_SWEEP_KEEPALIVE_COUNT: Final[int] = 6
"""TCP keepalives on the sweep's connection (#36): a dead peer is detected
about two minutes after traffic stops, instead of never."""

DEFAULT_PRINT_MODE: Final[PrintMode] = PrintMode.ELIGIBLE
"""What a bars read serves when the caller does not say (slice 173)."""

PRINTS_ALL_1M_ONLY_MESSAGE: Final[str] = (
    "prints=all is served at 1m only; roll up the 1m bars"
)
"""Rejection for prints=all above 1m: the rollups hold eligible values only
(slice 173)."""


# ---------------------------------------------------------------------------
# Daily symbol-list update (slice 176)
# ---------------------------------------------------------------------------

OHLCV_CAGG_VIEWS: Final[tuple[str, ...]] = tuple(
    view
    for view in GRANULARITY_SOURCE.values()
    if view not in (MINUTE_OHLCV_TABLE, DAILY_OHLCV_TABLE)
)
"""The seven OHLCV continuous aggregates, in ``mt data caggs`` order: every
``GRANULARITY_SOURCE`` entry except its two raw tables. Coverage caggs are
judged through ``check_coverage_freshness`` (their source is not in
``GRANULARITY_SOURCE``)."""

SYMBOL_MOVED_TABLES: Final[tuple[str, ...]] = (
    "daily_ohlcv",
    "minute_ohlcv",
    "splits",
    "dividends",
    "universe_members",
    "data_gaps",
    "acquisition_state",
    "instruments",
)
"""Tables whose ``symbol`` column ``move_history`` renames when a ticker's
previous holder moves to its ``_old`` symbol (176 D3)."""

SYMBOL_KEYED_ROLLUP_VIEWS: Final[tuple[str, ...]] = (
    *OHLCV_CAGG_VIEWS,
    MINUTE_COVERAGE_VIEW,
    DAILY_COVERAGE_VIEW,
)
"""Continuous aggregates keyed by symbol; their stored tables are renamed by
``rename_symbol_in_rollups`` (176 D3, D4)."""

_STAGED_UNDER_INSTRUMENT_ID: Final[str] = (
    "rows carry the instrument_id; publishing deletes those whose instrument has "
    "another ticker by then, and they are pulled again (180 D4)"
)

SYMBOL_TABLES_NOT_MOVED: Final[dict[str, str]] = {
    "minute_stage_bars": _STAGED_UNDER_INSTRUMENT_ID,
    "minute_stage_symbols": _STAGED_UNDER_INSTRUMENT_ID,
}
"""Tables with a ``symbol`` column that a move leaves alone, each with its
reason (176 D3)."""

SYMBOL_LIST_UPDATE_DAEMON_BUDGET: Final[timedelta] = timedelta(minutes=20)
"""How long the daily pass lets the symbol-list update run before the rest of
its checks and moves become pending (176 D1)."""

SYMBOL_LIST_UPDATE_LOCK_KEY: Final[int] = 176_000_001
"""Session advisory lock held for a whole symbol-list update (176 D1). Clear of
``SYNC_ADVISORY_LOCK_KEY`` (262_000_001), ``TICK_ACQUISITION_LOCK_KEY``
(220_000_001), ``TICK_INGEST_LOCK_KEY`` (220_000_002) and the coverage repair
keys (175_000_001, 175_000_002)."""

MINUTE_PUBLISH_LOCK_KEY: Final[int] = 180_000_001
"""Transaction advisory lock of the minute writers (180 D4). Publishing a session
takes it exclusively, every other writer of minute bars shared, so a publish
excludes them all without holding a lock per symbol. Clear of the keys listed at
``SYMBOL_LIST_UPDATE_LOCK_KEY``."""

SYMBOL_MOVE_STATEMENT_TIMEOUT: Final[timedelta] = timedelta(minutes=10)
"""``statement_timeout`` for one ticker's move transaction (176 D3)."""

SYMBOL_LIST_MAX_DELIST_FRACTION: Final[float] = 0.20
"""Largest share of active rows one run may mark delisted; above it the run
refuses to write (176 D6)."""

HEALTH_SYMBOL_LIST_STALE_AFTER: Final[timedelta] = timedelta(hours=36)
"""A ``symbols`` run older than this fails the ``symbol list`` check: a day and a
half, so one missed daily firing fails it (176 D9)."""

HEALTH_ROLLUP_REFRESH_PENDING_AFTER: Final[timedelta] = timedelta(hours=24)
"""A ``rollup_refresh_pending`` row older than this fails the ``symbol list``
check (176 D9)."""


# ---------------------------------------------------------------------------
# Minute volume against daily volume (slice 178)
# ---------------------------------------------------------------------------

OVERNIGHT_VOLUME_FIRST_SESSION: Final[date] = date(2026, 12, 7)
"""First session whose daily volume includes the evening before (178 D1).

US overnight trading began the night before it. From this session a daily bar
counts from the previous session's extended close; earlier ones count the ET
calendar day. Checked with Alpaca trades on 30 stocks on 2026-12-08 and
2026-12-14: every ratio is within 1% over the later span."""

OVERNIGHT_VOLUME_LAST_SESSION_BEFORE: Final[date] = date(2026, 12, 4)
"""The session before :data:`OVERNIGHT_VOLUME_FIRST_SESSION` (180 D4). It ends at
its extended close: the evening after it counts toward the next session."""

MINUTE_VOLUME_LIQUID_MIN_SHARES: Final[int] = 1_000_000
"""Least as-traded daily volume for a symbol to be judged (178 D2)."""

MINUTE_VOLUME_MIN_SYMBOLS: Final[int] = 500
"""Fewer liquid symbols with minute bars than this is too few to judge (178 D2).
The lowest count measured is 1,152, on 2020-06-01."""

MINUTE_VOLUME_RATIO_MIN: Final[Decimal] = Decimal("0.95")
MINUTE_VOLUME_RATIO_MAX: Final[Decimal] = Decimal("1.05")
"""The band, ends included, of minute volume over daily volume (178 D3). Centred
on 1 for every provider. At 2% the daily bar's own later revisions would put
about twice as many symbols above it as at 5%."""

MINUTE_VOLUME_MAX_OUT_OF_BAND: Final[Decimal] = Decimal("0.25")
"""Largest share of judged symbols outside the band in a sound session (178 D3).
Daily revisions alone reach 8.1% (2026-12-04) and the least wrong faulty session
measured is at 52.8% (2022-03-09)."""

SCORECARD_REPEAT_MIN_DAILY_SHARE: Final[Decimal] = Decimal("0.005")
"""Least share of daily volume for an after-close minute to count as a possible
copy of the closing auction (178 D6)."""

SCORECARD_REPEAT_VOLUME_TOLERANCE: Final[Decimal] = Decimal("0.02")
"""How far below the largest minute of a repeated block the others may be
(178 D6). Copies measured differ by up to 1.96%."""

SCORECARD_SYMBOLS: Final[tuple[str, ...]] = ("JPM", "XOM", "IBM", "AAPL", "IWM")
"""What ``mt data minute-scorecard`` looks at (178 D6): three NYSE stocks, a
NASDAQ stock and an NYSE Arca ETF."""

SCORECARD_SESSIONS: Final[tuple[date, ...]] = (
    date(2026, 12, 1),
    date(2026, 11, 27),
    date(2026, 12, 8),
)
"""Its default sessions (178 D6): a regular day, an early close, and one with
overnight trading whose EODHD volume is incomplete."""

ALPACA_TRADES_PAGE_LIMIT: Final[int] = 10_000
"""Trades per page asked of Alpaca; the most it serves (178 D7)."""

ALPACA_MAX_PAGES_PER_SYMBOL: Final[int] = 500
"""Pages of one symbol and span after which a fetch is an error (178 D7). The
most measured is 71."""

ALPACA_TRADES_DELAY: Final[timedelta] = timedelta(minutes=15)
"""How far Alpaca's free plan runs behind: a span must have ended at least this
long ago (178 D7)."""

ALPACA_SYMBOLS_PER_REQUEST: Final[int] = 100
"""Symbols asked of Alpaca in one batch (180 D1). A session's 12,000 symbols then
make some 120 batches, each small enough to repeat after a stop."""

ALPACA_MAX_PAGES_PER_BATCH: Final[int] = 20_000
"""Pages of one batch after which a pull is an error (180 D1). A whole session
needs 8,500 to 13,200."""

ALPACA_RATE_LIMIT_WAIT_S: Final[float] = 60.0
"""Seconds to wait after an HTTP 429 that does not say when the allowance comes
back (180 D1). The free plan counts requests per minute."""

ALPACA_MAX_RATE_LIMIT_ANSWERS: Final[int] = 10
"""HTTP 429 answers in a row to one page after which a pull is an error (180 D1)."""

ALPACA_LIVE_FIRST_SESSION: Final[date] = OVERNIGHT_VOLUME_FIRST_SESSION
"""From this session on, minute bars come from Alpaca's trades alone (180 D6).

EODHD's own are unusable from it on: they leave out the overnight trades and much
of the day (measured 2026-12-21; slice 178's check puts its sessions out of band).
There is nothing to compare with, so these sessions are loaded unjudged."""

ALPACA_MINUTE_FIRST_SESSION: Final[date] = date(2023, 6, 20)
"""The oldest session the loader replaces (180 D7). Earlier ones keep EODHD's bars.

The first with widespread repeated auction volume at EODHD: 177 symbols were out
of band and the number rose from there; the session before it, 2023-06-16, had 25."""

ALPACA_IDENTITY_TOLERANCE: Final[Decimal] = Decimal("0.01")
"""How far the regular-hours high and low of trade-built bars may lie from the
stored daily bar's for the symbol to count as the same company (180 D7). Tickers
are reused, and another company's prices are rarely this close on both ends."""

MINUTE_LOAD_STOP_BEFORE_FIRING: Final[timedelta] = timedelta(minutes=30)
"""How long before the next minute firing a running pass stops (180 D10). The timer
does not start a pass while one runs, so an overrun would skip the night's session.
Publishing a history week is the longest step that can still be running then."""

MINUTE_LOAD_STATEMENT_TIMEOUT: Final[timedelta] = timedelta(minutes=30)
"""How long one statement of the minute loader may run (180 D10). The longest one
writes the bars of one session, which takes minutes; a statement that is still
running after this is stuck, and the pass must not wait for it until the next firing."""

MINUTE_LOAD_MAX_PUBLISH_TRIES: Final[int] = 5
"""Times a session or week is pulled and published before the loader gives up. A
try fails when a ticker changed since its bars were staged, which is rare."""
