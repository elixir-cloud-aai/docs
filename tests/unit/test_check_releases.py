"""Tests of the release check in `scripts/check_releases.py`.

The GitHub API is a local HTTP server, so the tests need no network access.
"""

from __future__ import annotations

import datetime
import http.server
import json
import runpy
import shutil
import sys
import threading
from collections.abc import Iterator
from pathlib import Path
from typing import Any, ClassVar

import check_releases
import pytest
from check_releases import Config, Finding, Pin, Release, Tracked
from check_services import CheckError

ROOT = Path(__file__).parent.parent.parent
SCRIPT = ROOT / "scripts" / "check_releases.py"
DATA = ROOT / "tests" / "data" / "release-check"
TODAY = datetime.date(2026, 12, 7)


def releases_path(repo: str, page: int = 1, per_page: int = 100) -> str:
    """Builds the API path of a page of a repository's releases.

    Args:
        repo: The repository, `owner/name`.
        page: The page number.
        per_page: The page size.

    Returns:
        The path.
    """
    return f"/repos/{repo}/releases?per_page={per_page}&page={page}"


class Api(http.server.BaseHTTPRequestHandler):
    """Answers with the response set for each path in `routes`.

    A route maps a path to a status and a JSON-encodable body. Unknown paths
    get a 404. `headers_seen` records the request headers of all requests.
    """

    routes: ClassVar[dict[str, tuple[int, Any]]] = {}
    headers_seen: ClassVar[list[dict[str, str]]] = []

    def do_GET(self) -> None:
        """Answers a GET request from `routes`."""
        self.headers_seen.append(dict(self.headers))
        status, body = self.routes.get(self.path, (404, {}))
        data = json.dumps(body).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, format: str, *args: object) -> None:
        """Keeps the test output quiet.

        Args:
            format: The format of the message.
            *args: The arguments of the message.
        """


@pytest.fixture
def api() -> Iterator[str]:
    """Runs the local API.

    Yields:
        Its base URL.
    """
    Api.routes = {}
    Api.headers_seen = []
    httpd = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Api)
    thread = threading.Thread(target=httpd.serve_forever, daemon=True)
    thread.start()
    try:
        yield f"http://127.0.0.1:{httpd.server_address[1]}"
    finally:
        httpd.shutdown()
        httpd.server_close()


@pytest.fixture(autouse=True)
def no_delay(monkeypatch: pytest.MonkeyPatch) -> None:
    """Skips the delay between retries.

    Args:
        monkeypatch: The pytest fixture.
    """
    monkeypatch.setattr("check_services.RETRY_DELAY", 0)


def write(path: Path, text: str) -> Path:
    """Writes a file with the given text, creating its directory.

    Args:
        path: The file.
        text: Its content.

    Returns:
        The path of the file.
    """
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return path


def release(
    tag: str, published: str | None = "2026-01-01T00:00:00Z", draft: bool = False
) -> dict[str, Any]:
    """Builds a release as the GitHub API returns it.

    Args:
        tag: Its tag.
        published: When it was published, or None.
        draft: Whether it is a draft.

    Returns:
        The release.
    """
    return {"tag_name": tag, "draft": draft, "published_at": published}


def rel(tag: str, published: str = "2026-01-01T00:00:00Z") -> Release:
    """Builds a `Release`.

    Args:
        tag: Its tag.
        published: When it was published.

    Returns:
        The release.
    """
    return Release(tag, published)


def config(text: str, tmp_path: Path) -> Config:
    """Loads a configuration from text.

    Args:
        text: The TOML text.
        tmp_path: A directory to write the file to.

    Returns:
        The configuration.
    """
    return check_releases.load_config(write(tmp_path / "release-check.toml", text))


# Versions


@pytest.mark.parametrize(
    ("text", "key"),
    [
        ("1.2.3", ((1, 2, 3), 3, 0)),
        ("0.2", ((0, 2), 3, 0)),
        ("0.2.0", ((0, 2), 3, 0)),
        ("0.0", ((0,), 3, 0)),
        ("1.0.0rc2", ((1,), 2, 2)),
        ("1.0.0-rc2", ((1,), 2, 2)),
        ("0.11.14-rc.4", ((0, 11, 14), 2, 4)),
        ("2.0.0-alpha.51", ((2,), 0, 51)),
        ("2.0.0a1", ((2,), 0, 1)),
        ("2.0.0b3", ((2,), 1, 3)),
        ("2.0.0-BETA.3", ((2,), 1, 3)),
        ("1", None),
        ("1.0.0-dev", None),
        ("1.0.0-rc", None),
        ("v1.0.0", None),
        ("main", None),
    ],
)
def test_parse_version(text: str, key: Any) -> None:
    """Parses versions into keys that sort like the versions."""
    assert check_releases.parse_version(text) == key


