"""Which source each kept index has: ``sources.yaml``, read and checked."""

from __future__ import annotations

from collections.abc import Iterator, Mapping
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
from functools import cache
from pathlib import Path
from typing import Any, Final

import yaml

from manta_trading.providers.types import ProviderType

SOURCES_FILE: Final = Path(__file__).with_name("sources.yaml")

INDEX_PROVIDERS: Final = (
    ProviderType.POLYGON,
    ProviderType.CBOE,
    ProviderType.TREASURY,
    ProviderType.CALCULATED,
)

_REQUIRED: Final = frozenset({"symbol", "source", "code"})
_OPTIONAL: Final = frozenset({"scale", "whole_points", "differs"})


class IndexSourcesError(ValueError):
    """``sources.yaml`` cannot be used as it is."""


@dataclass(frozen=True, slots=True)
class IndexSource:
    """Where one index comes from."""

    symbol: str
    """As stored: ``GSPC.INDX``, ``ADVN.CALC``, ``^TNX``."""
    provider: ProviderType
    code: str
    """What the source calls it."""
    scale: Decimal = Decimal(1)
    """What the source's values are multiplied by."""
    whole_points: bool = False
    """The source rounds it to whole points."""
    differs: str | None = None
    """Why its closes differ from the ones stored before, if they do."""

    @property
    def can_be_zero(self) -> bool:
        """A yield and a count can be 0; the value of an index cannot."""
        return self.provider in {ProviderType.TREASURY, ProviderType.CALCULATED}


class IndexSources(Mapping[str, IndexSource]):
    """The kept indexes by stored symbol. There is no default source."""

    def __init__(self, sources: Mapping[str, IndexSource]) -> None:
        self._sources = dict(sources)

    def __getitem__(self, symbol: str) -> IndexSource:
        try:
            return self._sources[symbol]
        except KeyError:
            raise KeyError(f"no source is named for the index {symbol}") from None

    def __iter__(self) -> Iterator[str]:
        return iter(self._sources)

    def __len__(self) -> int:
        return len(self._sources)

    def of(self, provider: ProviderType) -> list[IndexSource]:
        """The indexes ``provider`` has, in the order of the file."""
        return [one for one in self._sources.values() if one.provider is provider]


def load_index_sources(path: Path = SOURCES_FILE) -> IndexSources:
    """Read the file; anything unexpected in it raises :class:`IndexSourcesError`."""
    try:
        entries = yaml.safe_load(path.read_text(encoding="utf-8"))
    except yaml.YAMLError as exc:
        raise IndexSourcesError(f"{path} is no YAML: {exc}") from exc
    if not isinstance(entries, list):
        raise IndexSourcesError(f"{path} is not a list of indexes")
    sources: dict[str, IndexSource] = {}
    for entry in entries:
        one = _read_entry(entry)
        if one.symbol in sources:
            raise IndexSourcesError(f"{one.symbol} is named twice")
        sources[one.symbol] = one
    return IndexSources(sources)


@cache
def index_sources() -> IndexSources:
    """The file shipped with this version."""
    return load_index_sources()


def _read_entry(entry: Any) -> IndexSource:
    if not isinstance(entry, dict):
        raise IndexSourcesError(f"not an index: {entry!r}")
    name = entry.get("symbol", entry)
    if missing := _REQUIRED - entry.keys():
        raise IndexSourcesError(f"{name}: no {', '.join(sorted(missing))}")
    if unknown := entry.keys() - _REQUIRED - _OPTIONAL:
        raise IndexSourcesError(f"{name}: unknown {', '.join(map(str, unknown))}")
    source = entry["source"]
    if source not in INDEX_PROVIDERS:
        raise IndexSourcesError(f"{name}: unknown source {source!r}")
    for field in ("symbol", "code"):
        if not isinstance(entry[field], str) or not entry[field]:
            raise IndexSourcesError(f"{name}: {field} is no text: {entry[field]!r}")
    whole_points = entry.get("whole_points", False)
    if not isinstance(whole_points, bool):
        raise IndexSourcesError(f"{name}: whole_points is {whole_points!r}")
    differs = entry.get("differs")
    if differs is not None and not (isinstance(differs, str) and differs.strip()):
        raise IndexSourcesError(f"{name}: differs gives no reason")
    return IndexSource(
        symbol=entry["symbol"],
        provider=ProviderType(source),
        code=entry["code"],
        scale=_read_scale(name, entry.get("scale", 1)),
        whole_points=whole_points,
        differs=differs,
    )


def _read_scale(name: Any, value: Any) -> Decimal:
    try:
        scale = Decimal(str(value))
    except InvalidOperation as exc:
        raise IndexSourcesError(f"{name}: scale is {value!r}") from exc
    if not scale.is_finite() or scale <= 0:
        raise IndexSourcesError(f"{name}: scale is {value!r}")
    return scale


__all__ = [
    "INDEX_PROVIDERS",
    "SOURCES_FILE",
    "IndexSource",
    "IndexSources",
    "IndexSourcesError",
    "index_sources",
    "load_index_sources",
]
