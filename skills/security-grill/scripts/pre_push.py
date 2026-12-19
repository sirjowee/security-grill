#!/usr/bin/env python3
"""Git pre-push hook: block pushes to production branches without a READY verdict.

Install by copying to .git/hooks/pre-push and making it executable.
Production branches come from .security-grill/config.json ("production_branches"),
or the defaults below. Note: `git push --no-verify` skips hooks, so this is a
safety net on your machine; the CI check is the real lock.
"""
import fnmatch
import json
import os
import subprocess
import sys

DEFAULT_BRANCHES = ["main", "master", "prod", "production", "release/*"]
ZERO_SHA = "0" * 40


def production_branches():
    try:
        with open(os.path.join(".security-grill", "config.json")) as handle:
            return json.load(handle).get("production_branches") or DEFAULT_BRANCHES
    except (OSError, ValueError):
        return DEFAULT_BRANCHES


def main():
    patterns = production_branches()
    checker = os.path.join(".security-grill", "verdict_check.py")
    blocked = False

    for line in sys.stdin:
        parts = line.split()
        if len(parts) != 4:
            continue
        _local_ref, local_sha, remote_ref, _remote_sha = parts
        if local_sha == ZERO_SHA or not remote_ref.startswith("refs/heads/"):
            continue  # branch deletion or a non-branch ref
        branch = remote_ref[len("refs/heads/"):]
        if not any(fnmatch.fnmatch(branch, pattern) for pattern in patterns):
            continue
        print("security-grill: checking push to production branch '%s'..." % branch, file=sys.stderr)
        if subprocess.run([sys.executable, checker, "--target", local_sha]).returncode != 0:
            blocked = True

    sys.exit(1 if blocked else 0)


if __name__ == "__main__":
    main()
