"""Reports docs pages that cite older versions than a product's latest release.

The script collects the versions of products that the docs pin and compares
each with the latest release of the product's GitHub repository. It
recognizes these pins:

- versioned GitHub links of any owner: `github.com/<owner>/<repo>/blob/<tag>`,
  also `/tree/`, `/releases/tag/` and `/releases/download/`;
- Read the Docs version paths, `<project>.readthedocs.io/<lang>/<version>/`,
  of the projects that `release-check.toml` maps to a repository;
- image references, `[docker.io/]<image>:<tag>`, of the images that
  `release-check.toml` maps to a repository;
- `--branch <tag>` (or `--branch=<tag>`) on a line with a GitHub
  repository URL, e.g. in `git clone`;
- `gh release download <tag>` with `--repo <owner>/<repo>` (or `-R`) on the
  same line.

Branches, commit SHAs and placeholders (e.g. `v$VERSION`) are not versions
and are left out. The latest release of a repository is the highest version
among its published GitHub releases, drafts excluded and pre-releases
included (releases are pre-releases until 1.0), but alpha, beta and rc
versions only where the configuration opts in. Tags are split into a
configured prefix (e.g. `v`, `chart-v`) and a version; each prefix is its
own series, so `chart-v0.4.0` is compared with the latest `chart-v` release
only. Read the Docs versions follow the tags; image tags are compared with
the first prefix of the repository, with or without a leading `v`.

The report lists, per page and product, the pins behind the latest release
with their lines and a link to the release notes: the page should be
reviewed against the release, not only the version string. It also lists:

- version pins of repositories (and Read the Docs projects) that the
  configuration neither tracks nor ignores, so that new products can't slip
  through;
- pins whose tag matches no configured prefix, prefixes without releases,
  and repositories whose newest release matches no configured prefix (a new
  tag scheme);
- tracked or ignored repositories that no page links any more;
- `allow` entries past their `until` date (they no longer allow anything)
  or no longer needed.

Deliberate references to older versions (upgrade notes, deployment
history, what a partner runs) are marked with the HTML comment
`<!-- historical -->`, on the same line or alone on the line right above
(in YAML and shell files as a comment, `# <!-- historical -->`), as for
the archived-repository check. A marker covers every pin on its line, or
on the line below if it stands alone. Deliberate lags of a whole product
version go into `allow` of `release-check.toml`, with a reason and an
`until` date.

Usage:
    python scripts/check_releases.py [--config FILE] [--api-url URL]
        [--today YYYY-MM-DD] [--output FILE] [PATH ...]

Without paths, the script checks the Markdown, YAML, JSON and shell files
of `README.md`, `mkdocs.yml`, `docs` and `includes`. Set `GITHUB_TOKEN` to
raise GitHub's rate limit (any token works; the repositories are public);
it is sent to the default API URL only. The report, in Markdown, goes to
standard output and, with `--output`, to a file.

Exit status: 0 if no page is behind and the configuration is clean, 2 if
the report lists problems, 1 if the check could not run (e.g. the GitHub
API can't be reached or the configuration is invalid).
"""

from __future__ import annotations

import argparse
import datetime
import os
import re
import sys
import tomllib
import urllib.parse
from collections.abc import Callable, Iterable
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from check_archived import MARKER, ONLY_MARKER
from check_services import CheckError, code, fetch_json, find_files

API_URL = "https://api.github.com"
DEFAULT_CONFIG = "release-check.toml"
DEFAULT_PATHS = ["README.md", "mkdocs.yml", "docs", "includes"]
SUFFIXES = {".json", ".md", ".sh", ".yaml", ".yml"}
PER_PAGE = 100
MAX_PAGES = 10

# A version key: the release numbers without trailing zeros, the stage
# (alpha, beta, rc, final) and the pre-release number
Key = tuple[tuple[int, ...], int, int]

