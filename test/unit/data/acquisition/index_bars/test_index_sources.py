"""``sources.yaml``: which source each kept index has (slice 195 D5)."""

from __future__ import annotations

import shutil
import subprocess
import zipfile
from decimal import Decimal
from pathlib import Path

import pytest

from manta_trading.data.acquisition.index_bars.sources import (
    SOURCES_FILE,
    IndexSource,
    IndexSourcesError,
    index_sources,
    load_index_sources,
)
from manta_trading.market.schema.index_sources_sql import BREADTH_SYMBOLS
from manta_trading.providers.types import ProviderType

ROOT = Path(__file__).resolve().parents[5]


def _load(tmp_path: Path, *lines: str):
    path = tmp_path / "sources.yaml"
    path.write_text("\n".join(lines))
    return load_index_sources(path)


def test_every_field_is_read(tmp_path: Path) -> None:
    sources = _load(
        tmp_path,
        "- {symbol: NDX.INDX, source: polygon, code: NDX}",
        "- symbol: DJI.INDX",
        "  source: cboe",
        "  code: DJX",
        "  scale: 0.1",
        "  whole_points: true",
        "  differs: Rounded.",
    )
    assert list(sources) == ["NDX.INDX", "DJI.INDX"]
    assert sources["NDX.INDX"] == IndexSource("NDX.INDX", ProviderType.POLYGON, "NDX")
    assert sources["DJI.INDX"] == IndexSource(
        "DJI.INDX", ProviderType.CBOE, "DJX", Decimal("0.1"), True, "Rounded."
    )
    assert [one.symbol for one in sources.of(ProviderType.CBOE)] == ["DJI.INDX"]


def test_an_index_without_a_source_has_no_default(tmp_path: Path) -> None:
    sources = _load(tmp_path, "- {symbol: NDX.INDX, source: polygon, code: NDX}")
    with pytest.raises(LookupError, match="no source is named for the index MOVE"):
        sources["MOVE.INDX"]
    assert "MOVE.INDX" not in sources


@pytest.mark.parametrize(
    ("line", "message"),
    [
        ("symbol: A, source: eodhd, code: A", "A: unknown source 'eodhd'"),
        ("symbol: A, source: cboe, code: A, sclae: 1", "A: unknown sclae"),
        ("symbol: A, source: cboe", "A: no code"),
        ("source: cboe, code: A", "no symbol"),
        ("symbol: A, source: cboe, code: 5", "code is no text"),
        ("symbol: A, source: cboe, code: A, scale: 0", "A: scale is 0"),
        ("symbol: A, source: cboe, code: A, scale: x", "A: scale is 'x'"),
        ("symbol: A, source: cboe, code: A, whole_points: 1", "whole_points is 1"),
        ("symbol: A, source: cboe, code: A, differs: ' '", "gives no reason"),
        ("symbol: B, source: cboe, code: C", "B is named twice"),
    ],
)
def test_a_wrong_line_is_refused(tmp_path: Path, line: str, message: str) -> None:
    with pytest.raises(IndexSourcesError, match=message):
        _load(tmp_path, "- {symbol: B, source: polygon, code: B}", "- {" + line + "}")


@pytest.mark.parametrize("text", ["", "NDX: polygon", "- NDX", "- {symbol: "])
def test_another_form_is_refused(tmp_path: Path, text: str) -> None:
    with pytest.raises(IndexSourcesError):
        _load(tmp_path, text)


def test_the_shipped_file() -> None:
    sources = index_sources()
    asked_for = {"VIX.INDX", "NDX.INDX", "GSPC.INDX", "DJI.INDX", "^TNX"}
    assert asked_for | {"TNX.INDX", "DXY.INDX"} <= set(sources)
    assert sources["^TNX"].code == sources["TNX.INDX"].code
    breadth = {s for s in sources if s.endswith(".CALC")}
    assert breadth == set(BREADTH_SYMBOLS)
    assert {sources[s].provider for s in breadth} == {ProviderType.CALCULATED}


@pytest.mark.skipif(shutil.which("uv") is None, reason="needs uv to build")
def test_the_wheel_contains_the_file(tmp_path: Path) -> None:
    built = subprocess.run(
        ["uv", "build", "--wheel", "-o", str(tmp_path)],
        cwd=ROOT,
        capture_output=True,
        text=True,
    )
    assert built.returncode == 0, built.stderr
    [wheel] = tmp_path.glob("*.whl")
    name = str(SOURCES_FILE.relative_to(ROOT / "src"))
    assert zipfile.ZipFile(wheel).read(name) == SOURCES_FILE.read_bytes()
