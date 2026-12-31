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
revision_number: 3
---

# Tasks: Replace EODHD (5 of 5: the removal)

## Context Summary

- Part 5 of slice 195, stage 5: a last copy of EODHD's indexes, then its client, quota code, settings and key go.
- Decisions implemented: D10 (`/api/v1/credits` stays and reports nothing), D11 (the S&P 500 snapshot goes), and the stage 5 column of "What Is Deleted, and When".
- The conventions and the rule for existing tests in file 1 apply here.
- Stays, by the design: `EodhdType`, `ProviderType.EODHD`, and the columns `eodhd_type`, `eodhd_exchange` and `delisted_at_eodhd`, which get a comment.
- Next planned slice: none.

**Decided during the breakdown** (the design is updated to match)

- *The last copy is made by the cutover script with a request of its own.* EODHD's client is deleted in the same release, and the script needs one address and the key only this once. It reads the key from the main checkout's `.env` and removes it afterwards. So `eodhd.com` still appears in `scripts/`, and the success criterion looks at `src/` only, as the design says.
- *`mt` does not start with a removed setting still in its `.env`.* So from Task 50 until Step 4 of this cutover, no `mt` command and no rerun of an older cutover works from this branch in a checkout that reads the main `.env`. The slice's worktree therefore has an `.env` of its own, without the two settings.

## Tasks

### Task 47: The credits report nothing (effort 2)

- [ ] **Change the operations route and its model** (D10)
  - [ ] `get_credits` returns `CreditsResponse(credits=None, error=NO_CREDITS)`. `NO_CREDITS` is a constant beside the route with the text of the API Contracts. It reads no setting and needs no thread. `CreditsRecord` keeps its fields and loses `from_usage`.
  - [ ] Delete `api/credit_report.py`: with no provider to ask, nothing in it is needed.
  - [ ] `make_credit_executor` and `CREDIT_EXECUTOR_THREADS` go from `routes/operations.py`, and the docstrings there on the executor, the credit line and the key. In `api_server/app.py` the import, `app.state.credit_executor`, its shutdown and the comments on it and on `eodhd_api_key` go.
- [ ] **Take the credits line out of `mt data overview`**
  - [ ] `cli/commands/overview.py`: the call of `read_credits`, the parameter `fetch_credits`, `_credits_text` and the re-exports.
  - [ ] `cli/overview_types.py`: the fields `credits`, `credits_error` and `credits_text` of both types, the import of `CreditUsage` and the re-exports of `CREDITS_NO_KEY` and `credits_unavailable`.
  - [ ] `cli/rendering/overview.py`: the line, and both keys of the JSON form.
- [ ] **Delete `api/eodhd_account.py`** and the constants in `constants.py` that only it and the load tests 189 and 922 use, `EODHD_USER_ENDPOINT` and `EODHD_ACCOUNT_TIMEOUT_SECONDS`. The docstring of `OVERVIEW_DB_CONNECT_TIMEOUT_SECONDS` no longer speaks of the other half of the budget
- [ ] **Update `docs/api/`** (`reference.md`, `agents.md`, `openapi.json` by `scripts/dump_openapi.py`) and the lines of `README.md` on the credits in the overview and the API
- [ ] **Test it**
  - [ ] `GET /api/v1/credits` answers 200 with exactly the body of the API Contracts, without a key set.
  - [ ] The overview, as text and as JSON, has no credits.
- [ ] **Update the existing tests**: `test_operations*.py`, `test_overview*.py`, `test_api_docs.py`, `test_app.py` (its cases of the credit executor go), and the load tests 189 and 922 (D10). `test_credit_report.py` and `test_eodhd_account.py` go.
- [ ] **Success criteria**
  - [ ] `rg "credit_executor|CREDIT_EXECUTOR|from_usage|CreditUsage|CreditReport|CREDITS_NO_KEY|credits_unavailable|read_credits|credit_report|eodhd_account" src test scripts` finds nothing, and the API starts.

### Task 48: The S&P 500 snapshot goes (effort 1)

- [ ] **Remove** (D11) `mt data lists refresh-sp500`, `_validate_credentials` in `cli/commands/data.py`, whose last caller it is, its functions in `data/lists.py`, `config/lists/sp500-snapshot.txt`, and the comment in `config/symbol-lists.yaml` that names it. Also the lines in `README.md`, and the docstring of `data/lists.py`
- [ ] **Test it**: the list `sp500` still loads with its 503 symbols; the command is unknown. The `refresh-sp500` cases of `test_lists.py` and `test_cli_lists.py` go. `test_146_part1_nfrs.py` names its own temporary list `sp500-snapshot.txt`; it gets another name.