STAGES = {"a": 0, "alpha": 0, "b": 1, "beta": 1, "rc": 2}
FINAL = 3
VERSION = re.compile(
    r"(?P<release>\d+(?:\.\d+)+)"
    r"(?:[-.]?(?P<stage>alpha|beta|rc|a|b)[.-]?(?P<number>\d+))?",
    re.IGNORECASE,
)
# Any ref that ends in a version, e.g. `v1.0`, `drs-1.5.0`, `chart-v0.4.0`
VERSIONISH = re.compile(rf".*?(?<![0-9]){VERSION.pattern}", re.IGNORECASE)

REPO = r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+"
REPO_NAME = re.compile(rf"{REPO}")
# Characters that end a ref in a URL, in Markdown, HTML and shell examples
REF = r"[^\s/<>\"'`()\[\]{}|\\#?]+"
# The host starts at a boundary (not e.g. `notgithub.com`)
HOST = r"(?<![\w.-])(?:www\.)?github\.com"
GITHUB_REF = re.compile(
    rf"{HOST}/(?P<repo>{REPO})/(?:blob|tree|releases/tag|releases/download)/"
    rf"(?P<ref>{REF})"
)
READTHEDOCS = re.compile(
    rf"(?<![\w.-])(?P<project>[a-z0-9][a-z0-9-]*)\.readthedocs\.io/"
    rf"[a-z]{{2}}(?:[-_][a-z]+)?/(?P<ref>{REF})",
    re.IGNORECASE,
)
# A repository URL, also an SSH clone URL; a dot ends the name only if no
# name character follows (`.git`, end of sentence)
REPO_URL = re.compile(
    rf"{HOST}[/:](?P<repo>[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+?)(?:\.git)?"
    r"(?![A-Za-z0-9_-]|\.[A-Za-z0-9_-])"
)
BRANCH = re.compile(r"(?<![\w-])--branch[ =](?P<ref>[^\s\"'`]+)")
GH_DOWNLOAD = re.compile(r"\bgh[ \t]+release[ \t]+download[ \t]+(?P<ref>[^\s\"'`-]\S*)")
# Separators of shell commands on one line
COMMANDS = re.compile(r"&&|\|\||;|\|")
GH_REPO = re.compile(rf"(?:--repo|-R)[ =](?P<repo>{REPO})")
TOML_KEYS = {"tracked", "ignored", "allow"}
TRACKED_KEYS = {"tag_prefixes", "prereleases", "readthedocs", "images"}
ALLOW_KEYS = {"reason", "until"}
PROJECT = re.compile(r"[a-z0-9][a-z0-9-]*")
IMAGE = re.compile(r"[a-z0-9][a-z0-9._-]*(?:/[a-z0-9][a-z0-9._-]*)+", re.IGNORECASE)
PREFIX = re.compile(r"(?:.*[^0-9])?")


@dataclass(frozen=True)
class Tracked:
    """A repository whose releases the docs should follow.

    Attributes:
        name: The repository, `<owner>/<repo>`, as configured.
        tag_prefixes: The prefixes of its release tags, each its own series.
        prereleases: Whether alpha, beta and rc versions count as releases.
        readthedocs: Its Read the Docs projects.
        images: Its container images, without `docker.io/`.
    """

    name: str
    tag_prefixes: tuple[str, ...] = ("v",)
    prereleases: bool = False
    readthedocs: tuple[str, ...] = ()
    images: tuple[str, ...] = ()


@dataclass(frozen=True)
class Allow:
    """A deliberate lag of the docs behind a release.

    Attributes:
        entry: The entry as configured, `<owner>/<repo>@<tag>`.
        repo: The repository, in lower case.
        prefix: The tag prefix of the version.
        version: The version allowed.
        reason: Why the docs cite it.
        until: The last day on which the entry applies.
    """

    entry: str
    repo: str
    prefix: str
    version: Key
    reason: str
    until: datetime.date


@dataclass(frozen=True)
class Config:
    """Configuration of the check (`release-check.toml`).

    Attributes:
        tracked: The tracked repositories, by name in lower case.
        ignored: The reasons of the ignored repositories, by name in lower
            case.
        ignored_names: The names of the ignored repositories as configured,
            by name in lower case.
        allow: The allow entries.
        readthedocs: The repository of each Read the Docs project.
        images: The repository of each image, by name in lower case.
    """

    tracked: dict[str, Tracked] = field(default_factory=dict)
    ignored: dict[str, str] = field(default_factory=dict)
    ignored_names: dict[str, str] = field(default_factory=dict)
    allow: tuple[Allow, ...] = ()
    readthedocs: dict[str, str] = field(default_factory=dict)
    images: dict[str, str] = field(default_factory=dict)


