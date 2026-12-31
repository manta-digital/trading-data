---
docType: tasks
slice: replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon
project: trading-data
lld: user/slices/195-slice.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon.md
parent: user/architecture/140-slices.data-quality-operations.md
dependencies:
- 176
- 178
- 180
projectState: 'State when this file starts, on the slice branch: files 1 to 4 are
  done. No nightly step and no operator command asks EODHD for data any more, except
  refresh-sp500. Its account route, the credits in the API and the overview, the quota
  code and the key are still there. The minute migration track ends at 084.

  '
dateCreated: 20261231
dateUpdated: 20261231
status: not_started
revision_number: 1
---

# Tasks: Replace EODHD (5 of 5: the removal)

## Context Summary

- Part 5 of slice 195, stage 5: a last copy of EODHD's indexes, then its client, quota code, settings and key go.
- Decisions implemented: D10 (`/api/v1/credits` stays and reports nothing), D11 (the S&P 500 snapshot goes), and the stage 5 column of "What Is Deleted, and When".
- The conventions and the rule for existing tests in file 1 apply here.
- Stays, by the design: `EodhdType`, `ProviderType.EODHD`, and the columns `eodhd_type`, `eodhd_exchange` and `delisted_at_eodhd`, which get a comment.
- Next planned slice: none.

**Decided during the breakdown** (the design is updated to match)

- *The last copy is made by the cutover script with a request of its own.* EODHD's client is deleted in the same release, and the script needs one address and the key only this once. It reads the key from the checkout's `.env` and removes it afterwards. So `eodhd.com` still appears in `scripts/`, and the success criterion looks at `src/` only, as the design says.
- *`mt` does not start with a removed setting still in its `.env`.* So from Task 50 until Step 4 of this cutover, no `mt` command and no rerun of an older cutover works from this branch in a checkout that reads the main `.env`. The slice's worktree therefore has an `.env` of its own, without the two settings.

## Tasks

### Task 47: The credits report nothing (effort 2)

- [ ] **Change `api/credit_report.py`, the operations route and its model** (D10)
  - [ ] `read_credits` reads no key, makes no call and returns the new text. `CreditsRecord` keeps its fields and loses `from_usage`.
  - [ ] The route needs no thread pool of its own: `make_credit_executor` and `app.state.credit_executor` go.
- [ ] **Take the credits line out of `mt data overview`**: `cli/commands/overview.py`, `cli/overview_types.py`, `cli/rendering/overview.py`
- [ ] **Delete `api/eodhd_account.py`** and the constants in `constants.py` that only it uses, `EODHD_USER_ENDPOINT` and `EODHD_ACCOUNT_TIMEOUT_SECONDS`
- [ ] **Update `docs/api/`** (`reference.md`, `agents.md`, `openapi.json` by `scripts/dump_openapi.py`) and the lines of `README.md` on the credits in the overview and the API
- [ ] **Test it**
  - [ ] `GET /api/v1/credits` answers 200 with exactly the body of the API Contracts, without a key set.
  - [ ] The overview, as text and as JSON, has no credits.
- [ ] **Update the existing tests**: `test_credit_report.py`, `test_operations*.py`, `test_overview*.py`, `test_api_docs.py`, and the load tests 189 and 922 (D10). `test_eodhd_account.py` goes.

**Commit**: `feat: report that no provider sells credits`

### Task 48: The S&P 500 snapshot goes (effort 1)

- [ ] **Remove** (D11) `mt data lists refresh-sp500`, its functions in `data/lists.py`, `config/lists/sp500-snapshot.txt`, and the comment in `config/symbol-lists.yaml` that names it. Also the lines in `README.md`, and the docstring of `data/lists.py`
- [ ] **Test it**: the list `sp500` still loads with its 503 symbols; the command is unknown. The `refresh-sp500` cases of `test_lists.py` and `test_cli_lists.py` go.

**Commit**: `refactor: remove the S&P 500 snapshot command`

### Task 49: The quota code and the client go (effort 3)

- [ ] **Remove the quota bucket** from its callers first: `daemon/runner.py`, `daemon/daily.py`, `cli/commands/data.py`, `cli/commands/symbol_list.py`
- [ ] **Delete** `acquisition/quota.py`, `api/eodhd_sync.py`, `quality/migrate_cold_start.py`, `scripts/probe_eodhd_adjustment.py`, and the remaining `EODHD_*` constants of the design's table
  - [ ] `redact_token` goes with the client. Confirm that no address with a key is left that would need it.
- [ ] **Correct the texts** that describe EODHD as a present source: comments and docstrings in `src/`, among them `logging.py`, `constants.py` and `DAILY_BAR_REVISION_DAYS`. The three columns get a Python comment where migration 015 in `market/schema/migrations/minute.py` declares them; no migration is written for it.
- [ ] **Update the existing tests** of the design's table for stage 5. `test_quota.py`, `test_eodhd_retry.py` and `test_migrate_cold_start.py` go; `test_migrations_046_047.py` loses its cold-start case.
- [ ] **Success criteria**
  - [ ] `rg "QuotaBucket|QUOTA_BUCKET_VAR|CallType|eodhd_get|eodhd_sync|eodhd_account|redact_token|migrate_cold_start|probe_eodhd|refresh.sp500|sp500-snapshot" src test scripts deploy config` finds nothing.
  - [ ] `rg "EODHD_(USER|ACCOUNT|DAILY|PER|EOD|BULK)" src test scripts deploy` finds nothing but the setting `MT_EODHD_DAILY_LIMIT`, which Task 50 removes.
  - [ ] `rg -i "eodhd\.com|api_token" src/` finds nothing.