def test_versions_sort() -> None:
    """Orders pre-releases before the release and numbers numerically."""
    texts = ["1.0.0", "1.0.0rc2", "1.0.0-alpha.10", "0.10.0", "1.0.0b1", "0.9.1"]
    keys = [check_releases.parse_version(text) for text in texts]
    assert all(key is not None for key in keys)
    ordered = [text for _, text in sorted(zip(keys, texts, strict=True))]
    assert ordered == [
        "0.9.1",
        "0.10.0",
        "1.0.0-alpha.10",
        "1.0.0b1",
        "1.0.0rc2",
        "1.0.0",
    ]


@pytest.mark.parametrize(
    ("tag", "prefixes", "result"),
    [
        ("v0.5.2", ("v",), ("v", ((0, 5, 2), 3, 0))),
        ("chart-v0.4.0", ("v", "chart-v"), ("chart-v", ((0, 4), 3, 0))),
        ("v0.4.0", ("chart-v", "v"), ("v", ((0, 4), 3, 0))),
        ("1.0.0", ("",), ("", ((1,), 3, 0))),
        ("1.0.0", ("v",), None),
        ("tesk-0.1.1", ("v",), None),
        ("vmain", ("v",), None),
    ],
)
def test_split_tag(tag: str, prefixes: tuple[str, ...], result: Any) -> None:
    """Splits a tag into a configured prefix and a version."""
    assert check_releases.split_tag(tag, prefixes) == result


@pytest.mark.parametrize(
    ("ref", "expected"),
    [
        ("v0.5.2", True),
        ("1.1.0", True),
        ("drs-1.5.0", True),
        ("foca-plugin-tes-data-crypt4gh-v0.1.0", True),
        ("v1.0.0rc2", True),
        ("main", False),
        ("v2", False),
        ("c506d9d04510accfc218056d8185fdd18b046963", False),
        ("v$version", False),
    ],
)
def test_versionish(ref: str, expected: bool) -> None:
    """Tells refs that look like versions from branches and commits."""
    assert check_releases.versionish(ref) is expected


# Configuration

FULL_CONFIG = """
[tracked."elixir-cloud-aai/TESK"]

[tracked."elixir-cloud-aai/foca"]
tag_prefixes = ["v", "chart-v"]
readthedocs = ["foca"]
images = ["elixircloud/foca"]

[tracked."elixir-cloud-aai/cloud-components"]
prereleases = true

[ignored]
"ga4gh/task-execution-schemas" = "specification"

[allow."elixir-cloud-aai/foca@chart-v0.4.0"]
reason = "partner runs it"
until = 2027-01-31
"""


def test_load_config(tmp_path: Path) -> None:
    """Reads tracked and ignored repositories and allow entries."""
    loaded = config(FULL_CONFIG, tmp_path)
    assert loaded.tracked["elixir-cloud-aai/tesk"] == Tracked("elixir-cloud-aai/TESK")
    assert loaded.tracked["elixir-cloud-aai/foca"] == Tracked(
        "elixir-cloud-aai/foca",
        ("v", "chart-v"),
        False,
        ("foca",),
        ("elixircloud/foca",),
    )
    assert loaded.tracked["elixir-cloud-aai/cloud-components"].prereleases
    assert loaded.ignored == {"ga4gh/task-execution-schemas": "specification"}
    assert loaded.ignored_names == {
        "ga4gh/task-execution-schemas": "ga4gh/task-execution-schemas"
    }
    (allow,) = loaded.allow
    assert allow.entry == "elixir-cloud-aai/foca@chart-v0.4.0"
    assert allow.repo == "elixir-cloud-aai/foca"
    assert allow.prefix == "chart-v"
    assert allow.version == ((0, 4), 3, 0)
    assert allow.until == datetime.date(2027, 1, 31)
    assert loaded.readthedocs == {"foca": "elixir-cloud-aai/foca"}
    assert loaded.images == {"elixircloud/foca": "elixir-cloud-aai/foca"}


def test_load_config_empty(tmp_path: Path) -> None:
    """Accepts an empty configuration."""
    assert config("", tmp_path) == Config()


