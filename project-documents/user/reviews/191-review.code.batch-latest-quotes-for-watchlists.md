---
docType: review
layer: project
reviewType: code
slice: batch-latest-quotes-for-watchlists
targetKind: slice
rulesSource: project
projectRules: [general.md, python.md, sql.md, testing.md]
project: trading-data
verdict: CONCERNS
verdictSource: derived
sourceDocument: project-documents/user/slices/191-slice.batch-latest-quotes-for-watchlists.md
aiModel: haiku-line-pass
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261202
dateUpdated: 20261202
reviewedSha: a76c75013989006e151d3ec0724f1ef4c4a5a6e1
reviewedBlob: 4bf9b3d5552760cc170dd8917444c21e21d56ea9
reviewedBlobCurrent: true
injected: []
filesRead:
  - "src/manta_trading/api_server/app.py"
  - ".git/logs/refs/heads/191-slice.batch-latest-quotes-for-watchlists"
  - "src/manta_trading/data/adjustment/k_factor.py"
  - "src/manta_trading/api_server/routes/operations.py"
  - "src/manta_trading/api_server/models/responses.py"
  - "src/manta_trading/api_server/routes/bars.py"
searches:
  - "grep . in /home/manta/source/repos/manta/trading-data/src/manta_trading/api_server/quote_rows.py"
  - "list_files **/{quote_rows,latest_quotes,quotes}.py in /home/manta/source/repos/manta/trading-data"
  - "list_files **/test_{quotes,quote_rows,latest_quotes,quote_constants,191_quotes_nfr}*.py in /home/manta/source/repos/manta/trading-data"
  - "grep quotes_router|AssetClass|QuoteStatus in /home/manta/source/repos/manta/trading-data/src"
  - "grep 191-slice in /home/manta/source/repos/manta/trading-data/.git"
  - "list_files **/*quote*.py in /home/manta/source/repos/manta"
  - "list_files .git/worktrees/*/HEAD in /home/manta/source/repos/manta/trading-data"
  - "list_files {src/manta_trading/api_server/quote_rows.py,src/manta_trading/api_server/routes/quotes.py,src/manta_trading/market/latest_quotes.py,src/manta_trading/api_server/models/quotes.py,test/unit/api_server/test_quote_rows.py,test/unit/api_server/test_quotes_route.py,test/unit/market/test_latest_quotes.py,t\u2026 in /home/manta/source/repos/manta/trading-data-191-work"
  - "grep quote in /home/manta/source/repos/manta/trading-data-191-work/src/manta_trading"
  - "list_files * in /home/manta/source/repos/manta/trading-data-191-work"
  - "grep API_MAX_QUOTE_SYMBOLS|read_latest_quotes|build_quotes in /home/manta/source/repos/manta"
  - "list_files src/manta_trading/api_server/{quote_rows,models/quotes,routes/quotes}.py in /home/manta/source/repos/manta/trading-data-191-work"
  - "grep ^from enum|^from typing|^import|StrEnum|DAILY_PASS_FIRING_TIMES_UTC|US_EQUITY_CALENDAR_ID\\b|^class AssetClass|^class QuoteStatus|^class QuoteBasis|API_SERVING_SESSION\\b|^API_MAX_QUOTE|QUOTE_LOOKBACK in /home/manta/source/repos/manta/trading-data/src/manta_trading/constants.py"
  - "grep class Split\\b|def compute_k_factor|ex_date|ratio_to|ratio_from in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/adjustment/k_factor.py"
  - "grep GATEWAY_TIMEOUT_RESPONSE|UNPROCESSABLE|def get_db_pool|US_EQUITY_CALENDAR_IDS\\b|EODHD_INDEX_EXCHANGE\\s*=|class EodhdType|def get_logger in /home/manta/source/repos/manta/trading-data/src"
  - "grep run_in_executor|make_credit_executor|ThreadPoolExecutor in /home/manta/source/repos/manta/trading-data/src/manta_trading/api_server"
  - "grep \"equity\"|'equity'|\"index\"\\b in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep mro|__mro__ in /home/manta/source/repos/manta/trading-data/.venv/lib/python3.12/site-packages/psycopg/adapt.py"
  - "grep asyncio_mode|pytest-timeout|pytest_timeout|pytest-asyncio|anyio in /home/manta/source/repos/manta/trading-data/pyproject.toml"
  - "grep __mro__ in /home/manta/source/repos/manta/trading-data/.venv/lib/python3.12/site-packages/psycopg"
  - "grep mro in /home/manta/source/repos/manta/trading-data/.venv/lib/python3.12/site-packages/psycopg/_adapters_map.py"
  - "grep _committed_artifact|ARTIFACT|openapi\\.(json|yaml)|\\.json\" in /home/manta/source/repos/manta/trading-data/test/unit/api_server/test_openapi_artifact.py"
  - "grep use_attribute_docstrings|lifespan_context|ASGITransport|HTTP_422_UNPROCESSABLE_CONTENT\\s*[:=] in /home/manta/source/repos/manta/trading-data"
  - "grep HTTP_422_UNPROCESSABLE_CONTENT in /home/manta/source/repos/manta/trading-data/.venv/lib/python3.12/site-packages/fastapi/status.py"
  - "grep CREATE TABLE[^;]*\\b(daily_ohlcv|trading_sessions|splits|instruments)\\b in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema"
  - "grep pythonpath|testpaths|rootdir|conftest in /home/manta/source/repos/manta/trading-data/pyproject.toml"
  - "grep ^from (support|test_support|fixtures|helpers)\\w*\\.|^from \\w+_support\\.|^from \\w+\\.seed import in /home/manta/source/repos/manta/trading-data/test"
  - "grep COMMON_STOCK|class EodhdType|^EODHD_INDEX_EXCHANGE in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep daily_ohlcv|CREATE TABLE.*(splits|trading_sessions|instruments)|ratio_to|session_close_utc|first_data_date|eodhd_exchange in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema/migrations/daily.py"
  - "grep CREATE TABLE[^\\n]*(splits|trading_sessions|instruments)\\b|session_close_utc|ratio_to NUMERIC|first_data_date in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep def symbol_exists|symbol_exists in /home/manta/source/repos/manta/trading-data/src/manta_trading/api_server"
  - "grep import status as http_status|from fastapi import status in /home/manta/source/repos/manta/trading-data/src/manta_trading/api_server"
  - "grep MINUTE_PROVIDER_PUBLICATION_LAG\\s*[:=]|use_attribute_docstrings|\"pydantic[^\"]*\"|^class (AssetClass|QuoteStatus|QuoteBasis)\\b in /home/manta/source/repos/manta/trading-data"
