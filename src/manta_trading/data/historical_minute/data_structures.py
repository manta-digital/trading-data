"""The minute of volume that comparisons of bars and trades work with."""

from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal


@dataclass(frozen=True)
class MinuteVolumeBar:
    """What a volume comparison needs of one minute, from bars or from trades."""

    minute: datetime
    volume: int
    first_price: Decimal


__all__ = ["MinuteVolumeBar"]