**Commit**: `feat: report no credits, remove the S&P 500 snapshot`

### Task 49a: Nothing takes a quota bucket any more (effort 2)

- [ ] **Remove the quota bucket** from its callers: `daemon/runner.py`, `daemon/daily.py`, `cli/commands/data.py`, `cli/commands/symbol_list.py`. The `except QuotaWaitAborted` clauses in `daily.py` go with the reads they guarded, if stage 4 has left one. `QUOTA_BUCKET_VAR` itself stays in `runner.py` until Task 49b, because the client still reads it
- [ ] **Update the existing tests** that build a bucket, by the design's table for stage 5
- [ ] **Success criteria**
  - [ ] `rg "QuotaBucket|QUOTA_BUCKET_VAR|CallType|QuotaWaitAborted" src` finds only `acquisition/quota.py`, `api/eodhd_sync.py`, the definition of `QUOTA_BUCKET_VAR` in `runner.py` and the comment in `acquisition/outcomes.py`.

**Commit**: `refactor: remove the quota bucket from the daily pass`

### Task 49b: The quota code and the client go (effort 2)

- [ ] **Delete** `acquisition/quota.py`, `api/eodhd_sync.py`, `quality/migrate_cold_start.py`, `scripts/probe_eodhd_adjustment.py`, `QUOTA_BUCKET_VAR`, and the remaining `EODHD_*` constants of the design's table
  - [ ] `redact_token` goes with the client. Its callers went before: `symbol_list_update.py` in Task 34d, `credit_report.py` in Task 47. Confirm that no address with a key is left that would need it.
- [ ] **Correct the texts** that describe EODHD as a present source: comments and docstrings in `src/`, among them `logging.py` (which names `api_token`), `acquisition/outcomes.py` (which names the bucket), `constants.py` and `DAILY_BAR_REVISION_DAYS`. The three columns get a Python comment where migration 015 in `market/schema/migrations/minute.py` declares them; no migration is written for it.
- [ ] **Update the existing tests**: `test_quota.py`, `test_eodhd_retry.py` and `test_migrate_cold_start.py` go; `test_migrations_046_047.py` loses its cold-start case.
- [ ] **Success criteria**
  - [ ] `rg "QuotaBucket|QUOTA_BUCKET_VAR|QuotaWaitAborted|CallType|eodhd_get|eodhd_sync|eodhd_account|redact_token|migrate_cold_start|probe_eodhd|refresh.sp500|sp500-snapshot" src test scripts deploy config` finds nothing.
  - [ ] `rg "EODHD_(USER|ACCOUNT|DAILY|PER|EOD|BULK)" src test scripts deploy` finds nothing but the setting `MT_EODHD_DAILY_LIMIT`, which Task 50 removes.
  - [ ] `rg -i "eodhd\.com|api_token" src/` finds nothing.

**Commit**: `refactor: delete EODHD's client and quota code`

### Task 50: The key and the last settings go (effort 2)

- [ ] **Give the slice's worktree an `.env` of its own**, before anything else in this task
  - [ ] If `.env` is a link, replace it by a copy of the file it points to. Then take the two settings out of the copy with `env_remove_keys` (Task 45a). The main checkout's file is not touched: the cutover needs its key.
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

- [ ] **Read the key** by one function of the script, called only when an index is about to be asked for, so that a rerun with a complete copy needs no key: `MT_EODHD_API_KEY` in the `.env` of the main checkout, the one `git worktree list` names first. It reads the file as text, because `Settings` refuses that key now, and stops with the file's path when it is not there.
- [ ] **Write `scripts/cutover_195_remove.py`** (Migration Plan, stage 5). Its steps:
  - [ ] Step 1: Refuse unless `require_passed("corporate-actions")`, `/data/backup/195-provider-compare/` exists, no cron line holds `provider-compare`, and `read_history_weeks` is empty.
  - [ ] Step 2: Save every index row whose exchange is not `CALC`, ended ones included, to `/data/backup/eodhd-indexes-final-{date}/`, one file each, written under a temporary name and renamed. A rerun looks for an existing `eodhd-indexes-final-*`, goes on in it and skips the files that open.
    - [ ] The request is `https://eodhd.com/api/eod/{ticker}` with `fmt=json`, the whole history in one answer. The ticker is the stored symbol for one that ends in `.INDX`, otherwise the symbol with `.US` (`^TNX.US`).
  - [ ] Step 3: Check the copy: a file for every index, each opens, and none ends too early. An ended index must reach its `delisted_date`; a kept one the last session before the date in the name of `195-ended-indexes-{stamp}.csv`, when EODHD stopped being its source. An index EODHD no longer knows is written to a list in the folder, with the answer. Anything else stops the script.
  - [ ] Step 4: Hold the timers, remove both settings from the main checkout's `.env` as in Task 45a, install the release, which cleans the production env file.
  - [ ] Step 5: Restart the services and release the timers. Run `mt data migrate status` in the main checkout and `sudo mt-run data health`, and print its rows. This shows that both start without the key. That a daily pass runs without it shows after the next one (Phase 7).
  - [ ] The key is in no output, error or file. The request goes through one function. Its errors name the symbol and the status, never the address.
  - [ ] `--dry-run` prints the number of indexes to save, and asks for one of them to show that the key works.