@dataclass(frozen=True)
class Pin:
    """A version of a product that the docs cite.

    Attributes:
        source: What the docs name: the repository, the Read the Docs host
            or the image.
        repo: The repository, `<owner>/<repo>`, or None if the source maps
            to none.
        ref: The tag, Read the Docs version or image tag.
        path: The file.
        line: The line number.
    """

    source: str
    repo: str | None
    ref: str
    path: str
    line: int

    @property
    def location(self) -> str:
        """Where the docs cite the version (`file:line`)."""
        return f"{self.path}:{self.line}"


@dataclass(frozen=True)
class Release:
    """A published release.

    Attributes:
        tag: Its tag.
        published: When it was published (ISO 8601), or an empty string.
    """

    tag: str
    published: str


@dataclass(frozen=True)
class Finding:
    """A problem found by the check.

    Attributes:
        subject: What the problem concerns (Markdown).
        problem: What is wrong (Markdown).
        details: Lines under it, e.g. the locations (Markdown).
    """

    subject: str
    problem: str
    details: tuple[str, ...] = ()


def parse_version(text: str) -> Key | None:
    """Parses a version, e.g. `1.0.0rc2` or `2.0.0-alpha.51`.

    Args:
        text: The version, without a tag prefix.

    Returns:
        A key that sorts like the version, or None if the text isn't one.
    """
    match = VERSION.fullmatch(text)
    if match is None:
        return None
    release = tuple(int(part) for part in match["release"].split("."))
    while len(release) > 1 and release[-1] == 0:
        release = release[:-1]
    if match["stage"] is None:
        return release, FINAL, 0
    return release, STAGES[match["stage"].lower()], int(match["number"])


def split_tag(tag: str, prefixes: Iterable[str]) -> tuple[str, Key] | None:
    """Splits a tag into a prefix and a version.

    Args:
        tag: The tag, e.g. `chart-v0.4.0`.
        prefixes: The prefixes to try; the longest that fits wins.

    Returns:
        The prefix and the version key, or None if no prefix fits.
    """
    for prefix in sorted(prefixes, key=len, reverse=True):
        if tag.startswith(prefix):
            version = parse_version(tag[len(prefix) :])
            if version is not None:
                return prefix, version
    return None


def versionish(ref: str) -> bool:
    """Tells whether a ref looks like a version.

    Args:
        ref: A tag, branch or commit.

    Returns:
        True if it ends in a version with at least two numbers.
    """
    return VERSIONISH.fullmatch(ref) is not None


def strings(value: Any, pattern: re.Pattern[str]) -> bool:
    """Tells whether a value is a list of strings that match a pattern.

    Args:
        value: The value.
        pattern: The pattern each string must match in full.

    Returns:
        True if it is such a list.
    """
    return isinstance(value, list) and all(
        isinstance(item, str) and pattern.fullmatch(item) for item in value
    )


def table(data: dict[str, Any], key: str, where: str) -> dict[str, Any]:
    """Returns a table of the configuration.

    Args:
        data: The enclosing table.
        key: The key of the table.
        where: The name of the file, for messages.

    Returns:
        The table, empty if it is missing.

    Raises:
        CheckError: If the value is not a table.
    """
    value = data.get(key, {})
    if not isinstance(value, dict):
        raise CheckError(f"{where}: {key} must be a table")
    return value