turns: 44
promptTokens: 1397478
cachedTokens: 1233027
cacheWriteTokens: 164413
completionTokens: 64593
durationSeconds: 283.4
costUsd: 0.153793
squadronVersion: 0.24.49
findings:
  - id: F001
    severity: concern
    category: correctness
    summary: "A previous close that quantizes to zero raises an uncaught DivisionByZero and fails the whole batch"
    location: "src/manta_trading/api_server/quote_rows.py#_priced"
  - id: F002
    severity: concern
    category: error-handling-observability
    summary: "A damaged trading calendar becomes a null with no server-side log"
    location: "src/manta_trading/market/latest_quotes.py#_read_expected_session"
  - id: F003
    severity: note
    category: correctness
    summary: "`read_latest_quotes` requires distinct symbols, but nothing enforces it"
    location: "src/manta_trading/market/latest_quotes.py#_read_bars"
  - id: F004
    severity: note
    category: other
    summary: "The OpenAPI artifact was not verifiable from the scope"
    location: "test/unit/api_server/test_openapi_artifact.py:56"
  - id: F005
    severity: pass
    category: correctness
    summary: "The split window and k-factor arithmetic agree with `compute_k_factor`"
    location: "src/manta_trading/api_server/quote_rows.py#_in_window"
  - id: F006
    severity: pass
    category: other
    summary: "New enums and cross-module dependencies resolve on `main`"
    location: "src/manta_trading/constants.py"
  - id: F007
    severity: note
    category: documentation-drift
    summary: "Module docstring places `latest_quotes.py` in the wrong layer"
    location: "src/manta_trading/api_server/queries.py:4"
---

# Review: code — slice 191

**Verdict:** CONCERNS
**Model:** haiku-line-pass

## Recipe

Recipe `haiku-line-pass`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 8 findings | $0.1388 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 1 findings | $0.0150 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| haiku-xhigh | documentation-drift | CONCERN | src/manta_trading/api_server/app.py:244-283 | The quotes 504 body advises narrowing a range, which quotes does not have |
| haiku-xhigh | performance-resource | CONCERN | src/manta_trading/api_server/routes/quotes.py\#get_quotes | The quotes route does CPU work on the event loop with no sub-millisecond bound |

## Findings

### [CONCERN] A previous close that quantizes to zero raises an uncaught DivisionByZero and fails the whole batch

