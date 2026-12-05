# SPDX-License-Identifier: MIT
# Copyright Joshua Garcia Nieves (Y0shm4st3r)
# Escrito con Claude (Opus 5.5)
"""Check that a branch is safe to publish before pushing it or opening a PR.

Dojo is a public repository. This script reads the lines a branch adds
(compared with a base, origin/main by default), the messages of its commits,
and optionally a text file such as a PR description, and reports anything
that should not be public: local home paths, private network addresses,
AI session links, internal plan IDs, and things that look like secrets.

Usage:
    python herramientas/check_public.py                  # branch vs origin/main
    python herramientas/check_public.py --base main      # another base
    python herramientas/check_public.py --text pr.md     # also check a file
Exit code 0 when clean, 1 when something was found, 2 on a git error.
"""

from __future__ import annotations

import argparse
import re
import subprocess
import sys
from pathlib import Path

# (name, pattern, why). Patterns run on single lines.
RULES: list[tuple[str, re.Pattern[str], str]] = [
    ("home path", re.compile(r"(/home/[A-Za-z0-9._-]+/|/Users/[A-Za-z0-9._-]+/|[A-Za-z]:\\Users\\[^\\\s]+\\)"),
     "local paths reveal the user name and machine layout"),
    ("private IP", re.compile(r"(?<![\d.])(10\.\d{1,3}\.\d{1,3}\.\d{1,3}|192\.168\.\d{1,3}\.\d{1,3}"
                              r"|172\.(1[6-9]|2\d|3[01])\.\d{1,3}\.\d{1,3})(?![\d.])"),
     "internal network addresses"),
    ("AI session link", re.compile(r"(claude\.ai/code/session|Claude-Session:|chatgpt\.com/codex/tasks)", re.I),
     "links to private AI sessions"),
    ("internal plan ID", re.compile(r"\b[A-Z]{2,8}-\d{3}[a-z0-9]*\b"),
     "plan IDs mean nothing to readers; describe the change instead"),
    ("private key", re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----"), "key material"),
    ("API key", re.compile(r"\b(sk-[A-Za-z0-9_-]{20,}|AIza[0-9A-Za-z_-]{30,}|gh[pousr]_[A-Za-z0-9]{30,}"
                           r"|gsk_[A-Za-z0-9]{30,}|AKIA[0-9A-Z]{16}|xox[baprs]-[A-Za-z0-9-]{10,})\b"),
     "looks like a real token"),
]

# Plan-ID shapes that are real public names, not internal plans.
ALLOWED_IDS = re.compile(r"\b(UTF-8|ISO-\d+|SHA-\d+|CVE-\d{4}|RFC-\d+|GPL-\d|LGPL-\d|AGPL-\d|WCAG-\d|EPL-\d)", re.I)

# Files whose additions are generated or vendored; findings there are noise.
SKIP = re.compile(r"(^|/)(package-lock\.json|Cargo\.lock|.*\.min\.js|.*\.svg|.*\.woff2?)$")
SELF = {"herramientas/check_public.py", "tests/test_check_public.py"}


def git(*args: str) -> str:
    return subprocess.run(["git", *args], check=True, capture_output=True, text=True).stdout


def scan(line: str) -> list[str]:
    hits = []
    for name, pattern, _ in RULES:
        for match in pattern.finditer(line):
            if name == "internal plan ID" and ALLOWED_IDS.match(match.group(0)):
                continue
            hits.append(f"{name}: {match.group(0)}")
    return hits


def added_lines(base: str):
    """Yield (file, line number, text) for every line the branch adds."""
    diff = git("diff", "--unified=0", "--no-color", f"{base}...HEAD")
    path, number = None, 0
    for raw in diff.splitlines():
        if raw.startswith("+++ "):
            path = raw[6:] if raw.startswith("+++ b/") else None
        elif raw.startswith("@@"):
            number = int(re.search(r"\+(\d+)", raw).group(1))
        elif raw.startswith("+") and path:
            yield path, number, raw[1:]
            number += 1


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--base", default="origin/main", help="branch to compare with (default origin/main)")
    parser.add_argument("--text", type=Path, action="append", default=[], help="extra file to check, e.g. a PR body")
    args = parser.parse_args()

    found = []
    try:
        for path, number, text in added_lines(args.base):
            if SKIP.search(path) or path in SELF:
                continue
            found += [f"{path}:{number}: {hit}" for hit in scan(text)]
        for sha, message in (entry.split("\x1f", 1) for entry in
                             git("log", "--format=%h\x1f%B\x1e", f"{args.base}..HEAD").split("\x1e") if "\x1f" in entry):
            for line in message.splitlines():
                found += [f"commit {sha.strip()}: {hit}" for hit in scan(line)]
    except subprocess.CalledProcessError as error:
        print(f"git failed: {error.stderr.strip()}", file=sys.stderr)
        return 2
    for extra in args.text:
        for number, line in enumerate(extra.read_text(encoding="utf-8").splitlines(), 1):
            found += [f"{extra}:{number}: {hit}" for hit in scan(line)]

    if not found:
        print("check_public: nothing private found")
        return 0
    print("check_public: fix these before publishing:")
    for item in found:
        print("  " + item)
    print("\nWhy: " + "; ".join(f"{name} ({why})" for name, _, why in RULES))
    return 1


if __name__ == "__main__":
    sys.exit(main())