- [ ] **Save three real answers** to `test/fixtures/eodhd/`, cut to their 20 newest rows, with a README: a kept index that EODHD still updates, an ended one, and its answer to a symbol it does not know. Add the subcommand `eodhd` to `scripts/cut_195_fixtures.py` for it. It loads the functions for the key and the request from `cutover_195_remove.py`, and is run once in this task
- [ ] **Test it** (EODHD served from these three)
  - [ ] Step 1 refuses for each of its four reasons on its own, and asks EODHD for nothing: no PASS of `corporate-actions`, no copy of the comparison, a cron line with `provider-compare`, a week in `read_history_weeks`.
  - [ ] Killed after every step and run again: the end state is that of an undisturbed run. The key goes only after the copy is checked, and a rerun after that does not ask for it.
  - [ ] Killed while it writes a file: the rerun asks for that index again. A rerun on the next day uses the same folder.
  - [ ] A `.CALC` row is not asked for. A kept index whose file ends before the switch stops the script. The ended one passes with a `delisted_date` its file reaches, and stops the script with one a day later than its last row.
  - [ ] An index EODHD does not know is on the list in the folder, with the answer, and does not stop the script.
  - [ ] `--dry-run` asks for one index, writes no file and changes no `.env`. Without the key it stops and names the file.
  - [ ] A broken file, a missing file, a refused request: it stops, and the key is still there.
  - [ ] A failing request does not show the key.

**Commit**: `feat: add the cutover that removes EODHD`

### Task 52: Close the slice (effort 2)

- [ ] **Amend `140-arch`**: EODHD's backfill, refetch, constants and known data limitations, and the passages that name `refresh-sp500` and `sp500-snapshot.txt`
- [ ] **Update** `runbooks/100-production-operations.md`, `reference/daily-price-quality.md`, `README.md` and `CHANGELOG.md`. None names EODHD as a source any more; where they describe stored data, they say until when it came from EODHD.
- [ ] **Run everything once**
  - [ ] Unit tier, integration tier, format, lint, types. Compare with Task 1 of file 1; nothing new fails.
  - [ ] In `test/load/`, every file this slice changed, and the status read: `test_146_part1_nfrs.py`, `test_146_part2_nfrs.py`, `test_167_data_status_nfr.py`, `test_189_operations_nfr.py`, `test_922_overview_nfr.py`.
  - [ ] Walkthrough step 6: in the worktree, and in an empty folder with `.env_sample` as `.env`.
- [ ] **Success criteria**
  - [ ] `rg -i "eodhd\.com|api_token" src/` finds nothing, and `mt data migrate status` starts in the worktree and in the empty folder.
  - [ ] The design's success criteria that a test can show have a passing one, noted here by name: volume after a split, a ticker change, the four spin-offs. The others are listed below under Phase 7.
  - [ ] All five task files are checked off, with their notes.

**Commit**: `docs: describe trading-data without EODHD`

## In Phase 7, After This File's Commits

1. Release (tag and push), then `scripts/cutover_195_remove.py`, which installs it. The key is needed until the script's Step 4.
2. After the next daily pass, the evidence for the success criteria that only production can show:
   - `sudo mt-run data health`: the pass ran without the key, and `stock bars` and `indexes` pass.
   - `sudo mt-run data daily market-day {last session} --dry-run`: 0 matching bars are not stored.
   - `sudo mt-run data indexes check`: no active index without a line.
3. EODHD's subscription has no use once that pass has run.