@pytest.mark.parametrize(
    ("text", "message"),
    [
        ("x = 1", "unknown keys x"),
        ("tracked = 1", "tracked must be a table"),
        ('[tracked]\n"a/b" = 1', "tracked: a/b must be a table"),
        ('[tracked."ab"]', "tracked: ab is not a repository"),
        ('[tracked."a/b/c"]', "tracked: a/b/c is not a repository"),
        ('[tracked."a/b"]\nx = 1', "tracked: a/b: unknown keys x"),
        ('[tracked."a/b"]\ntag_prefixes = "v"', "tag_prefixes must be"),
        ('[tracked."a/b"]\ntag_prefixes = []', "tag_prefixes must be"),
        ('[tracked."a/b"]\ntag_prefixes = [1]', "tag_prefixes must be"),
        ('[tracked."a/b"]\ntag_prefixes = ["1"]', "tag_prefixes must be"),
        ('[tracked."a/b"]\nprereleases = "yes"', "prereleases must be"),
        ('[tracked."a/b"]\nreadthedocs = "p"', "readthedocs must be"),
        ('[tracked."a/b"]\nreadthedocs = ["P"]', "readthedocs must be"),
        ('[tracked."a/b"]\nimages = [""]', "images must be"),
        ('[tracked."a/b"]\nimages = ["x/y:1"]', "images must be"),
        ('[tracked."a/b"]\nimages = ["docker.io/x/y"]', "images must be"),
        ('[tracked."a/b"]\n[tracked."A/B"]', "tracked: A/B is listed twice"),
        (
            '[tracked."a/b"]\nreadthedocs = ["p"]\n[tracked."c/d"]\nreadthedocs = ["p"]',
            "readthedocs project p is mapped twice",
        ),
        (
            '[tracked."a/b"]\nimages = ["x/y"]\n[tracked."c/d"]\nimages = ["X/y"]',
            "image X/y is mapped twice",
        ),
        ("ignored = 1", "ignored must be a table"),
        ('[ignored]\n"a/b" = ""', "ignored: a/b needs a reason"),
        ('[ignored]\n"a" = "r"', "ignored: a is not a repository"),
        ('[tracked."a/b"]\n[ignored]\n"A/b" = "r"', "A/b is both tracked and ignored"),
        ("allow = 1", "allow must be a table"),
        ('[allow]\n"a/b@v1.0" = 1', "allow: a/b@v1.0 must be a table"),
        ('[allow."a/b"]\nreason = "r"\nuntil = 2027-01-01', "not <owner>/<repo>@<tag>"),
        (
            '[allow."a/b@v1.0"]\nreason = "r"\nuntil = 2027-01-01',
            "allow: a/b@v1.0: a/b is not tracked",
        ),
        (
            '[tracked."a/b"]\n[allow."a/b@x1.0"]\nreason = "r"\nuntil = 2027-01-01',
            "allow: a/b@x1.0: x1.0 is not a version tag of a/b",
        ),
        (
            '[tracked."a/b"]\n[allow."a/b@v1.0"]\nreason = ""\nuntil = 2027-01-01',
            "allow: a/b@v1.0 needs a reason",
        ),
        (
            '[tracked."a/b"]\n[allow."a/b@v1.0"]\nreason = "r"',
            "allow: a/b@v1.0 needs an until date",
        ),
        (
            '[tracked."a/b"]\n[allow."a/b@v1.0"]\nreason = "r"\nuntil = 2027-01-01T00:00:00',
            "allow: a/b@v1.0 needs an until date",
        ),
        (
            '[tracked."a/b"]\n[allow."a/b@v1.0"]\nreason = "r"\nuntil = 2027-01-01\nx = 1',
            "allow: a/b@v1.0: unknown keys x",
        ),
        ("[x", "release-check.toml"),
    ],
)
def test_load_config_invalid(tmp_path: Path, text: str, message: str) -> None:
    """Rejects invalid configurations."""
    with pytest.raises(CheckError, match=message):
        config(text, tmp_path)


def test_load_config_missing(tmp_path: Path) -> None:
    """Fails if the file can't be read."""
    with pytest.raises(CheckError, match="missing.toml"):
        check_releases.load_config(tmp_path / "missing.toml")


# Collection

COLLECT_CONFIG = """
[tracked."elixir-cloud-aai/proTES"]
readthedocs = ["protes"]
images = ["elixircloud/protes", "ghcr.io/ga4gh/ga4gh-cli"]
"""


