#!/usr/bin/env python3
"""Claude Code PreToolUse hook: stop the agent from deploying to production
without a READY security-grill verdict.

Reads the hook's JSON from stdin. If a Bash command looks like a production
deploy, runs verdict_check.py; if that fails, exits with code 2, which blocks
the command and shows the reason to the agent. Other commands pass through.
Edit DEPLOY_PATTERNS to match how this project deploys.
"""
import fnmatch
import json
import os
import re
import subprocess
import sys

DEFAULT_BRANCHES = ["main", "master", "prod", "production", "release/*"]

DEPLOY_PATTERNS = [
    r"\bvercel\b.*(--prod\b|\bdeploy\b.*--prod)",
    r"\bnetlify\s+deploy\b.*--prod\b",
    r"\bfly(ctl)?\s+deploy\b",
    r"\brailway\s+up\b",
    r"\beb\s+deploy\b",
    r"\bfirebase\s+deploy\b",
    r"\bheroku\s+(container:release|releases:rollback)\b",
    r"\bterraform\s+apply\b",
    r"\bpulumi\s+up\b",
    r"\bkubectl\s+(apply|rollout|set\s+image)\b.*\b(prod|production)\b",
    r"\bhelm\s+(upgrade|install)\b.*\b(prod|production)\b",
    r"\b(npm|pnpm|yarn|bun)\s+(run\s+)?deploy(:prod(uction)?)?\b",
    r"\bgh\s+pr\s+merge\b",
    r"\bgh\s+workflow\s+run\b.*\b(deploy|release|prod)",
]


def production_branches(root):
    try:
        with open(os.path.join(root, ".security-grill", "config.json")) as handle:
            return json.load(handle).get("production_branches") or DEFAULT_BRANCHES
    except (OSError, ValueError):
        return DEFAULT_BRANCHES


def current_branch(root):
    result = subprocess.run(["git", "-C", root, "rev-parse", "--abbrev-ref", "HEAD"], capture_output=True, text=True)
    return result.stdout.strip()


def pushes_to_production(command, root):
    if not re.search(r"\bgit\s+push\b", command):
        return False
    branches = production_branches(root)
    words = [w for w in re.split(r"\s+", command.split("git push", 1)[1]) if w and not w.startswith("-")]
    targets = [w.split(":")[-1].replace("refs/heads/", "") for w in words[1:]] if len(words) > 1 else [current_branch(root)]
    return any(fnmatch.fnmatch(t, p) for t in targets for p in branches)


def main():
    try:
        event = json.load(sys.stdin)
    except ValueError:
        sys.exit(0)
    if event.get("tool_name") != "Bash":
        sys.exit(0)
    command = (event.get("tool_input") or {}).get("command", "")
    root = os.environ.get("CLAUDE_PROJECT_DIR") or event.get("cwd") or "."

    is_deploy = pushes_to_production(command, root) or any(re.search(p, command) for p in DEPLOY_PATTERNS)
    if not is_deploy:
        sys.exit(0)

    checker = os.path.join(root, ".security-grill", "verdict_check.py")
    result = subprocess.run([sys.executable, checker], cwd=root, capture_output=True, text=True)
    if result.returncode != 0:
        print("Production deploy blocked by security-grill.\n" + result.stderr.strip(), file=sys.stderr)
        sys.exit(2)
    sys.exit(0)


if __name__ == "__main__":
    main()
