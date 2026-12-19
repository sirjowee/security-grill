#!/usr/bin/env python3
"""Check the security-grill verdict for a commit.

Passes (exit 0) only when:
  1. .security-grill/verdict.json exists in the target commit,
  2. its status is READY,
  3. the commit it reviewed is the target or an ancestor of it, and
  4. nothing outside .security-grill/ changed between the reviewed commit and the target.

Anything else fails (exit 1) with the reason. Used by CI, the pre-push hook,
and the Claude Code deploy guard.

Usage:
  python3 .security-grill/verdict_check.py [--target <commit-ish>] [--service <name>]
"""
import argparse
import json
import subprocess
import sys

VERDICT_PATH = ".security-grill/verdict.json"
IGNORED_PREFIX = ".security-grill/"


def git(*args):
    result = subprocess.run(["git", *args], capture_output=True, text=True)
    return result.returncode, result.stdout.strip(), result.stderr.strip()


def fail(reason, details=None):
    print("security-grill: BLOCKED. " + reason, file=sys.stderr)
    for line in details or []:
        print("  - " + line, file=sys.stderr)
    print("Run the security-grill skill again to get a READY verdict for this code.", file=sys.stderr)
    return 1


def check(target="HEAD", service=None):
    code, target_sha, _ = git("rev-parse", "--verify", target + "^{commit}")
    if code != 0:
        return fail("Can't find commit '%s'." % target)

    code, raw, _ = git("show", "%s:%s" % (target_sha, VERDICT_PATH))
    if code != 0:
        return fail("No verdict file (%s) in commit %s." % (VERDICT_PATH, target_sha[:12]))

    try:
        verdict = json.loads(raw)
    except json.JSONDecodeError as error:
        return fail("The verdict file isn't valid JSON (%s)." % error)

    status = verdict.get("status")
    if service:
        status = (verdict.get("services") or {}).get(service)
        if status is None:
            return fail("The verdict has no entry for service '%s'." % service)

    if status != "READY":
        label = "Service '%s'" % service if service else "The verdict"
        return fail("%s is %s, not READY." % (label, status or "missing"), verdict.get("blocking"))

    reviewed = verdict.get("commit")
    if not reviewed:
        return fail("The verdict doesn't record which commit was reviewed.")
    code, reviewed_sha, _ = git("rev-parse", "--verify", reviewed + "^{commit}")
    if code != 0:
        return fail("The reviewed commit %s isn't in this repository's history." % reviewed[:12])

    code, _, _ = git("merge-base", "--is-ancestor", reviewed_sha, target_sha)
    if code != 0:
        return fail("The reviewed commit %s isn't part of %s's history." % (reviewed_sha[:12], target_sha[:12]))

    code, changed, _ = git("diff", "--name-only", reviewed_sha, target_sha)
    changed = [path for path in changed.splitlines() if path and not path.startswith(IGNORED_PREFIX)]
    if changed:
        shown = changed[:20] + (["... and %d more" % (len(changed) - 20)] if len(changed) > 20 else [])
        return fail("The verdict is stale: code changed after the review at %s." % reviewed_sha[:12], shown)

    print("security-grill: READY (reviewed %s, verdict from %s)." % (reviewed_sha[:12], verdict.get("reviewed_at", "unknown date")))
    return 0


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--target", default="HEAD", help="Commit to check (default: HEAD)")
    parser.add_argument("--service", help="Check one service's verdict instead of the overall one")
    args = parser.parse_args()
    sys.exit(check(args.target, args.service))


if __name__ == "__main__":
    main()