@pytest.mark.parametrize(
    ("text", "pins"),
    [
        (
            "[x](https://github.com/elixir-cloud-aai/TESK/blob/v0.5.2/docs/a.md)",
            [("elixir-cloud-aai/TESK", "elixir-cloud-aai/TESK", "v0.5.2")],
        ),
        (
            "https://github.com/ga4gh/ga4gh-sdk/tree/v0.1.0",
            [("ga4gh/ga4gh-sdk", "ga4gh/ga4gh-sdk", "v0.1.0")],
        ),
        (
            "See https://github.com/a/b/releases/tag/v1.0.0.",
            [("a/b", "a/b", "v1.0.0")],
        ),
        (
            "https://www.github.com/a/b/releases/download/v1.0.0/x.tgz",
            [("a/b", "a/b", "v1.0.0")],
        ),
        ("https://github.com/a/b/pull/3", []),
        ("https://notgithub.com/a/b/blob/v1.0.0/x", []),
        (
            "[d](https://protes.readthedocs.io/en/v0.8.0/x/)",
            [("protes.readthedocs.io", "elixir-cloud-aai/proTES", "v0.8.0")],
        ),
        (
            "<https://other.readthedocs.io/en/v1.0.0/>",
            [("other.readthedocs.io", None, "v1.0.0")],
        ),
        (
            "https://protes.readthedocs.io/en/latest/",
            [("protes.readthedocs.io", "elixir-cloud-aai/proTES", "latest")],
        ),
        ("https://protes.readthedocs.io/", []),
        (
            "image: docker.io/elixircloud/protes:0.8.0",
            [("elixircloud/protes", "elixir-cloud-aai/proTES", "0.8.0")],
        ),
        (
            "docker pull elixircloud/protes:v0.7.0 ghcr.io/ga4gh/ga4gh-cli:0.1.0",
            [
                ("elixircloud/protes", "elixir-cloud-aai/proTES", "v0.7.0"),
                ("ghcr.io/ga4gh/ga4gh-cli", "elixir-cloud-aai/proTES", "0.1.0"),
            ],
        ),
        ("myelixircloud/protes:0.1.0 elixircloud/protes-x:0.1.0", []),
        ("docker.io/other/protes:0.1.0", []),
        (
            "gh attestation verify oci://docker.io/elixircloud/protes:0.8.0",
            [("elixircloud/protes", "elixir-cloud-aai/proTES", "0.8.0")],
        ),
        (
            (
                "git clone --depth 1 --branch v0.3.1 "
                "https://github.com/elixir-cloud-aai/Pubgrade-Sidecar.git"
            ),
            [
                (
                    "elixir-cloud-aai/Pubgrade-Sidecar",
                    "elixir-cloud-aai/Pubgrade-Sidecar",
                    "v0.3.1",
                )
            ],
        ),
        (
            "git clone git@github.com:a/b.git --branch=v1.0.0",
            [("a/b", "a/b", "v1.0.0")],
        ),
        ("git clone --branch v1.0.0 ./local", []),
        (
            (
                "git clone --branch v1.0.0 https://github.com/a/b.git && "
                "git clone --branch v2.0.0 https://github.com/c/d.git; "
                "cat https://github.com/e/f"
            ),
            [("a/b", "a/b", "v1.0.0"), ("c/d", "c/d", "v2.0.0")],
        ),
        (
            "gh release download v1.0.0 -R a/b && gh release download v2.0.0 -R c/d",
            [("a/b", "a/b", "v1.0.0"), ("c/d", "c/d", "v2.0.0")],
        ),
        (
            "See https://protes.readthedocs.io/en/v0.8.0.",
            [("protes.readthedocs.io", "elixir-cloud-aai/proTES", "v0.8.0")],
        ),
        (
            "gh release download v0.6.0 --repo elixir-cloud-aai/trs-filer \\",
            [("elixir-cloud-aai/trs-filer", "elixir-cloud-aai/trs-filer", "v0.6.0")],
        ),
        (
            "gh release download v1.0.0 --pattern x -R=a/b",
            [("a/b", "a/b", "v1.0.0")],
        ),
        ("gh release download v1.0.0 --pattern x", []),
        ("gh release download --repo a/b", []),
        ("https://github.com/a/b/blob/v1.0.0/x <!-- historical -->", []),
        ("<!--historical-->\n[x]: <https://github.com/a/b/blob/v1.0.0/x>", []),
        ("  # <!-- historical -->\n  url: https://github.com/a/b/blob/v1.0.0/x", []),
        (
            "<!-- historical -->\ntext\nhttps://github.com/a/b/blob/v1.0.0/x",
            [("a/b", "a/b", "v1.0.0")],
        ),
    ],
)
def test_collect(
    tmp_path: Path, text: str, pins: list[tuple[str, str | None, str]]
) -> None:
    """Collects the version pins of a page, except marked ones."""
    loaded = config(COLLECT_CONFIG, tmp_path)
    page = write(tmp_path / "page.md", text)
    found = check_releases.collect([page], loaded)
    assert [(p.source, p.repo, p.ref) for p in found] == pins


def test_collect_locations(tmp_path: Path) -> None:
    """Records file and line of each pin."""
    page = write(tmp_path / "a.md", "x\nhttps://github.com/a/b/blob/v1.0.0/x\n")
    assert check_releases.collect([page], Config()) == [
        Pin("a/b", "a/b", "v1.0.0", str(page), 2)
    ]


# Checks

TRACKED = Config(
    tracked={
        "elixir-cloud-aai/tesk": Tracked("elixir-cloud-aai/TESK"),
        "elixir-cloud-aai/foca": Tracked("elixir-cloud-aai/foca", ("v", "chart-v")),
        "a/cc": Tracked("a/cc", prereleases=True),
        "a/tags": Tracked("a/tags", ("",)),
    },
    ignored={"ga4gh/tes": "specification"},
    ignored_names={"ga4gh/tes": "ga4gh/TES"},
)
RELEASES = {
    "elixir-cloud-aai/TESK": [
        rel("v0.5.2", "2026-12-03T18:10:00Z"),
        rel("v0.5.1", "2026-12-02T00:00:00Z"),
        rel("v0.6.0rc1", "2026-12-04T00:00:00Z"),
        rel("tesk-0.1.1", "2020-01-01T00:00:00Z"),
    ],
    "elixir-cloud-aai/foca": [rel("v0.23.0"), rel("chart-v0.5.0"), rel("chart-v0.4.0")],
    "a/cc": [rel("v2.0.0-alpha.51"), rel("v1.0.1")],
    "a/tags": [rel("1.0.0")],
}