**Commit**: `refactor: delete EODHD's client and quota code`

### Task 50: The key and the last settings go (effort 2)

- [ ] **Remove `MT_EODHD_API_KEY` and `MT_EODHD_DAILY_LIMIT`** by the design's rule for a removed setting: the fields `eodhd_api_key` and `eodhd_daily_limit` in `config/__init__.py`, an entry with its reason for each in `REMOVED_SETTINGS`, and `SERVICE_ENV_REMOVED_KEYS`; in one commit with `.env_sample`, `deploy/manta-trading.env.example` and `README.md`
- [ ] **Test it**
  - [ ] `mt` refuses to start with either set, and the message names the setting.
  - [ ] The installer takes both out of an env file and leaves every other line.
  - [ ] `mt data migrate status` starts in an empty folder with `.env_sample` as `.env`, and with the shipped env example.
- [ ] **Update the existing tests**: `test_settings.py`, `test_install_production.py`, and those that set the key, such as `test_data_health.py`, `test_data_init.py`, `test_provider_auth.py`, `test_auto_extend_daemon.py`, `test_daemon_run.py`, `test_daemon_list_drains.py`
- [ ] **Success criteria**
  - [ ] `rg "eodhd_api_key|eodhd_daily_limit" src` finds nothing. `rg "MT_EODHD_" src test scripts deploy .env_sample README.md` finds only the two lists of removed settings and their tests.

**Commit**: `refactor: remove the EODHD settings`

### Task 51: The last copy and the cutover (effort 3)

- [ ] **Write `scripts/cutover_195_remove.py`** (Migration Plan, stage 5). Its steps:
  - [ ] Step 1: Refuse unless `require_passed("corporate-actions")`, `/data/backup/195-provider-compare/` exists, no cron line holds `provider-compare`, and `read_history_weeks` is empty.
  - [ ] Step 2: Save every index row whose exchange is not `CALC`, ended ones included, to `/data/backup/eodhd-indexes-final-{date}/`, one file each, written under a temporary name and renamed. A rerun looks for an existing `eodhd-indexes-final-*`, goes on in it and skips the files that open.
    - [ ] The request is `https://eodhd.com/api/eod/{ticker}` with `fmt=json`, the whole history in one answer. The ticker is the stored symbol for one that ends in `.INDX`, otherwise the symbol with `.US` (`^TNX.US`).
  - [ ] Step 3: Check the copy: a file for every index, each opens, and none ends too early. An ended index must reach its `delisted_date`; a kept one the last session before the date in the name of `195-ended-indexes-{stamp}.csv`, when EODHD stopped being its source. An index EODHD no longer knows is written to a list in the folder, with the answer. Anything else stops the script.
  - [ ] Step 4: Hold the timers, remove both settings from the checkout's `.env` as in Task 45a, install the release, which cleans the production env file.
  - [ ] Step 5: Restart the services and release the timers. Run `mt data migrate status` in the checkout, to show that its settings load. Then run `sudo mt-run data health` and print its rows.
  - [ ] The key is in no output, error or file. The request goes through one function. Its errors name the symbol and the status, never the address.
  - [ ] `--dry-run` prints the number of indexes to save, and asks for one of them to show that the key works.
- [ ] **Save two real answers** by that function to `test/fixtures/eodhd/`, cut to 20 rows, with a README: one index that EODHD still updates, and its answer to a symbol it does not know
- [ ] **Test it** (EODHD served from these two)
  - [ ] Killed after every step and run again: the end state is that of an undisturbed run. The key goes only after the copy is checked, and a rerun after that does not ask for it.
  - [ ] Killed while it writes a file: the rerun asks for that index again. A rerun on the next day uses the same folder.
  - [ ] A `.CALC` row is not asked for. A kept index whose file ends before the switch stops the script; an ended one whose file reaches its `delisted_date` passes.
  - [ ] A broken file, a missing file, a refused request: it stops, and the key is still there.
  - [ ] A failing request does not show the key.

**Commit**: `feat: add the cutover that removes EODHD`

### Task 52: Close the slice (effort 2)

- [ ] **Amend `140-arch`**: EODHD's backfill, refetch, constants and known data limitations, and the passages that name `refresh-sp500` and `sp500-snapshot.txt`
- [ ] **Update** the runbook, `reference/daily-price-quality.md`, `README.md` and `CHANGELOG.md`. None names EODHD as a source any more; where they describe stored data, they say until when it came from EODHD.
- [ ] **Run everything once**
  - [ ] Unit tier, integration tier, format, lint, types. Compare with Task 1; nothing new fails.
  - [ ] `test_167_data_status_nfr.py`, `test_189_operations_nfr.py`, `test_922_overview_nfr.py`.
  - [ ] Walkthrough step 6: in the worktree, and in an empty folder with `.env_sample` as `.env`.
- [ ] **Success criteria**
  - [ ] `rg -i "eodhd\.com|api_token" src/` finds nothing, and `mt data migrate status` starts in the worktree and in the empty folder.
  - [ ] No design success criterion is left without evidence. Shown by the tests: volume after a split, a ticker change, the four spin-offs. Shown on production in Phase 7 by `mt data health` (`stock bars`, `indexes`), `mt data daily market-day {date} --dry-run` (0 not stored) and `mt data indexes check` (no active index without a line).
  - [ ] All five task files are checked off, with their notes.

**Commit**: `docs: describe trading-data without EODHD`

## In Phase 7, After This File's Commits

Release, `scripts/cutover_195_remove.py`, then `sudo mt-run data health` after the next daily pass. The key is needed until the script's Step 4. EODHD's subscription has no use once that pass has run without it.
