"""Our ticker spelling to Alpaca's (slice 180 D8).

Ours follows EODHD: a class, preferred series, unit, right or warrant after a
dash, and ``_old`` for a ticker that a new company took over.
"""

from __future__ import annotations

import re
from typing import Final

_REUSED = re.compile(r"_old\d*$")
"""A former holder of the ticker. Alpaca follows a ticker's history from today's."""

_VALID = re.compile(r"[A-Z]+(\.[A-Z]+)?")

_SUFFIXES: Final[dict[str, str]] = {
    "P": "PR",
    "U": "U",
    "UN": "U",
    "R": "RT",
    "RT": "RT",
    "WI": "WI",
    "WS": "WS",
    "WT": "WS",
}
"""What follows the first dash, where Alpaca spells it differently or in one of
several ways. Anything else, such as a share class, only swaps dash for dot."""

_PREFERRED = re.compile(r"P-?([A-Z])$")
"""A preferred share's series: ``PA`` or ``P-A``."""


def to_alpaca_symbol(symbol: str) -> str | None:
    """Alpaca's spelling of our ticker; ``None`` where there is no valid one."""
    root, dash, suffix = _REUSED.sub("", symbol).partition("-")
    if not dash:
        spelled = root
    elif suffix in _SUFFIXES:
        spelled = f"{root}.{_SUFFIXES[suffix]}"
    elif preferred := _PREFERRED.match(suffix):
        spelled = f"{root}.PR{preferred[1]}"
    else:
        spelled = f"{root}.{suffix}"
    return spelled if _VALID.fullmatch(spelled) else None


__all__ = ["to_alpaca_symbol"]