def fake_releases(repo: str) -> list[Release]:
    """Returns the releases of `RELEASES`.

    Args:
        repo: The repository.

    Returns:
        Its releases.
    """
    return RELEASES[repo]


def pin(repo: str | None, ref: str, path: str = "docs/a.md", line: int = 1) -> Pin:
    """Builds a pin.

    Args:
        repo: The repository, or None for an unmapped source.
        ref: The tag or version.
        path: The file.
        line: The line.

    Returns:
        The pin.
    """
    return Pin(repo or "x.readthedocs.io", repo, ref, path, line)


def run(pins: list[Pin], unneeded: bool = False) -> tuple[list[Finding], int]:
    """Runs `check` with `TRACKED` and the fake releases.

    Args:
        pins: The pins.
        unneeded: Whether to keep the findings of configured repositories
            that no page links.

    Returns:
        The findings and the number of pins checked.
    """
    findings, checked = check_releases.check(pins, TRACKED, fake_releases, TODAY)
    if not unneeded:
        findings = [f for f in findings if not f.problem.startswith("no page links")]
    return findings, checked


def test_check_current() -> None:
    """Finds nothing if every pin cites the latest release."""
    findings, checked = run(
        [
            pin("elixir-cloud-aai/TESK", "v0.5.2"),
            pin("elixir-cloud-aai/tesk", "main"),
            pin("elixir-cloud-aai/foca", "chart-v0.5.0"),
            pin("elixir-cloud-aai/foca", "v0.23.0"),
            pin("a/cc", "v2.0.0-alpha.51"),
            pin("a/tags", "1.0.0"),
            pin("ga4gh/tes", "v1.1"),
            pin("c/d", "main"),
            pin(None, "latest"),
        ]
    )
    assert findings == []
    assert checked == 5


def test_check_behind() -> None:
    """Reports each page and product with pins behind the latest release."""
    findings, checked = run(
        [
            pin("elixir-cloud-aai/TESK", "v0.5.0", "docs/a.md", 3),
            pin("elixir-cloud-aai/tesk", "v0.5.1", "docs/a.md", 9),
            pin("elixir-cloud-aai/TESK", "v0.4.0", "docs/b.md", 1),
            pin("elixir-cloud-aai/TESK", "v0.5.2", "docs/b.md", 2),
            pin("elixir-cloud-aai/foca", "chart-v0.4.0", "docs/a.md", 5),
            pin("a/cc", "v2.0.0-alpha.50", "docs/a.md", 6),
        ]
    )
    assert checked == 6
    assert findings == [
        Finding(
            "`docs/a.md`",
            "cites `elixir-cloud-aai/TESK` `v0.5.0`, `v0.5.1`; latest release: "
            "[`v0.5.2`](https://github.com/elixir-cloud-aai/TESK/releases/tag/v0.5.2)",
            ("`docs/a.md:3`: `v0.5.0`", "`docs/a.md:9`: `v0.5.1`"),
        ),
        Finding(
            "`docs/a.md`",
            "cites `elixir-cloud-aai/foca` `chart-v0.4.0`; latest release: "
            "[`chart-v0.5.0`](https://github.com/elixir-cloud-aai/foca/releases/tag/chart-v0.5.0)",
            ("`docs/a.md:5`: `chart-v0.4.0`",),
        ),
        Finding(
            "`docs/a.md`",
            "cites `a/cc` `v2.0.0-alpha.50`; latest release: "
            "[`v2.0.0-alpha.51`](https://github.com/a/cc/releases/tag/v2.0.0-alpha.51)",
            ("`docs/a.md:6`: `v2.0.0-alpha.50`",),
        ),
        Finding(
            "`docs/b.md`",
            "cites `elixir-cloud-aai/TESK` `v0.4.0`; latest release: "
            "[`v0.5.2`](https://github.com/elixir-cloud-aai/TESK/releases/tag/v0.5.2)",
            ("`docs/b.md:1`: `v0.4.0`",),
        ),
    ]


def test_check_prereleases_opt_in() -> None:
    """Counts alpha, beta and rc versions only where the configuration opts in."""
    findings, _ = run([pin("elixir-cloud-aai/TESK", "v0.5.2"), pin("a/cc", "v1.0.1")])
    assert [f.problem.split(";")[0] for f in findings] == ["cites `a/cc` `v1.0.1`"]


UNLISTED = "not in `release-check.toml`; add its repository to `tracked` or `ignored`"
RTD_HINT = (
    " (Read the Docs projects and images go into `readthedocs` and `images` of a "
    "tracked repository)"
)


