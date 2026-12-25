"""Tests of the TES service setting of the tutorial scripts.

The scripts of "Run Interactive Services on TES" (`docs/tutorials/tes-services/`)
don't default to a deployed TES service: the reader sets `TES_URL`, picking a
service from the Cloud Registry.
"""

from __future__ import annotations

import os
import re
import shutil
import subprocess
from pathlib import Path

import pytest

TUTORIAL = Path(__file__).resolve().parents[2] / "docs" / "tutorials" / "tes-services"
TES_API = TUTORIAL / "tes-hub" / "tes-api.sh"
LAUNCHERS = [
    TUTORIAL / "tes-hub" / "tes-service.sh",
    TUTORIAL / "omop-tesk" / "omop-tesk-fi.sh",
]

pytestmark = pytest.mark.skipif(shutil.which("bash") is None, reason="needs bash")


def run_tes_check(tes_url: str | None) -> subprocess.CompletedProcess[str]:
    """Sources `tes-api.sh` in bash and runs `tes_check`.

    `curl` is replaced by a function that fails the test if it is called, so
    that no request leaves the machine.

    Args:
        tes_url: Value of `TES_URL`, or `None` to leave it unset.

    Returns:
        The finished process.
    """
    env = {k: v for k, v in os.environ.items() if k not in ("TES_URL", "TES_TOKEN")}
    if tes_url is not None:
        env["TES_URL"] = tes_url
    script = (
        "set -euo pipefail\n"
        'curl() { echo "curl called" >&2; return 99; }\n'
        f'source "{TES_API}"\n'
        'TES_API="${TES_URL:-}/ga4gh/tes/v1"\n'
        "tes_check\n"
    )
    return subprocess.run(
        ["bash", "-c", script],
        env=env,
        capture_output=True,
        text=True,
        check=False,
    )


@pytest.mark.parametrize("tes_url", [None, ""])
def test_tes_check_refuses_missing_tes_url(tes_url: str | None) -> None:
    """Without `TES_URL`, `tes_check` fails before any request and says why."""
    result = run_tes_check(tes_url)
    assert result.returncode == 1
    assert "curl called" not in result.stderr
    assert "TES_URL" in result.stderr
    assert "Cloud Registry" in result.stderr


@pytest.mark.parametrize(
    "tes_url", ["https://tes.example.org", "http://127.0.0.1:8000", "http://localhost"]
)
def test_tes_check_uses_tes_url(tes_url: str) -> None:
    """With an HTTPS or a local `TES_URL`, `tes_check` sends the request."""
    result = run_tes_check(tes_url)
    assert "curl called" in result.stderr


@pytest.mark.parametrize("tes_url", ["http://tes.example.org", "ftp://tes.example.org"])
def test_tes_check_refuses_plain_http(tes_url: str) -> None:
    """Without a token too, requests go over HTTPS only: tasks carry secrets."""
    result = run_tes_check(tes_url)
    assert result.returncode == 1
    assert "curl called" not in result.stderr
    assert "https://" in result.stderr


@pytest.mark.parametrize(
    ("launcher", "args"),
    [
        (Path("tes-hub") / "tes-service.sh", ["rstudio-tesk", "watch"]),
        (Path("omop-tesk") / "omop-tesk-fi.sh", ["watch"]),
    ],
    ids=["tes-service.sh", "omop-tesk-fi.sh"],
)
@pytest.mark.parametrize(
    ("tes_url", "message"),
    [(None, "TES_URL is not set"), ("http://tes.example.org", "must start with https://")],
    ids=["unset", "plain-http"],
)
def test_watch_stops_without_usable_tes_url(
    tmp_path: Path, launcher: Path, args: list[str], tes_url: str | None, message: str
) -> None:
    """`watch` stops at once instead of looping on a TES_URL it would refuse."""
    copy = tmp_path / "tes-services"
    shutil.copytree(TUTORIAL, copy, ignore=shutil.ignore_patterns(".state", "*.md"))
    env = {k: v for k, v in os.environ.items() if k not in ("TES_URL", "TES_TOKEN")}
    if tes_url is not None:
        env["TES_URL"] = tes_url
    result = subprocess.run(
        ["bash", str(copy / launcher), *args],
        env=env,
        capture_output=True,
        text=True,
        check=False,
        timeout=20,
    )
    assert result.returncode == 1
    assert message in result.stderr


@pytest.mark.parametrize("launcher", LAUNCHERS, ids=lambda p: p.name)
def test_launchers_have_no_default_tes_service(launcher: Path) -> None:
    """The launchers take `TES_URL` from the reader, without a default URL."""
    text = launcher.read_text(encoding="utf-8")
    assert re.search(r"\$\{TES_URL:?[-=+][\"']?[a-z]+://", text) is None
    assert re.search(r"TES_URL=[\"']?[a-z]+://", text) is None


@pytest.mark.parametrize(
    ("launcher", "args"),
    [
        (Path("tes-hub") / "tes-service.sh", ["rstudio-tesk", "up"]),
        (Path("omop-tesk") / "omop-tesk-fi.sh", ["up"]),
    ],
    ids=["tes-service.sh", "omop-tesk-fi.sh"],
)
def test_launchers_stop_without_tes_url(
    tmp_path: Path, launcher: Path, args: list[str]
) -> None:
    """Without `TES_URL`, `up` stops with the reason and sends no request.

    The scripts run from a copy, with a `curl` that records its calls first
    in `PATH`.
    """
    copy = tmp_path / "tes-services"
    shutil.copytree(TUTORIAL, copy, ignore=shutil.ignore_patterns(".state", "*.md"))
    stubs = tmp_path / "bin"
    stubs.mkdir()
    calls = tmp_path / "curl-calls"
    curl = stubs / "curl"
    curl.write_text(f'#!/bin/sh\necho "$@" >> "{calls}"\nexit 99\n', encoding="utf-8")
    curl.chmod(0o755)
    env = {k: v for k, v in os.environ.items() if k not in ("TES_URL", "TES_TOKEN")}
    env["PATH"] = f"{stubs}{os.pathsep}{env.get('PATH', '')}"
    result = subprocess.run(
        ["bash", str(copy / launcher), *args],
        env=env,
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 1
    assert "TES_URL is not set" in result.stderr
    assert "(TES_URL not set)" in result.stderr
    assert not calls.exists()
