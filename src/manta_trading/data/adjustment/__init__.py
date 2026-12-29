"""Corporate-action adjustment package (slice 153).

k_factor.py and ingest.py are retained from slice 152.
_adjusted.py provides the adjusted-on-read function added in slice 153, and
_rollups.py the one for weekly to quarterly bars (issue #28).
"""

from __future__ import annotations

from manta_trading.data.adjustment._adjusted import adjusted, symbol_calendar_zone
from manta_trading.data.adjustment._rollups import adjusted_rollup
from manta_trading.data.adjustment.ingest import (
    IngestResult,
    ingest_corporate_actions,
)
from manta_trading.data.adjustment.k_factor import (
    CaSnapshot,
    Dividend,
    Split,
    compute_k_factor,
    compute_snapshot_id,
)

__all__ = [
    "CaSnapshot",
    "Dividend",
    "IngestResult",
    "Split",
    "adjusted",
    "adjusted_rollup",
    "symbol_calendar_zone",
    "compute_k_factor",
    "compute_snapshot_id",
    "ingest_corporate_actions",
]