def load_tracked(name: str, data: Any, where: str) -> Tracked:
    """Reads and validates one tracked repository.

    Args:
        name: The repository, `<owner>/<repo>`.
        data: Its table.
        where: The name of the file and table, for messages.

    Returns:
        The repository.

    Raises:
        CheckError: If the table is invalid.
    """
    where = f"{where}: {name}"
    if not isinstance(data, dict):
        raise CheckError(f"{where} must be a table")
    unknown = set(data) - TRACKED_KEYS
    if unknown:
        raise CheckError(f"{where}: unknown keys {', '.join(sorted(unknown))}")
    prefixes = data.get("tag_prefixes", ["v"])
    if not strings(prefixes, PREFIX) or not prefixes:
        raise CheckError(
            f"{where}: tag_prefixes must be a non-empty list of prefixes "
            "that don't end in a digit"
        )
    prereleases = data.get("prereleases", False)
    if not isinstance(prereleases, bool):
        raise CheckError(f"{where}: prereleases must be true or false")
    readthedocs = data.get("readthedocs", [])
    if not strings(readthedocs, PROJECT):
        raise CheckError(f"{where}: readthedocs must be a list of project slugs")
    images = data.get("images", [])
    # The pattern of image references adds an optional `docker.io/` itself
    if not strings(images, IMAGE) or any(
        image.split("/", 1)[0].lower() == "docker.io" for image in images
    ):
        raise CheckError(
            f"{where}: images must be a list of image names without tag and "
            "without docker.io/"
        )
    return Tracked(
        name, tuple(prefixes), prereleases, tuple(readthedocs), tuple(images)
    )


def load_allow(entry: str, data: Any, tracked: dict[str, Tracked], where: str) -> Allow:
    """Reads and validates one allow entry.

    Args:
        entry: The entry, `<owner>/<repo>@<tag>`.
        data: Its table.
        tracked: The tracked repositories, by name in lower case.
        where: The name of the file and table, for messages.

    Returns:
        The entry.

    Raises:
        CheckError: If the entry is invalid.
    """
    if not isinstance(data, dict):
        raise CheckError(f"{where}: {entry} must be a table")
    unknown = set(data) - ALLOW_KEYS
    if unknown:
        raise CheckError(f"{where}: {entry}: unknown keys {', '.join(sorted(unknown))}")
    repo, at, tag = entry.partition("@")
    if not at or not REPO_NAME.fullmatch(repo):
        raise CheckError(f"{where}: {entry} is not <owner>/<repo>@<tag>")
    if repo.lower() not in tracked:
        raise CheckError(f"{where}: {entry}: {repo} is not tracked")
    split = split_tag(tag, tracked[repo.lower()].tag_prefixes)
    if split is None:
        raise CheckError(f"{where}: {entry}: {tag} is not a version tag of {repo}")
    reason = data.get("reason")
    if not isinstance(reason, str) or not reason:
        raise CheckError(f"{where}: {entry} needs a reason")
    until = data.get("until")
    # TOML date-times are `datetime` objects, a subclass of `date`
    if not isinstance(until, datetime.date) or isinstance(until, datetime.datetime):
        raise CheckError(f"{where}: {entry} needs an until date (YYYY-MM-DD)")
    return Allow(entry, repo.lower(), split[0], split[1], reason, until)


def load_config(path: Path) -> Config:
    """Reads and validates the configuration.

    Args:
        path: The configuration file (TOML).

    Returns:
        The configuration.

    Raises:
        CheckError: If the file can't be read or is invalid.
    """
    try:
        data = tomllib.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, tomllib.TOMLDecodeError) as exc:
        raise CheckError(f"{path}: {exc}") from exc
    unknown = set(data) - TOML_KEYS
    if unknown:
        raise CheckError(f"{path}: unknown keys {', '.join(sorted(unknown))}")
    tracked: dict[str, Tracked] = {}
    readthedocs: dict[str, str] = {}
    images: dict[str, str] = {}
    for name, entry in table(data, "tracked", str(path)).items():
        if not REPO_NAME.fullmatch(name):
            raise CheckError(f"{path}: tracked: {name} is not a repository")
        if name.lower() in tracked:
            raise CheckError(f"{path}: tracked: {name} is listed twice")
        repo = load_tracked(name, entry, f"{path}: tracked")
        tracked[name.lower()] = repo
        for project in repo.readthedocs:
            if project in readthedocs:
                raise CheckError(
                    f"{path}: readthedocs project {project} is mapped twice"
                )
            readthedocs[project] = name
        for image in repo.images:
            if image.lower() in images:
                raise CheckError(f"{path}: image {image} is mapped twice")
            images[image.lower()] = name
    ignored: dict[str, str] = {}
    ignored_names: dict[str, str] = {}
    for name, reason in table(data, "ignored", str(path)).items():
        if not REPO_NAME.fullmatch(name):
            raise CheckError(f"{path}: ignored: {name} is not a repository")
        if not isinstance(reason, str) or not reason:
            raise CheckError(f"{path}: ignored: {name} needs a reason")
        if name.lower() in tracked:
            raise CheckError(f"{path}: {name} is both tracked and ignored")
        ignored[name.lower()] = reason
        ignored_names[name.lower()] = name
    allow = tuple(
        load_allow(entry, value, tracked, f"{path}: allow")
        for entry, value in table(data, "allow", str(path)).items()
    )
    return Config(tracked, ignored, ignored_names, allow, readthedocs, images)