def test_check_unlisted() -> None:
    """Reports version pins of repositories and projects that aren't configured."""
    findings, checked = run(
        [
            pin("c/d", "v1.0.0", "docs/a.md", 1),
            pin("C/d", "v1.0.1", "docs/b.md", 2),
            pin(None, "v1.0.0", "docs/c.md", 3),
        ]
    )
    assert checked == 0
    assert findings == [
        Finding(
            "`c/d`",
            UNLISTED,
            ("`docs/a.md:1`: `v1.0.0`", "`docs/b.md:2`: `v1.0.1`"),
        ),
        Finding(
            "`x.readthedocs.io`",
            UNLISTED + RTD_HINT,
            ("`docs/c.md:3`: `v1.0.0`",),
        ),
    ]


def test_check_unknown_tag_scheme() -> None:
    """Reports version pins whose tag matches no configured prefix."""
    findings, _ = run([pin("elixir-cloud-aai/TESK", "tesk-0.1.1", "docs/a.md", 4)])
    assert findings == [
        Finding(
            "`elixir-cloud-aai/TESK`",
            "tag matches no `tag_prefixes` in `release-check.toml`",
            ("`docs/a.md:4`: `tesk-0.1.1`",),
        )
    ]


def test_check_no_release() -> None:
    """Reports pins of a series without releases."""
    loaded = Config(tracked={"a/b": Tracked("a/b", ("v", "x-v"))})
    findings, _ = check_releases.check(
        [pin("a/b", "x-v1.0.0"), pin("a/b", "x-v1.0.1", line=2)],
        loaded,
        lambda repo: [rel("v1.0.0", "")],
        TODAY,
    )
    assert findings == [
        Finding(
            "`a/b`",
            "no release with tag prefix `x-v`; fix `tag_prefixes` or ignore the repository",
            ("`docs/a.md:1`: `x-v1.0.0`", "`docs/a.md:2`: `x-v1.0.1`"),
        )
    ]


def test_check_newest_release_unknown_scheme() -> None:
    """Reports a repository whose newest release matches no prefix."""
    loaded = Config(tracked={"a/b": Tracked("a/b")})
    findings, _ = check_releases.check(
        [pin("a/b", "v1.0.0")],
        loaded,
        lambda repo: [
            rel("v1.0.0", "2026-01-01T00:00:00Z"),
            rel("app-2.0.0", "2026-02-01T00:00:00Z"),
            rel("v0.9.0", ""),
        ],
        TODAY,
    )
    assert findings == [
        Finding(
            "`a/b`",
            "newest release `app-2.0.0` is not a version with one of the `tag_prefixes` "
            "in `release-check.toml`",
        )
    ]


def test_check_unneeded_entries() -> None:
    """Reports tracked and ignored repositories that no page links."""
    findings, _ = run([pin("elixir-cloud-aai/TESK", "v0.5.2")], unneeded=True)
    assert findings == [
        Finding(
            "`elixir-cloud-aai/foca`", "no page links it; remove it from `tracked`"
        ),
        Finding("`a/cc`", "no page links it; remove it from `tracked`"),
        Finding("`a/tags`", "no page links it; remove it from `tracked`"),
        Finding("`ga4gh/TES`", "no page links it; remove it from `ignored`"),
    ]


def allow_config(until: datetime.date) -> Config:
    """Builds a configuration with one allow entry.

    Args:
        until: The date of the entry.

    Returns:
        The configuration.
    """
    return Config(
        tracked={"a/b": Tracked("a/b")},
        allow=(
            check_releases.Allow(
                "a/b@v1.0", "a/b", "v", ((1,), 3, 0), "partner runs it", until
            ),
        ),
    )


def check_allow(pins: list[Pin], until: datetime.date) -> list[Finding]:
    """Runs `check` with one allow entry and one release of `a/b`, `v2.0.0`.

    Args:
        pins: The pins.
        until: The date of the entry.

    Returns:
        The findings.
    """
    findings, _ = check_releases.check(
        pins, allow_config(until), lambda repo: [rel("v2.0.0")], TODAY
    )
    return findings


def test_check_allowed() -> None:
    """Skips pins allowed by an entry that is still valid."""
    assert check_allow([pin("a/b", "v1.0.0")], TODAY) == []


def test_check_allow_expired() -> None:
    """Reports an expired entry and the pins it no longer allows."""
    findings = check_allow([pin("a/b", "v1.0.0")], TODAY - datetime.timedelta(days=1))
    assert [f.subject for f in findings] == ["`docs/a.md`", "allow `a/b@v1.0`"]
    assert findings[1].problem == (
        "expired on 2026-12-06 (partner runs it); update the pages or renew the entry"
    )


def test_check_allow_unneeded() -> None:
    """Reports an entry that no pin needs."""
    findings = check_allow([pin("a/b", "v2.0.0")], TODAY)
    assert findings == [
        Finding(
            "allow `a/b@v1.0`",
            "no page cites that version behind the latest release; remove the entry",
        )
    ]


