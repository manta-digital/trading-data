---
docType: review
layer: project
reviewType: code
slice: instrument-metadata-endpoint-one-shape-for-every-market
projectRules: [general.md, python.md, sql.md, testing.md]
project: trading-data
verdict: PASS
verdictSource: derived
sourceDocument: project-documents/user/slices/194-slice.instrument-metadata-endpoint-one-shape-for-every-market.md
aiModel: sonnet-high-behavior
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261226
dateUpdated: 20261226
reviewedSha: 40469a90ac054cca34ff4e5e8b0067b4cb48e2ce
reviewedBlob: 06ccf2f3e7a22deac21aa4c6c598abb688c5276f
reviewedBlobCurrent: true
injected: []
filesRead:
  - "src/manta_trading/api_server/tick_access.py"
searches:
  - "grep \\b_held\\(|_fixed\\(|import _held in /home/manta/source/repos/manta/trading-data"
  - "grep InstrumentDataError|CalendarDataError in /home/manta/source/repos/manta/trading-data/src"
  - "grep HTTP_422|RANGE_REFUSAL|_RESPONSE\\b.*= in /home/manta/source/repos/manta/trading-data/src/manta_trading/api_server/models/responses.py"
  - "grep UNPROCESSABLE|422 in /home/manta/source/repos/manta/trading-data/src/manta_trading/api_server/routes"
  - "grep instruments in /home/manta/source/repos/manta/trading-data/docs/api/openapi.json"
turns: 7
promptTokens: 246828
cachedTokens: 164425
cacheWriteTokens: 82397
completionTokens: 4371
durationSeconds: 32.1
costUsd: 0.395379
runId: run-20261226-p6-6e3d0a57
squadronVersion: 0.26.2
findings:
  - id: F001
    severity: note
    category: architectural-decay
    summary: "`instrument_build.py` exceeds the ~300-line guideline"
    location: "src/manta_trading/api_server/instrument_build.py"
  - id: F002
    severity: note
    category: consistency-rot
    summary: "`Pool` type alias defined twice, and the route does not use it"
    location: "src/manta_trading/api_server/routes/instruments.py:48"
  - id: F003
    severity: note
    category: security-hygiene
    summary: "f-string SQL in the test fixture"
    location: "test/integration/api_server/conftest.py:111"
  - id: F004
    severity: pass
    category: correctness
    summary: "Ambiguity handling, resolution order and error mapping"
    location: "src/manta_trading/api_server/instrument_resolve.py#pick"
  - id: F005
    severity: pass
    category: test-debt
    summary: "Test coverage matches the change"
    location: "test/integration/api_server/test_instruments_route.py"
---

# Review: code — slice 194

**Verdict:** PASS
**Model:** sonnet-high-behavior

## Recipe

Recipe `sonnet-high-behavior`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review sonnet-high | review | sonnet-high | claude-sonnet-5-5 | ok | 5 findings | $0.3954 |

## Findings

### [NOTE] `instrument_build.py` exceeds the ~300-line guideline

The file is about 348 lines. It holds the shared parts, the equity builders, the futures builders and the Kalshi builder. The sections are already separated and each function is short, so this is within "where practical". If it grows, split it by market, for example `instrument_build_futures.py`.

Reviewer: sonnet-high

### [NOTE] `Pool` type alias defined twice, and the route does not use it

`type Pool = ConnectionPool[psycopg.Connection[Any]]` is declared in both `instrument_reads.py` and `routes/instruments.py`. The route's `get_instrument` signature spells the type out in full instead of using its own alias. Define the alias once, in `instrument_reads.py` or a shared module, and import it.

Reviewer: sonnet-high

### [NOTE] f-string SQL in the test fixture

`conn.execute(f"CALL refresh_continuous_aggregate('{view}', NULL, NULL)")` interpolates names taken from module constants, not user input, and the connection is to a fixture-created database. It is safe as written. Using `psycopg.sql.Identifier` or `sql.Literal` would still follow the "never f-string SQL" rule literally.

Reviewer: sonnet-high

### [PASS] Ambiguity handling, resolution order and error mapping

`pick` returns the 404 when nothing matches. It returns a 422 `Refusal` listing the markets in `MarketId` order when matches span markets. It raises `InstrumentDataError` for two rows in one market, which the failure tests expect to surface as a sanitized, logged 500. `_resolve` in `routes/instruments.py` picks a product before taking the tick checkout, so an ambiguous id is refused even when the tick database is down. Primary-database failures happen after the tick reads, so they are not reported as the tick tier's 503.

Reviewer: sonnet-high

### [PASS] Test coverage matches the change

Tests cover each kind of instrument, the every-key-present shape, cross-checks against the existing routes, the 404 and 422 paths, tick-down behaviour, the failure mappings (500, 503, 504), the profile constants and the `price_steps` SQL. The OpenAPI artifact path count and the error-contract tests were updated to match.

Reviewer: sonnet-high

### Run Digest

- Response length: 2479 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 7
- Tokens — prompt / cached / cache write / completion / reasoning: 246828 / 164425 / 82397 / 4371 / not computed
- Duration: 32.1 s
- Cost: $0.40
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
