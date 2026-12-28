# Scripts Directory

Utility scripts for database management, testing, and maintenance.

## Database Scripts

### verify_750_migration.sql
Verification script for Slice 750 foundation tables migration.

**Usage in DataGrip:**
1. Open the script in DataGrip
2. Select your `trading_test` database connection
3. Run the entire script (Ctrl/Cmd + Enter)

**Usage from command line:**
```bash
source .env
PGPASSWORD="$TRADING_PSQL_PASSWORD" psql \
  -h "$TRADING_PSQL_HOST" \
  -U "$TRADING_PSQL_USER" \
  -d "$TRADING_PSQL_DB" \
  -f scripts/verify_750_migration.sql
```

**What it checks:**
- Table existence (instruments, provider_symbol_mapping, trading_calendars, etc.)
- Row counts and data summaries
- Sample data from each table
- New columns on minute_ohlcv
- Indexes and foreign key constraints

## Python Test Scripts

### test_foundation_manual.py
Manual integration test for Slice 750 foundation Python modules.

**Usage:**
```bash
source .env
python scripts/test_foundation_manual.py
```

**What it tests:**
- AdjustmentPolicy enums and validation
- DataVersion dataclass
- OHLCV consistency validation
- InstrumentRegistry database operations:
  - Lookup by canonical ID
  - Lookup by provider symbol
  - Historical lookups with date ranges
  - List instruments with filters
  - Cache behavior verification

**Prerequisites:**
- Database migrations must be run first
- Seed data must be loaded
- Environment variables configured (.env file)

## Host Operations

### cutover_265_trades.py
Cuts slice 265 (Kalshi public trades) over to production on manta9000: holds the
Kalshi timer, runs `deploy/install-production.sh --ref`, renames
`MT_KALSHI_CANDLE_*` → `MT_KALSHI_COLLECTION_*` in `/etc/manta-trading.env`,
applies the `kalshi` migration track, fires one supervised pass, writes the
completion record to `project-documents/user/notes/`, and releases the timer.

**Usage (dev checkout root, after the release tag is pushed):**
```bash
uv run python scripts/cutover_265_trades.py v0.11.0
```
Exit 0 means every check in the report passed. Each step is check-then-act, so
a failed run is fixed and re-run with the same command.

### kalshi_endpoint_costs.py
Prints Kalshi's per-endpoint request costs (`GET /account/endpoint_costs`) as
JSON. The endpoint is authenticated, so the script exits non-zero — naming the
missing variables — when the given env file holds no key pair. Read once for
the 267 design; nothing in the application uses it.

**Usage (on manta9000, where the key is installed):**
```bash
sudo uv run python scripts/kalshi_endpoint_costs.py --env-file /etc/manta-trading.env
```

### backfill_kalshi_archive.py
Stores the archived Kalshi markets, and their trades since 2026-01-01, that the
first archive walk missed. Writes to production and holds the Kalshi timer
while it runs. Repeatable; `--cursor-file` continues where a run stopped.

```bash
uv run python scripts/backfill_kalshi_archive.py --series KXA,KXB
uv run python scripts/backfill_kalshi_archive.py --created-before 2025-12-31 \
    --cursor-file ~/kalshi-archive.cursor
```

### cutover_267_historical.py
Cuts slice 267 (Kalshi historical backfill phase) over to production: holds
the Kalshi timer, installs the ref, applies `kalshi_007_historical_surface`,
fires the first supervised pass (the archive walk — hours; fires again if the
cap saved a cursor), fires once more after the walk to measure Criterion 6,
writes the report to `project-documents/user/notes/`, and releases the timer.
Shared host helpers live in `cutover_common.py`; the report parsing is unit
tested in `test/unit/test_cutover_267.py`.

**Usage (dev checkout root, after the release tag is pushed):**
```bash
uv run python scripts/cutover_267_historical.py v0.12.0
```

## Other Scripts

### update-guides
Updates AI project guide symlinks (existing script).