def image_pattern(images: Iterable[str]) -> re.Pattern[str] | None:
    """Builds the pattern of references to the configured images.

    Args:
        images: The image names, in lower case.

    Returns:
        The pattern, or None without images.
    """
    names = sorted(images, key=len, reverse=True)
    if not names:
        return None
    alternatives = "|".join(re.escape(name) for name in names)
    return re.compile(
        # Also right after `oci://`, as in `gh attestation verify oci://...`
        rf"(?:(?<=oci://)|(?<![\w./-]))(?:docker\.io/)?"
        rf"(?P<image>{alternatives}):(?P<ref>[\w][\w.-]*)",
        re.IGNORECASE,
    )


def line_pins(
    text: str, config: Config, images: re.Pattern[str] | None
) -> list[tuple[str, str | None, str]]:
    """Finds the version pins on one line.

    Args:
        text: The line.
        config: The configuration.
        images: The pattern of the configured images, from `image_pattern`.

    Returns:
        The source, repository and ref of each pin, in order of kind.
    """
    pins: list[tuple[str, str | None, str]] = []
    for match in GITHUB_REF.finditer(text):
        pins.append((match["repo"], match["repo"], match["ref"].rstrip(".,;:")))
    for match in READTHEDOCS.finditer(text):
        project = match["project"].lower()
        pins.append(
            (
                f"{project}.readthedocs.io",
                config.readthedocs.get(project),
                match["ref"].rstrip(".,;:"),
            )
        )
    if images is not None:
        for match in images.finditer(text):
            image = match["image"]
            pins.append((image, config.images[image.lower()], match["ref"].rstrip(".")))
    # Each shell command on its own, so that a branch or tag pairs with the
    # repository of the same command
    for command in COMMANDS.split(text):
        branch = BRANCH.search(command)
        url = REPO_URL.search(command)
        if branch is not None and url is not None:
            pins.append((url["repo"], url["repo"], branch["ref"]))
        download = GH_DOWNLOAD.search(command)
        repo = GH_REPO.search(command)
        if download is not None and repo is not None:
            pins.append((repo["repo"], repo["repo"], download["ref"]))
    return pins


def collect(files: Iterable[Path], config: Config) -> list[Pin]:
    """Collects the version pins of files, except marked ones.

    Args:
        files: The files to read.
        config: The configuration.

    Returns:
        The pins, in order of file and line. Refs of all kinds are
        included, also branches, for `check` to sort out.

    Raises:
        CheckError: If a file can't be read.
    """
    images = image_pattern(config.images)
    pins = []
    for path in files:
        try:
            text = path.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError) as exc:
            raise CheckError(f"{path}: {exc}") from exc
        previous = ""
        for number, line in enumerate(text.splitlines(), start=1):
            if not MARKER.search(line) and not ONLY_MARKER.match(previous):
                for source, repo, ref in line_pins(line, config, images):
                    pins.append(Pin(source, repo, ref, str(path), number))
            previous = line
    return pins


