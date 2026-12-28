"""Who minute bars come from, and types that the daily providers share."""

from dataclasses import dataclass
from datetime import datetime
from enum import StrEnum


class MinuteProviderName(StrEnum):
    """The ``provider`` of a stored minute bar."""

    EODHD = "eodhd"
    """Fetched as bars. Nothing fetches these any more (slice 180)."""

    ALPACA = "alpaca"
    """Bars built from Alpaca's trades (slice 180), not fetched as bars."""


@dataclass
class RateLimitInfo:
    """
    Rate limit information for a provider.

    Attributes:
        requests_per_minute: Maximum requests allowed per minute
        requests_per_day: Maximum requests allowed per day (None if unlimited)
        current_usage: Current number of requests used in current period
        reset_time: Time when rate limit counter resets (None if not applicable)
    """
    requests_per_minute: int
    requests_per_day: int | None
    current_usage: int
    reset_time: datetime | None

    def __post_init__(self):
        """Validate rate limit values."""
        if self.requests_per_minute < 0:
            raise ValueError(f"Invalid requests_per_minute: {self.requests_per_minute}. Must be non-negative")
        if self.requests_per_day is not None and self.requests_per_day < 0:
            raise ValueError(f"Invalid requests_per_day: {self.requests_per_day}. Must be non-negative or None")
        if self.current_usage < 0:
            raise ValueError(f"Invalid current_usage: {self.current_usage}. Must be non-negative")


@dataclass
class ValidationResult:
    """
    Result of validating a provider response.

    Attributes:
        is_valid: True if response is valid and usable
        errors: List of error messages (empty if valid)
        warnings: List of warning messages (non-fatal issues)
    """
    is_valid: bool
    errors: list[str]
    warnings: list[str]


__all__ = [
    'MinuteProviderName',
    'RateLimitInfo',
    'ValidationResult',
]
