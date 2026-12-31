---
docType: review
layer: project
reviewType: code
pr:
  host: github.com
  owner: manta-digital
  repository: trading-data
  number: 122
  url: https://github.com/manta-digital/trading-data/pull/122
targetKind: pr
rulesSource: project
projectRules: [general.md, python.md, sql.md, testing.md]
project: trading-data
verdict: PASS
verdictSource: derived
sourceDocument: https://github.com/manta-digital/trading-data/pull/122
aiModel: sonnet-high-behavior
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261231
dateUpdated: 20261231
reviewedSha: 7b68ad5c08f79c1db9276e530992996b32159908
injected: []
filesRead:
  - "/home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-122-5424452d/src/manta_trading/api_server/instrument_profiles.py"
  - "/home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-122-5424452d/docs/api/reference.md"
searches:
  - "grep market_id|MARKET_MULTIPLIER|MarketId in /home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-122-5424452d/src/manta_trading/api_server/instrument_build.py"
  - "grep multiplier in /home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-122-5424452d"
  - "grep multiplier|Money per in /home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-122-5424452d/src/manta_trading/api_server/models/instruments.py"
  - "grep multiplier|_terms\\( in /home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-122-5424452d/test"
  - "grep terms|us_equity|kalshi in /home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-122-5424452d/test/integration/api_server/test_instruments_route.py"
turns: 8
promptTokens: 144818
cachedTokens: 113418
cacheWriteTokens: 31390
completionTokens: 2571
durationSeconds: 18.5
costUsd: 0.163002
squadronVersion: 0.26.16
findings:
  - id: F001
    severity: pass
    category: consistency-rot
    summary: "Multiplier is defined once and applied to the right markets"
    location: "src/manta_trading/api_server/instrument_profiles.py:44-56"
  - id: F002
    severity: pass
    category: documentation-drift
    summary: "Docs, changelog, model docstring and tests match the new behavior"
    location: "docs/api/reference.md:1441"
  - id: F003
    severity: note
    category: test-debt
    summary: "No route-level integration assertion for the equity or Kalshi multiplier"
    location: "test/integration/api_server/test_instruments_route.py:226-233"
---

# Review: code — PR #122

**Verdict:** PASS
**Model:** sonnet-high-behavior

## Recipe

Recipe `sonnet-high-behavior`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review sonnet-high | review | sonnet-high | claude-sonnet-5-5 | ok | 3 findings | $0.1630 |

## Findings

### [PASS] Multiplier is defined once and applied to the right markets

`UNIT_MULTIPLIER` and `MARKET_MULTIPLIER` follow the existing constants-only, `MappingProxyType` pattern in this module. `"1"` appears once. `equity_instrument` (`instrument_build.py:192`) covers both `US_EQUITY` and `INDEX`, because `market_id` comes from `ASSET_CLASS_MARKET`. `kalshi_instrument` (`instrument_build.py:328`) uses the same table. The index entry is explicitly `None`, and the futures builders (`instrument_build.py:220`, `241`) still derive the multiplier from `unit_of_measure_qty`. `CME_FUTURES` is deliberately absent from the mapping, and no code path looks it up. A `KeyError` there would fail loudly rather than fall back silently.

Reviewer: sonnet-high

### [PASS] Docs, changelog, model docstring and tests match the new behavior

`docs/api/reference.md` was already updated for the new behavior. Its terms table lists `1` for an equity, `null` for an index and `1` for a Kalshi market. Its examples show `"1"` for the equity at line 1520 and the Kalshi market at line 1576. `CHANGELOG.md:21` has an entry. The `InstrumentTerms.multiplier` docstring ("Money per one point of price") still holds. In `test/unit/api_server/test_instrument_build.py`, the equity terms test, the index-versus-equity test and the Kalshi tick-size test now assert `"1"` or `None` as appropriate.

Reviewer: sonnet-high

### [NOTE] No route-level integration assertion for the equity or Kalshi multiplier

The integration tests assert the multiplier only for futures (line 181) and spreads (line 185). The Kalshi test at line 231 checks only `tick_size`. The equity and Kalshi multipliers are covered by unit tests through the builders, and the route is a thin wrapper over them. An optional one-line assertion in the Kalshi and equity integration tests would pin the end-to-end value. This doesn't block merging.

Reviewer: sonnet-high

### Run Digest

- Response length: 2196 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 8
- Tokens — prompt / cached / cache write / completion / reasoning: 144818 / 113418 / 31390 / 2571 / not computed
- Duration: 18.5 s
- Cost: $0.16
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