def fetch_releases(api_url: str, repo: str, token: str | None) -> list[Release]:
    """Fetches the published releases of a repository.

    Args:
        api_url: The base URL of the GitHub REST API.
        repo: The repository, `<owner>/<repo>`.
        token: A GitHub token, or None for anonymous requests.

    Returns:
        The releases, drafts excluded.

    Raises:
        CheckError: If the API can't be reached, answers with something
            that isn't a list of releases, or has more than `MAX_PAGES`
            pages.
    """
    headers = {
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
    }
    # Not sent again on redirects, which may lead to other hosts
    secret = {"Authorization": f"Bearer {token}"} if token else {}
    found = []
    for page in range(1, MAX_PAGES + 1):
        url = f"{api_url}/repos/{repo}/releases?per_page={PER_PAGE}&page={page}"
        try:
            items = fetch_json(url, headers, secret)
        except CheckError as exc:
            raise CheckError(f"GitHub API: {repo}: {exc}") from exc
        if not isinstance(items, list):
            raise CheckError(f"GitHub API: {repo}: expected a list of releases")
        for item in items:
            if (
                not isinstance(item, dict)
                or not isinstance(item.get("tag_name"), str)
                or not isinstance(item.get("draft"), bool)
                or not isinstance(item.get("published_at") or "", str)
            ):
                raise CheckError(f"GitHub API: {repo}: malformed release")
            if not item["draft"]:
                found.append(Release(item["tag_name"], item.get("published_at") or ""))
        if len(items) < PER_PAGE:
            return found
    raise CheckError(f"GitHub API: {repo}: more than {MAX_PAGES} pages of releases")


def latest_releases(
    releases: list[Release], tracked: Tracked
) -> dict[str, tuple[Key, str]]:
    """Finds the latest release of each tag prefix.

    Args:
        releases: The releases of the repository.
        tracked: The repository's configuration.

    Returns:
        The version key and tag of the latest release, by prefix.
    """
    latest: dict[str, tuple[Key, str]] = {}
    for item in releases:
        split = split_tag(item.tag, tracked.tag_prefixes)
        if split is None:
            continue
        prefix, version = split
        if version[1] != FINAL and not tracked.prereleases:
            continue
        if prefix not in latest or version > latest[prefix][0]:
            latest[prefix] = (version, item.tag)
    return latest


def pin_version(pin: Pin, tracked: Tracked) -> tuple[str, Key] | None:
    """Splits the ref of a pin into a tag prefix and a version.

    Image tags are compared with the first prefix, with or without a
    leading `v`.

    Args:
        pin: The pin.
        tracked: The configuration of its repository.

    Returns:
        The prefix and the version key, or None if the ref has neither.
    """
    if pin.source.lower() in {image.lower() for image in tracked.images}:
        version = parse_version(pin.ref.removeprefix("v"))
        return None if version is None else (tracked.tag_prefixes[0], version)
    return split_tag(pin.ref, tracked.tag_prefixes)


def detail(pin: Pin) -> str:
    """Renders the location and ref of a pin.

    Args:
        pin: The pin.

    Returns:
        E.g. `` `docs/a.md:3`: `v0.5.0` ``.
    """
    return f"{code(pin.location)}: {code(pin.ref)}"


def release_link(repo: str, tag: str) -> str:
    """Renders a link to the notes of a release.

    Args:
        repo: The repository, `<owner>/<repo>`.
        tag: The tag of the release.

    Returns:
        The Markdown link.
    """
    quoted = urllib.parse.quote(tag, safe="")
    return f"[{code(tag)}](https://github.com/{repo}/releases/tag/{quoted})"


def series(
    tracked: Tracked, releases: list[Release]
) -> tuple[dict[str, tuple[Key, str]], Finding | None]:
    """Finds the latest releases of a repository and checks its tag scheme.

    Args:
        tracked: The repository's configuration.
        releases: Its releases.

    Returns:
        The version key and tag of the latest release by tag prefix, from
        `latest_releases`, and a finding if the newest release (by date)
        isn't a version with one of the prefixes, e.g. after a change of
        the tag scheme.
    """
    dated = [item for item in releases if item.published]
    finding = None
    if dated:
        last = max(dated, key=lambda item: item.published)
        if split_tag(last.tag, tracked.tag_prefixes) is None:
            finding = Finding(
                code(tracked.name),
                f"newest release {code(last.tag)} is not a version with one of "
                "the `tag_prefixes` in `release-check.toml`",
            )
    return latest_releases(releases, tracked), finding


