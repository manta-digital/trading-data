#!/usr/bin/env python3
"""growth_tsv.py — the growth sample file and the 24-hour growth check (slice 925).

One file per backup root. Tab-separated, no header; lines starting ``#`` are
comments. The columns are ``ts_utc`` (ISO 8601, ``Z``), ``wal_dir_bytes``,
``db_bytes``, ``root_used_bytes`` and ``data_used_bytes``; ``-`` means the
metric was not sampled on that row.

Usage:
    growth_tsv.py append --file F --db-bytes N \\
        [--wal-dir-bytes N --root-used-bytes N --data-used-bytes N]
    growth_tsv.py check --file F --ratio R --floor-gib G --min-history-days D

``append`` adds one row stamped now and rewrites the file atomically, dropping
rows older than the retention.

``check`` is read-only. For each metric it takes the growth over the 24 hours
ending at the newest row and compares it with the median of the seven 24-hour
windows before that. Every window's growth is scaled to 24 hours by its actual
elapsed time, so a gap in the samples is not read as a spike. A metric FAILs
when its growth exceeds both R times the median and G GiB; where the median is
zero or negative the floor is the only bound left. It exits 0 whenever it
printed a verdict.

Stdlib only: cron runs it with the system python3.
"""

from __future__ import annotations

import argparse
import statistics
import sys
import tempfile
from bisect import bisect_right
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from pathlib import Path

GROWTH_KEEP_DAYS = 9

#: The metric columns, in file order, by the names the check reports.
METRICS = ("wal", "db_size", "root_fs", "data_fs")
NOT_SAMPLED = "-"
TS_FORMAT = "%Y-%m-%dT%H:%M:%SZ"
WINDOW = timedelta(hours=24)
PRIOR_WINDOWS = 7
GIB = 1024**3
FILE_MODE = 0o644


@dataclass(frozen=True)
class Sample:
    ts: datetime
    values: tuple[int | None, ...]  # in METRICS order


@dataclass(frozen=True)
class GrowthFile:
    comments: list[str]
    samples: list[Sample]  # oldest first
    malformed: list[str]


@dataclass(frozen=True)
class Limits:
    ratio: float
    floor_gib: float
    min_history_days: float


def parse_row(line: str) -> Sample | None:
    """The sample a data line holds, or None when the line is malformed."""
    fields = [field.strip() for field in line.split("\t")]
    if len(fields) != 1 + len(METRICS):
        return None
    try:
        ts = datetime.fromisoformat(fields[0])
        values = tuple(None if f == NOT_SAMPLED else int(f) for f in fields[1:])
    except ValueError:  # reported by the caller as a malformed row
        return None
    if ts.tzinfo is None:
        return None
    return Sample(ts.astimezone(UTC), values)


def format_row(sample: Sample) -> str:
    values = (NOT_SAMPLED if v is None else str(v) for v in sample.values)
    return "\t".join((sample.ts.strftime(TS_FORMAT), *values))


def read_file(path: Path) -> GrowthFile:
    """The file's contents; a missing file is an empty one."""
    content = GrowthFile([], [], [])
    if not path.exists():
        return content
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        if line.startswith("#"):
            content.comments.append(line)
        elif line.strip():
            sample = parse_row(line)
            if sample is None:
                content.malformed.append(line)
            else:
                content.samples.append(sample)
    content.samples.sort(key=lambda s: s.ts)
    return content


def append(path: Path, sample: Sample) -> list[str]:
    """Add ``sample``, drop expired rows; returns a warning per row discarded."""
    content = read_file(path)
    oldest_kept = sample.ts - timedelta(days=GROWTH_KEEP_DAYS)
    rows = [s for s in content.samples if s.ts >= oldest_kept] + [sample]
    lines = content.comments + [format_row(s) for s in rows]
    with tempfile.NamedTemporaryFile(
        "w", encoding="utf-8", dir=path.parent, prefix=f"{path.name}.", delete=False
    ) as handle:
        temp = Path(handle.name)
        handle.write("".join(f"{line}\n" for line in lines))
    temp.chmod(FILE_MODE)
    temp.replace(path)
    return [f"WARN growth: dropped malformed row {row}" for row in content.malformed]


