"""``mt data off-tape sweep`` reads its maintenance URL from a named variable (#35).

The URL holds the ``trading_migrate`` password, so it must never be a
command-line argument: argv is readable by every user on the host for the
whole ~50 h sweep. The caller still names the source explicitly.
"""

from __future__ import annotations

from typing import Any
from unittest.mock import MagicMock

import pytest
from typer.testing import CliRunner

from manta_trading.cli.commands import off_tape
from manta_trading.cli.commands.data import data_app

URL = "postgresql://mig:s3cret@db.invalid:5432/market"
VAR = "MT_TEST_OFF_TAPE_MAINT_URL"


@pytest.fixture
def connected(monkeypatch: pytest.MonkeyPatch) -> list[str]:
    """Record the URL handed to ``_connect``; stub the dry-run report."""
    urls: list[str] = []

    def fake_connect(url: str) -> Any:
        urls.append(url)
        return MagicMock()

    monkeypatch.setattr(off_tape, "_connect", fake_connect)
    monkeypatch.setattr(off_tape, "_dry_run", lambda conn: None)
    return urls


def _sweep(*args: str) -> Any:
    return CliRunner().invoke(data_app, ["off-tape", "sweep", *args])


def test_reads_the_url_from_the_named_variable(
    monkeypatch: pytest.MonkeyPatch, connected: list[str]
) -> None:
    monkeypatch.setenv(VAR, URL)
    result = _sweep("--maintenance-url-env", VAR, "--dry-run")
    assert result.exit_code == 0, result.output
    assert connected == [URL]
    assert "s3cret" not in result.output


@pytest.mark.parametrize("value", [None, "", "   "])
def test_unset_or_empty_variable_fails_naming_it(
    monkeypatch: pytest.MonkeyPatch, connected: list[str], value: str | None
) -> None:
    if value is None:
        monkeypatch.delenv(VAR, raising=False)
    else:
        monkeypatch.setenv(VAR, value)
    result = _sweep("--maintenance-url-env", VAR, "--dry-run")
    assert result.exit_code == 2
    assert VAR in result.output
    assert connected == []


def test_a_url_passed_as_the_name_is_refused_without_echoing_it(
    connected: list[str],
) -> None:
    result = _sweep("--maintenance-url-env", URL, "--dry-run")
    assert result.exit_code == 2
    assert "s3cret" not in result.output
    assert connected == []


def test_the_url_valued_option_is_gone(connected: list[str]) -> None:
    result = _sweep("--maintenance-url", URL, "--dry-run")
    assert result.exit_code != 0
    assert connected == []