def grouped(subject: str, problem: str, cited: list[Pin]) -> Finding:
    """Builds a finding that lists the pins it concerns.

    Args:
        subject: What the problem concerns (Markdown).
        problem: What is wrong (Markdown).
        cited: The pins.

    Returns:
        The finding.
    """
    return Finding(subject, problem, tuple(detail(pin) for pin in cited))


def config_findings(
    config: Config, named: set[str], used: set[str], today: datetime.date
) -> list[Finding]:
    """Checks the configuration against the pins.

    Args:
        config: The configuration.
        named: The repositories that pages link, in lower case.
        used: The allow entries that allowed a pin.
        today: The date against which allow entries expire.

    Returns:
        Tracked and ignored repositories that no page links, and allow
        entries that are expired or not needed.
    """
    findings = [
        Finding(code(tracked.name), "no page links it; remove it from `tracked`")
        for key, tracked in config.tracked.items()
        if key not in named
    ]
    findings += [
        Finding(code(name), "no page links it; remove it from `ignored`")
        for key, name in config.ignored_names.items()
        if key not in named
    ]
    for allow in config.allow:
        subject = f"allow {code(allow.entry)}"
        if allow.until < today:
            findings.append(
                Finding(
                    subject,
                    f"expired on {allow.until.isoformat()} ({allow.reason}); "
                    "update the pages or renew the entry",
                )
            )
        elif allow.entry not in used:
            findings.append(
                Finding(
                    subject,
                    "no page cites that version behind the latest release; "
                    "remove the entry",
                )
            )
    return findings


def check(
    pins: list[Pin],
    config: Config,
    releases: Callable[[str], list[Release]],
    today: datetime.date,
) -> tuple[list[Finding], int]:
    """Checks the pins against the latest releases and the configuration.

    Each pin falls into one group: unlisted (its repository or Read the
    Docs project is not configured), ignored, not a version, an unknown tag
    scheme, a prefix without releases, current, allowed or behind. Pins
    behind are grouped by page and product, the others by product.

    Args:
        pins: The pins, from `collect`.
        config: The configuration.
        releases: Fetches the releases of a repository.
        today: The date against which allow entries expire.

    Returns:
        The findings, and the number of pins checked against a release.
    """
    latest: dict[str, dict[str, tuple[Key, str]]] = {}
    scheme: list[Finding] = []
    behind: dict[tuple[str, str, str], list[Pin]] = {}
    unlisted: dict[str, list[Pin]] = {}
    unknown: dict[str, list[Pin]] = {}
    missing: dict[tuple[str, str], list[Pin]] = {}
    named: set[str] = set()
    used: set[str] = set()
    active = [allow for allow in config.allow if today <= allow.until]
    checked = 0
    for pin in pins:
        key = pin.repo.lower() if pin.repo is not None else None
        if key is not None:
            named.add(key)
        if key is None or (key not in config.tracked and key not in config.ignored):
            if versionish(pin.ref):
                unlisted.setdefault(pin.source.lower(), []).append(pin)
            continue
        if key in config.ignored:
            continue
        tracked = config.tracked[key]
        split = pin_version(pin, tracked)
        if split is None:
            if versionish(pin.ref):
                unknown.setdefault(tracked.name, []).append(pin)
            continue
        prefix, version = split
        checked += 1
        if key not in latest:
            latest[key], finding = series(tracked, releases(tracked.name))
            scheme += [finding] if finding is not None else []
        if prefix not in latest[key]:
            missing.setdefault((tracked.name, prefix), []).append(pin)
        elif version < latest[key][prefix][0]:
            allowed = {
                allow.entry
                for allow in active
                if (allow.repo, allow.prefix, allow.version) == (key, prefix, version)
            }
            used |= allowed
            if not allowed:
                behind.setdefault((pin.path, key, prefix), []).append(pin)
    findings = []
    for (path, key, prefix), cited in sorted(
        behind.items(), key=lambda item: item[0][0]
    ):
        name = config.tracked[key].name
        refs = ", ".join(code(ref) for ref in sorted({pin.ref for pin in cited}))
        link = release_link(name, latest[key][prefix][1])
        findings.append(
            grouped(
                code(path), f"cites {code(name)} {refs}; latest release: {link}", cited
            )
        )
    findings += [
        grouped(
            code(cited[0].source),
            "not in `release-check.toml`; add its repository to `tracked` or "
            "`ignored`"
            + (
                " (Read the Docs projects and images go into `readthedocs` "
                "and `images` of a tracked repository)"
                if cited[0].repo is None
                else ""
            ),
            cited,
        )
        for cited in unlisted.values()
    ]
    findings += [
        grouped(
            code(name), "tag matches no `tag_prefixes` in `release-check.toml`", cited
        )
        for name, cited in unknown.items()
    ]
    findings += [
        grouped(
            code(name),
            f"no release with tag prefix {code(prefix)}; fix `tag_prefixes` "
            "or ignore the repository",
            cited,
        )
        for (name, prefix), cited in missing.items()
    ]
    findings += scheme
    return findings + config_findings(config, named, used, today), checked