def _window_growth(series: list[tuple[datetime, int]], end: int) -> float | None:
    """Growth per 24 h, in bytes, over the window ending at ``series[end]``."""
    end_ts, end_value = series[end]
    start = bisect_right(series, end_ts - WINDOW, key=lambda p: p[0]) - 1
    if start < 0:
        return None
    start_ts, start_value = series[start]
    return (end_value - start_value) * (WINDOW / (end_ts - start_ts))


def _prior_growths(series: list[tuple[datetime, int]], newest: datetime) -> list[float]:
    """The windows ending 1..7 days before ``newest``.

    Across a gap in the samples several of those days resolve to the same end
    row; that is one window, counted once.
    """
    ends = {
        bisect_right(series, newest - WINDOW * k, key=lambda p: p[0]) - 1
        for k in range(1, PRIOR_WINDOWS + 1)
    }
    ends -= {-1, len(series) - 1}
    growths = (_window_growth(series, end) for end in sorted(ends))
    return [g for g in growths if g is not None]


def _metric_verdict(
    name: str, series: list[tuple[datetime, int]], newest: datetime, limits: Limits
) -> str:
    if not series:
        return f"INFO growth: {name} not sampled"
    current = _window_growth(series, len(series) - 1)
    prior = _prior_growths(series, newest)
    if current is None or not prior:
        return f"WARN growth: {name} no baseline window"
    median = statistics.median(prior)
    grown, usual = current / GIB, median / GIB
    # With a median at or below zero the ratio test passes for any growth above
    # the floor, which leaves the floor as the whole threshold.
    if grown > limits.ratio * usual and grown > limits.floor_gib:
        return (
            f"FAIL growth_{name}: 24h {grown:.1f} GiB, median {usual:.1f} GiB "
            f"(ratio {limits.ratio:g}, floor {limits.floor_gib:g} GiB)"
        )
    return f"PASS growth: {name} 24h {grown:.1f} GiB"


def verdicts(samples: list[Sample], limits: Limits) -> list[str]:
    """The check's lines for ``samples`` (oldest first), judged at the newest."""
    history = samples[-1].ts - samples[0].ts if samples else timedelta()
    days = history / timedelta(days=1)
    if days < limits.min_history_days or not samples:
        return [f"WARN growth: insufficient history ({days:.1f} days)"]
    newest = samples[-1].ts
    lines = []
    for column, name in enumerate(METRICS):
        series = [
            (s.ts, value) for s in samples if (value := s.values[column]) is not None
        ]
        lines.append(_metric_verdict(name, series, newest, limits))
    return lines


def check(path: Path, limits: Limits) -> list[str]:
    content = read_file(path)
    skipped = [f"WARN growth: skipped malformed row {r}" for r in content.malformed]
    return skipped + verdicts(content.samples, limits)


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="growth_tsv.py")
    commands = parser.add_subparsers(dest="command", required=True)
    add = commands.add_parser("append", help="add one sample stamped now")
    add.add_argument("--file", type=Path, required=True)
    add.add_argument("--db-bytes", type=int, required=True)
    add.add_argument("--wal-dir-bytes", type=int)
    add.add_argument("--root-used-bytes", type=int)
    add.add_argument("--data-used-bytes", type=int)
    test = commands.add_parser("check", help="judge the newest 24 hours")
    test.add_argument("--file", type=Path, required=True)
    test.add_argument("--ratio", type=float, required=True)
    test.add_argument("--floor-gib", type=float, required=True)
    test.add_argument("--min-history-days", type=float, required=True)
    return parser


def main(argv: list[str]) -> int:
    parser = _parser()
    args = parser.parse_args(argv)
    if args.command == "check":
        limits = Limits(args.ratio, args.floor_gib, args.min_history_days)
        print("\n".join(check(args.file, limits)))
        return 0
    disk = (args.wal_dir_bytes, args.root_used_bytes, args.data_used_bytes)
    if None in disk and any(value is not None for value in disk):
        parser.error(
            "--wal-dir-bytes, --root-used-bytes and --data-used-bytes go together"
        )
    sample = Sample(
        datetime.now(UTC).replace(microsecond=0),
        (
            args.wal_dir_bytes,
            args.db_bytes,
            args.root_used_bytes,
            args.data_used_bytes,
        ),
    )
    for warning in append(args.file, sample):
        print(warning)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