@pytest.mark.parametrize(
    ("ref", "result"),
    [
        ("0.8.0", ("v", ((0, 8), 3, 0))),
        ("v0.8.0", ("v", ((0, 8), 3, 0))),
        ("latest", None),
    ],
)
def test_pin_version_image(ref: str, result: Any) -> None:
    """Compares image tags with the first prefix, with or without `v`."""
    tracked = Tracked("a/b", ("v", "chart-v"), images=("org/b",))
    assert (
        check_releases.pin_version(Pin("Org/b", "a/b", ref, "x", 1), tracked) == result
    )


# Releases


def test_fetch_releases(api: str) -> None:
    """Collects published releases over pages, without drafts."""
    first = [release("v1.0.0"), release("v1.1.0", draft=True)]
    first += [release(f"x{i}") for i in range(98)]
    Api.routes = {
        releases_path("a/b", 1): (200, first),
        releases_path("a/b", 2): (200, [release("v0.9.0", None)]),
    }
    found = check_releases.fetch_releases(api, "a/b", None)
    assert found[0] == Release("v1.0.0", "2026-01-01T00:00:00Z")
    assert Release("v0.9.0", "") in found
    assert all(r.tag != "v1.1.0" for r in found)
    assert len(found) == 100
    assert all("Authorization" not in headers for headers in Api.headers_seen)


def test_fetch_releases_sends_token(api: str) -> None:
    """Sends the token if there is one."""
    Api.routes = {releases_path("a/b"): (200, [])}
    assert check_releases.fetch_releases(api, "a/b", "t0k") == []
    assert Api.headers_seen[0]["Authorization"] == "Bearer t0k"


@pytest.mark.parametrize(
    ("body", "message"),
    [
        ({"message": "x"}, "expected a list"),
        (["x"], "malformed release"),
        ([{"draft": False}], "malformed release"),
        ([{"tag_name": "v1", "draft": "no"}], "malformed release"),
        ([{"tag_name": "v1", "draft": False, "published_at": 1}], "malformed release"),
    ],
)
def test_fetch_releases_malformed(api: str, body: Any, message: str) -> None:
    """Fails for answers that aren't lists of releases."""
    Api.routes = {releases_path("a/b"): (200, body)}
    with pytest.raises(CheckError, match=f"GitHub API: a/b: {message}"):
        check_releases.fetch_releases(api, "a/b", None)


def test_fetch_releases_unreachable(api: str) -> None:
    """Names the repository if the API fails."""
    with pytest.raises(CheckError, match="GitHub API: a/b: HTTP 404"):
        check_releases.fetch_releases(api, "a/b", None)


