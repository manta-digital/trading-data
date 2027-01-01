---
docType: notes
project: trading-data
dateCreated: 20261231
dateUpdated: 20261231
status: in_progress
---

# Which indexes trading-engine and mt-ui read

Slice 195 takes the indexes off EODHD. An index without a free source of its own ends.
Before the cutover both readers of the API were asked which ones they use.
`scripts/cutover_195_indexes.py` reads the block at the end of this file and refuses to run
while a symbol in it is missing from
`src/manta_trading/data/acquisition/index_bars/sources.yaml`.

## What was sent

On 2026-12-31 at 23:31 UTC. No session of either project was open, so it went to their
repositories as issues:

- [trading-engine#42](https://github.com/manta-digital/trading-engine/issues/42)
- [trading-ui#57](https://github.com/manta-digital/trading-ui/issues/57)

Both have the same text: the 615 active indexes that end, the 13 whose source gives other
closes than those stored, with the size and the cause (none is without one), what
`close_only_from` means, and the 12 `.CALC` series.

## What was answered

Nothing yet. So the list below holds the five indexes that the API's log shows as read.

A search of both repositories on the same day found no index beyond those five: the
engine's interface analysis names `VIX.INDX`, and the UI names `GSPC.INDX` in its watchlist
tests.

An answer that comes later is added here and to `sources.yaml` before the cutover. If no free
source has an index they name, they are told so, with the nearest one we keep, and it stays
out of the list.

## needed

```
VIX.INDX
NDX.INDX
GSPC.INDX
DJI.INDX
^TNX
```
