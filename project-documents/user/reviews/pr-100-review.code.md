---
docType: review
layer: project
reviewType: code
pr:
  host: github.com
  owner: manta-digital
  repository: trading-data
  number: 100
  url: https://github.com/manta-digital/trading-data/pull/100
targetKind: pr
rulesSource: project
projectRules: [general.md, python.md, shell.md, sql.md, testing.md]
project: unknown
verdict: CONCERNS
verdictSource: derived
sourceDocument: https://github.com/manta-digital/trading-data/pull/100
aiModel: sonnet-high-behavior
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261226
dateUpdated: 20261226
reviewedSha: 3a9a2c2184963e7c4d690c2aa023e6695ce18ee1
injected: []
filesRead:
  - "/home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-100-57b7eca8/scripts/growth_tsv.py"
  - "/home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-100-57b7eca8/scripts/backup_health_cron.sh"
searches:
  - "grep wal-lsn|wal_lsn|SAMPLE_SQL|pg_current_wal_lsn in /home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-100-57b7eca8"
  - "grep growth\\.tsv|growth-file|GROWTH_FILE in /home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-100-57b7eca8"
  - "grep wal_lsn|WAL written|wal written|pg_ls_waldir|wal_dir|pg_wal in /home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-100-57b7eca8"
  - "grep LSN|lsn|no baseline|older rows|existing rows|before the change in /home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-100-57b7eca8/project-documents/user/runbooks/200-backup-and-restore.md"
  - "grep growth in /home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-100-57b7eca8/deploy"
turns: 9
promptTokens: 188022
cachedTokens: 147680
cacheWriteTokens: 40332
completionTokens: 4521
durationSeconds: 34.5
costUsd: 0.222085
squadronVersion: 0.26.2
findings:
  - id: F001
    severity: concern
    category: correctness
    summary: "Reset of existing `growth.tsv` WAL column is claimed in the PR but not in code or the runbook"
    location: "scripts/growth_tsv.py:5"
  - id: F002
    severity: note
    category: error-handling-observability
    summary: "One `psql` failure label for two different queries"
    location: "scripts/backup_health_cron.sh:99-101"
  - id: F003
    severity: note
    category: documentation-drift
    summary: "Ambiguous \"its\" in the header comment"
    location: "scripts/backup_health_cron.sh:15-16"
  - id: F004
    severity: pass
    category: other
    summary: "Sampler, CLI and tests are consistent"
    location: "scripts/growth_tsv.py:217-221"
---

# Review: code — PR #100

**Verdict:** CONCERNS
**Model:** sonnet-high-behavior

## Recipe

Recipe `sonnet-high-behavior`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review sonnet-high | review | sonnet-high | claude-sonnet-5-5 | ok | 4 findings | $0.2221 |

## Findings

### [CONCERN] Reset of existing `growth.tsv` WAL column is claimed in the PR but not in code or the runbook

The `wal` column used to hold cumulative LSN byte positions, which are about 10^12. It now holds the `pg_wal` folder size, about 10^9. The PR says existing files "are set to `-` at deploy". Nothing in the changed code or in `deploy/` does this: grepping `deploy/` for `growth` finds only the cron template, `render_cron.sh` and `backup-clusters.conf`.

`project-documents/user/runbooks/200-backup-and-restore.md` has no mention of the reset or of the old column meaning. Its `wal_dir_bytes` row (line 437) describes only the new meaning.

If the reset step is skipped or fails, old LSN rows stay beside the new folder-size rows. `check` reads the column as one series. `_prior_growths` then takes its baseline windows, and with them the 643 GiB/day median, from the old rows for up to 7 days. The `ratio × median` bound is then huge, so a real `pg_wal` growth would pass unflagged for days. `growth_tsv.py` can't detect this, because the values are plain integers.

Make the reset a checked step: either a one-shot migration in the deploy path, or an explicit runbook deploy step with a verification command. Record the step in the runbook, since the deployer will read the runbook and not the PR body.

Reviewer: sonnet-high

### [NOTE] One `psql` failure label for two different queries

Both the database-size query and the new `pg_ls_waldir()` query report `sample failed (psql)`. The second one fails for a distinct, likely cause: the role lacks `pg_monitor` or the `EXECUTE` right on `pg_ls_waldir`. A distinct step name, such as `psql_waldir`, would make the journal and `GROWTH-ANOMALY` flag point at the cause. The tests don't need it.

Reviewer: sonnet-high

### [NOTE] Ambiguous "its" in the header comment

"the tick role lacks (its pg_wal is on the backup filesystem, so production's sample covers it)" is hard to read. "Its" could mean the tick role or the tick cluster. The PR body says the folder is on `/data`, which production's `data_fs` watches, but `data_fs` is defined here as the filesystem *outside* the backup root. Say plainly which filesystem holds the tick cluster's `pg_wal` and which metric covers it.

Reviewer: sonnet-high

### [PASS] Sampler, CLI and tests are consistent

- **Sampling:** `take_sample` queries `pg_ls_waldir()` only under `--sample-filesystems`. It appends nothing and names the failing step if any query fails.
- **Argument check:** `main` now requires `--wal-dir-bytes`, `--root-used-bytes` and `--data-used-bytes` all together or all absent. This matches the shell, which builds the three filesystem arguments together, and the `-` columns the tick role writes.
- **Docs:** the column docstring, usage text and `check_backup_health.sh` header all match the new meaning.
- **Tests:** the glue stub answers the two queries separately. New tests assert the folder-size query is used and that no LSN query remains. The partial-argument refusal is parametrized over both options.

I couldn't run the test suite here, because Bash is disabled in this session. I reviewed the diff and the surrounding source and runbook text only.

Reviewer: sonnet-high

### Run Digest

- Response length: 3497 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 9
- Tokens — prompt / cached / cache write / completion / reasoning: 188022 / 147680 / 40332 / 4521 / not computed
- Duration: 34.5 s
- Cost: $0.22
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
