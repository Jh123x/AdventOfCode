#!/usr/bin/env python3
"""Run doctest over every Python file in the repository.

Every file is executed in its own interpreter, with its own directory as the
working directory, so that scripts which do work at import time (opening a
sibling `data.txt`, for instance) behave the same here as they do when run by
hand. Isolating each file also keeps duplicate module names apart - there are
several unrelated `main.py` files, plus a `test.py` that shadows the stdlib
package - and stops one file's globals or ``sys.exit`` from affecting another.

Requires Python 3.12 or newer: a couple of the older solutions use `match`
statements and nested-quote f-strings, so on an older interpreter they are
reported as failures before their doctests even run.

Usage:
    python scripts/run_doctests.py
    python scripts/run_doctests.py --timeout 300 --verbose

Exits with a non-zero status if any file fails, so it can gate CI.
"""

from __future__ import annotations

import argparse
import re
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# Files that cannot be checked yet. Prefer fixing the file over adding to this.
SKIP: frozenset[str] = frozenset()

# Never walk into these: a local virtualenv would add thousands of files.
IGNORED_DIRS = frozenset({".git", ".venv", "venv", "env", "node_modules",
                          "__pycache__", ".tox", ".mypy_cache", ".pytest_cache"})


# A relative filename given to open(), e.g. open("data.txt")
OPEN_PATTERN = re.compile(r"""open\(\s*['"]([^'"\n]+)['"]""")


def find_case_mismatch(names: list[str], entries: set[str]) -> list[str]:
    """Names a file opens that exist in its directory only with a different case.

    macOS resolves ``data.txt`` to ``data.TXT``, so this is invisible locally but
    fails on the case-sensitive CI runner.

    >>> find_case_mismatch(["data.txt"], {"data.TXT", "script.py"})
    ["opens 'data.txt' but the file is 'data.TXT'"]
    >>> find_case_mismatch(["data.txt"], {"data.txt"})
    []
    >>> find_case_mismatch(["missing.txt"], {"data.txt"})
    []
    """
    actual_case = {name.lower(): name for name in entries}
    mismatches = []
    for name in names:
        if name in entries:
            continue
        actual = actual_case.get(name.lower())
        if actual is not None:
            mismatches.append(f"opens {name!r} but the file is {actual!r}")
    return mismatches


def opened_filenames(path: Path) -> list[str]:
    """Relative filenames a file opens using an inline string literal."""
    names = []
    for name in OPEN_PATTERN.findall(path.read_text(errors="replace")):
        if name.startswith(("/", "\\")) or "/" in name or "\\" in name:
            continue
        names.append(name)
    return names


def find_python_files(root: Path) -> list[Path]:
    """All .py files in the repo, ignoring .git and virtualenvs."""
    return sorted(
        path
        for path in root.rglob("*.py")
        if not IGNORED_DIRS.intersection(path.relative_to(root).parts)
    )


def run_doctest(path: Path, timeout: int) -> tuple[bool, float, str]:
    """Run `python -m doctest` on one file, from that file's own directory."""
    started = time.monotonic()
    try:
        completed = subprocess.run(
            [sys.executable, "-m", "doctest", path.name],
            cwd=path.parent,
            capture_output=True,
            text=True,
            errors="replace",
            timeout=timeout,
        )
    except subprocess.TimeoutExpired:
        return False, time.monotonic() - started, f"timed out after {timeout}s"

    duration = time.monotonic() - started
    if completed.returncode == 0:
        return True, duration, ""

    output = (completed.stderr or completed.stdout).strip()
    return False, duration, output or f"exit code {completed.returncode}"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--timeout", type=int, default=120,
                        help="seconds allowed per file (default 120)")
    parser.add_argument("-v", "--verbose", action="store_true",
                        help="show the full doctest output for failures")
    args = parser.parse_args()

    files = find_python_files(ROOT)
    failures: list[tuple[Path, str]] = []

    for path in files:
        relative = path.relative_to(ROOT)
        if relative.as_posix() in SKIP:
            print(f"skip     {relative}")
            continue

        # A case mismatch passes on macOS and fails on the Linux runner, so
        # check it here instead of waiting for CI to go red.
        mismatches = find_case_mismatch(
            opened_filenames(path),
            {entry.name for entry in path.parent.iterdir()},
        )
        if mismatches:
            reason = "; ".join(mismatches)
            failures.append((relative, reason))
            print(f"FAILED   {relative}: {reason}")
            continue

        passed, duration, detail = run_doctest(path, args.timeout)
        if passed:
            print(f"ok       {relative} ({duration:.2f}s)")
        else:
            reason = detail.splitlines()[-1] if detail else "unknown error"
            failures.append((relative, reason))
            print(f"FAILED   {relative} ({duration:.2f}s): {reason}")
            if args.verbose:
                print(detail)

    print()
    print(f"{len(files) - len(failures)}/{len(files)} files passed")

    if failures:
        print("\nFailures:")
        for relative, reason in failures:
            print(f"  {relative}: {reason}")
        return 1

    return 0


if __name__ == "__main__":
    sys.exit(main())