`_priced` guards only `previous.close <= 0`, before the split multiply and the quantize. It does not check the quantized result. Take a raw close of `0.0001` with a 2-for-1 split in the window: `k = 0.5`, so `previous.close * k = 0.00005`, which half-even rounds to `0.0000`. The next line, `change_pct = _quantize(change / previous_close * _HUNDRED)`, divides by that zero. Python's default decimal context traps `DivisionByZero`, so it raises.

`get_quotes` calls `build_quotes` with no `try`, so the exception reaches the app-wide `Exception` handler (`app.py:329-336`) and the entire request returns 500. This breaks D2 ("bad data stays on its row") and the route docstring's promise that every valid request is a 200. The unit tests cover only previous closes of `"0"` and `"-1.5"` (`test_non_positive_previous_close`), so this path is untested.

Fix: after quantizing, if `previous_close <= 0`, log a WARNING and return `None` as the other unpriceable cases do. Add a parametrized case with a tiny positive close and a split.

Reviewer: haiku-xhigh

### [CONCERN] A damaged trading calendar becomes a null with no server-side log

`_read_expected_session` returns `None` when no stored session falls in the search window, and nothing logs it. The response then carries `expected_session_date: null`, which the model docstring defines as "the server's trading calendar is damaged." An operator learns this only if a client reports it. `quote_rows.py` does log a WARNING for each unpriceable row, so this is the inconsistent path, and it runs against the "never use silent fallback values" rule.

The `None if row is None else row[0]` guard is also dead code. A `max()` aggregate with no GROUP BY always returns one row.

Fix: log at WARNING with the calendar id and window when the value is `None`, and drop the dead branch.

Reviewer: haiku-xhigh

### [NOTE] `read_latest_quotes` requires distinct symbols, but nothing enforces it

The docstring says the symbols are distinct. A duplicate produces two `req` rows, and the LEFT JOIN returns each bar twice, so `bars` holds four entries. `_row` then skips pricing without raising, and the caller gets a silently unpriced row. The route deduplicates with `parse_symbols`, so HTTP callers cannot reach this. It is a trap for the next caller. Dedupe inside the function, or raise on duplicates.

Reviewer: haiku-xhigh

### [NOTE] The OpenAPI artifact was not verifiable from the scope

`EXPECTED_ARTIFACT_PATH_COUNT` moved from 27 to 28, and `test_committed_artifact_matches_the_app_ignoring_version` compares `docs/api/openapi.json` with the live app. The scope excludes `*.json`, so I could not confirm the artifact was regenerated to include `/api/v1/quotes`. If it was not, that test fails. Run the dump script and confirm before merging.

Reviewer: haiku-xhigh

### [PASS] The split window and k-factor arithmetic agree with `compute_k_factor`

`_in_window` keeps splits with `previous.session_date < ex_date <= latest.session_date`. `compute_k_factor` (`data/adjustment/k_factor.py:170-177`) skips splits with `ex_date <= target_date` and multiplies `ratio_from / ratio_to` for the rest. Passing `previous.session_date` as the target gives the same set. A split ex-dated on the previous session is correctly excluded, because that bar is already post-split. The 3-for-1 rounding case is consistent with this arithmetic.

Reviewer: haiku-xhigh

### [PASS] New enums and cross-module dependencies resolve on `main`

`StrEnum` and `Final` are imported (lines 11-12), and `DAILY_PASS_FIRING_TIMES_UTC` and `MINUTE_PROVIDER_PUBLICATION_LAG` exist. `AssetClass`, `QuoteStatus`, and `QuoteBasis` have no name collisions in `src/`. Passing `StrEnum` members as SQL parameters is safe: psycopg resolves dumpers through `__mro__` (`psycopg/_adapters_map.py:214`), so they adapt as `str`. `rebuild.py` was the only literal `"equity"` in `src/` to replace, and `symbol_exists` exists where `queries.py` says it does.

Reviewer: haiku-xhigh

### [NOTE] Module docstring places `latest_quotes.py` in the wrong layer

The added text says `market/latest_quotes.py` "reads `instruments` in the data layer". The file in the diff is under `manta_trading/market/`, not a data-layer package, so the comment contradicts the file's location. The same paragraph also refers to `symbol_exists`, which is not in the diff and could not be checked without tools. Treat the layer name and the helper reference as unverified until someone confirms them against the tree.

Reviewer: haiku

### Run Digest

- Response length: 5446 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 44
- Tokens — prompt / cached / cache write / completion / reasoning: 1397478 / 1233027 / 164413 / 64593 / not computed
- Duration: 283.4 s
- Cost: $0.15
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