def report(findings: list[Finding], checked: int) -> str:
    """Renders the findings as Markdown.

    Args:
        findings: The findings.
        checked: The number of pins checked against a release.

    Returns:
        The report.
    """
    summary = f"Checked {checked} version pins in the docs against the latest releases."
    if not findings:
        return f"{summary} No page is behind.\n"
    lines = [
        (
            f"{summary} Found {len(findings)} problems (configuration: "
            "`release-check.toml`). Review each page against the release "
            "notes and update what changed, or mark deliberate references "
            "to older versions with `<!-- historical -->`:"
        ),
        "",
    ]
    for finding in findings:
        lines.append(f"- {finding.subject}: {finding.problem}")
        lines += [f"  - {item}" for item in finding.details]
    return "\n".join(lines) + "\n"


def parse_args(args: list[str]) -> argparse.Namespace:
    """Parses the command line.

    Args:
        args: The arguments, without the program name.

    Returns:
        The parsed arguments.
    """
    parser = argparse.ArgumentParser(
        description="Report docs pages behind the latest product releases."
    )
    parser.add_argument("paths", nargs="*", help="files and directories")
    parser.add_argument("--config", default=DEFAULT_CONFIG, type=Path)
    parser.add_argument("--api-url", default=API_URL, help="GitHub REST API")
    parser.add_argument("--today", help="date for allow entries (YYYY-MM-DD)")
    parser.add_argument("--output", type=Path, help="also write the report here")
    return parser.parse_args(args)


def main(args: list[str]) -> int:
    """Runs the check.

    Args:
        args: The command line arguments, without the program name.

    Returns:
        The exit status: 0 without problems, 2 with problems, 1 if the
        check could not run.
    """
    options = parse_args(args)
    try:
        try:
            today = (
                datetime.date.fromisoformat(options.today)
                if options.today
                else datetime.date.today()
            )
        except ValueError as exc:
            raise CheckError(f"--today: {exc}") from exc
        config = load_config(options.config)
        files = find_files(options.paths or DEFAULT_PATHS, SUFFIXES)
        pins = collect(files, config)
        api_url = options.api_url.rstrip("/")
        # The token goes to GitHub's own API only, never to another --api-url
        token = os.environ.get("GITHUB_TOKEN") if api_url == API_URL else None
        findings, checked = check(
            pins, config, lambda repo: fetch_releases(api_url, repo, token), today
        )
    except CheckError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    text = report(findings, checked)
    print(text, end="")
    if options.output is not None:
        try:
            options.output.parent.mkdir(parents=True, exist_ok=True)
            options.output.write_text(text, encoding="utf-8")
        except OSError as exc:
            print(f"error: {options.output}: {exc}", file=sys.stderr)
            return 1
    return 2 if findings else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