def test_fetch_releases_too_many_pages(
    api: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Stops after `MAX_PAGES` full pages."""
    monkeypatch.setattr(check_releases, "MAX_PAGES", 1)
    monkeypatch.setattr(check_releases, "PER_PAGE", 1)
    Api.routes = {releases_path("a/b", 1, 1): (200, [release("v1.0.0")])}
    with pytest.raises(CheckError, match="more than 1 pages"):
        check_releases.fetch_releases(api, "a/b", None)


# Report


def test_report_without_findings() -> None:
    """Says that all is fine."""
    assert check_releases.report([], 3) == (
        "Checked 3 version pins in the docs against the latest releases. "
        "No page is behind.\n"
    )


def test_report_with_findings() -> None:
    """Lists each finding with its details."""
    text = check_releases.report(
        [
            Finding("`docs/a.md`", "cites x", ("`docs/a.md:1`: `v1`",)),
            Finding("`a/b`", "y"),
        ],
        1,
    )
    assert "Found 2 problems" in text
    assert "`<!-- historical -->`" in text
    assert text.endswith(
        "\n\n- `docs/a.md`: cites x\n  - `docs/a.md:1`: `v1`\n- `a/b`: y\n"
    )


# Command line


@pytest.fixture
def site(tmp_path: Path, api: str, monkeypatch: pytest.MonkeyPatch) -> Path:
    """Copies the fixture repository and serves its releases.

    The fixture holds pages as they were before the operator tutorials were
    moved to TESK chart 0.5.2, tesk-api 2.1.1 and TRS-Filer 0.6.0 (`behind`),
    the same pages after it (`current`), and the configuration.

    Args:
        tmp_path: The pytest fixture.
        api: The base URL of the local API.
        monkeypatch: The pytest fixture.

    Returns:
        The repository, which is also the working directory.
    """
    shutil.copytree(DATA, tmp_path, dirs_exist_ok=True)
    releases = json.loads((DATA / "releases.json").read_text(encoding="utf-8"))
    Api.routes = {releases_path(repo): (200, items) for repo, items in releases.items()}
    monkeypatch.chdir(tmp_path)
    monkeypatch.delenv("GITHUB_TOKEN", raising=False)
    return tmp_path


def test_main_current(site: Path, api: str, capsys: pytest.CaptureFixture[str]) -> None:
    """Exits with 0 for pages that cite the latest releases."""
    assert check_releases.main(["--api-url", f"{api}/", "current"]) == 0
    assert "No page is behind" in capsys.readouterr().out


def test_main_behind(site: Path, api: str, capsys: pytest.CaptureFixture[str]) -> None:
    """Exits with 2 for pages behind and writes the report."""
    output = site / "out" / "releases.md"
    args = ["--api-url", api, "--output", str(output), "--today", "2026-12-07"]
    assert check_releases.main([*args, "behind"]) == 2
    out = capsys.readouterr().out
    assert (
        "`behind/node-onboarding-tutorial.md`: cites `elixir-cloud-aai/TESK` `v0.5.0`"
        in out
    )
    assert "cites `elixir-cloud-aai/tesk-api` `2.1.0`, `v2.1.0`" in out
    assert "cites `elixir-cloud-aai/trs-filer` `v0.5.0`" in out
    # Allowed (`v0.4.0`) and marked (`v0.3.0`) pins are left out
    assert "v0.4.0" not in out
    assert "v0.3.0" not in out
    assert output.read_text(encoding="utf-8") == out


def test_main_token_only_for_github(
    site: Path, api: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Sends `GITHUB_TOKEN` to GitHub's API only, not to another API URL."""
    monkeypatch.setenv("GITHUB_TOKEN", "t0k")
    assert check_releases.main(["--api-url", api, "current"]) == 0
    assert all("Authorization" not in headers for headers in Api.headers_seen)
    calls: list[str | None] = []

    def fetch_releases(api_url: str, repo: str, token: str | None) -> list[Release]:
        calls.append(token)
        return [rel("v9.0.0")]

    monkeypatch.setattr(check_releases, "fetch_releases", fetch_releases)
    assert check_releases.main(["current"]) == 2
    assert set(calls) == {"t0k"}


@pytest.mark.parametrize(
    ("args", "message"),
    [
        (["missing.md"], "no such file"),
        (["--config", "missing.toml"], "missing.toml"),
        (["--today", "7 Dec"], "--today"),
    ],
)
def test_main_cannot_run(
    site: Path,
    api: str,
    capsys: pytest.CaptureFixture[str],
    args: list[str],
    message: str,
) -> None:
    """Exits with 1 if the check can't run."""
    assert check_releases.main(["--api-url", api, *args]) == 1
    assert message in capsys.readouterr().err


def test_main_api_down(
    site: Path, api: str, capsys: pytest.CaptureFixture[str]
) -> None:
    """Exits with 1 if the GitHub API fails."""
    Api.routes = {}
    assert check_releases.main(["--api-url", api, "current"]) == 1
    assert (
        "error: GitHub API: elixir-cloud-aai/TESK: HTTP 404" in capsys.readouterr().err
    )


def test_main_unreadable_page(
    site: Path, api: str, capsys: pytest.CaptureFixture[str]
) -> None:
    """Exits with 1 if a page isn't UTF-8."""
    (site / "current" / "bad.md").write_bytes(b"\xff")
    assert check_releases.main(["--api-url", api, "current"]) == 1
    assert "bad.md" in capsys.readouterr().err


def test_main_output_fails(
    site: Path, api: str, capsys: pytest.CaptureFixture[str]
) -> None:
    """Exits with 1 if the report can't be written."""
    write(site / "out", "a file, not a directory")
    args = ["--api-url", api, "--output", "out/releases.md", "current"]
    assert check_releases.main(args) == 1
    assert "error: out/releases.md" in capsys.readouterr().err


def test_main_default_paths(
    site: Path, api: str, capsys: pytest.CaptureFixture[str]
) -> None:
    """Checks `README.md`, `mkdocs.yml`, `docs` and `includes` by default."""
    shutil.copytree(site / "current", site / "docs")
    write(site / "README.md", "")
    write(site / "mkdocs.yml", "")
    (site / "includes").mkdir()
    assert check_releases.main(["--api-url", api]) == 0
    old = "https://github.com/elixir-cloud-aai/TESK/blob/v0.5.1/x.md\n"
    write(site / "README.md", old)
    write(site / "mkdocs.yml", f"# {old}")
    write(site / "includes" / "x.md", old)
    assert check_releases.main(["--api-url", api]) == 2
    out = capsys.readouterr().out
    for path in ["README.md:1", "mkdocs.yml:1", "includes/x.md:1"]:
        assert f"`{path}`: `v0.5.1`" in out


def test_script(site: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Runs as a script and exits with the status of `main`."""
    monkeypatch.setattr(sys, "argv", ["check_releases.py", "missing.md"])
    with pytest.raises(SystemExit) as info:
        runpy.run_path(str(SCRIPT), run_name="__main__")
    assert info.value.code == 1


def test_repository_config() -> None:
    """Accepts the configuration of this repository."""
    loaded = check_releases.load_config(ROOT / "release-check.toml")
    assert "elixir-cloud-aai/tesk" in loaded.tracked
