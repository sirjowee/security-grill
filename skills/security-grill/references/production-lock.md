# Production lock

The gate in SKILL.md is an instruction: it stops this session from deploying. The production lock enforces the verdict outside the session too, using the files in `scripts/` and `assets/`.

## The verdict file

At the end of every session, write `.security-grill/verdict.json` in the project:

```json
{
  "schema": 1,
  "status": "BLOCKED",
  "commit": "<full SHA of the commit that was reviewed>",
  "reviewed_at": "<ISO date and time>",
  "skill_version": "<version from SKILL.md metadata>",
  "services": { "api-gateway": "BLOCKED", "users": "READY" },
  "blocking": ["#2 Mass assignment (Confirmed High)", "S4 No rate limiting on login", "T1 No test setup"]
}
```

- `status` is READY only when the ship verdict is READY. `services` appears only when there are several services.
- `commit` is the commit that was reviewed: `git rev-parse HEAD` **before** writing the file, with a clean working tree. If there are uncommitted changes, ask me to commit them first; a verdict can't cover code that isn't committed.
- The file is a permanent project change: tell me to commit it. Only the verdict file and other files in `.security-grill/` can change after the review; any other change makes the verdict stale, which blocks again.

## The three locks

| Lock | Where it runs | What it stops | Can it be skipped? |
|---|---|---|---|
| **CI check** (`assets/security-gate.yml`) | GitHub's servers, on every PR and push to production branches | Merging or deploying without a READY, current verdict | **No**, once it's a required check in branch protection and the deploy job `needs` it |
| **Pre-push hook** (`scripts/pre_push.py`) | My machine, on `git push` | Pushing to a production branch | Yes, with `git push --no-verify`: a safety net, not the lock |
| **Claude Code guard** (`scripts/claude_deploy_guard.py`) | Claude Code, before every shell command | An AI agent running a production deploy, in any session | Only by editing the settings file |

All three run the same check, `scripts/verdict_check.py`, which passes only when the verdict is READY, the reviewed commit is in the target's history, and nothing outside `.security-grill/` changed since.

## Installing (offer this at the end of every session)

Show the plan and get one yes. These are permanent project changes, not part of the throwaway test copy.

1. Copy `scripts/verdict_check.py`, `scripts/pre_push.py` and `scripts/claude_deploy_guard.py` into `.security-grill/` in the project.
2. Write `.security-grill/config.json` with the production branches found in Round 0: `{"production_branches": ["main", "release/*"]}`.
3. **CI check:** copy `assets/security-gate.yml` to `.github/workflows/security-gate.yml`, set its branches to the production branches, and pin `actions/checkout` to the full commit SHA of its latest release. Add `needs: security-gate` to the deploy job. If the repo uses another CI, write the same step for it: run `python3 .security-grill/verdict_check.py --target <commit>` with full git history, and fail the job if it fails.
4. **Branch protection:** I have to do this in the repository settings. Tell me exactly where: make `security-gate` a required status check on each production branch. Offer to do it with `gh api` if I ask and the GitHub CLI is signed in with admin rights.
5. **CODEOWNERS:** add `/.security-grill/ @<owner>` and `/.github/workflows/ @<owner>` so the verdict and the gate can't change without review.
6. **Pre-push hook:** copy `pre_push.py` to `.git/hooks/pre-push` and make it executable. It's per clone; tell me each developer needs to install it.
7. **Claude Code guard:** merge `assets/claude-settings-hook.json` into `.claude/settings.json`, and adjust `DEPLOY_PATTERNS` in the guard to this project's deploy commands.
8. Prove each lock works: run the check and show it failing on the current verdict, show the guard blocking a deploy command (exit code 2), and show the pre-push hook blocking a dry push to a production branch.

## No CI or no remote

If the project has no CI, or deploys from a developer's machine (e.g. a local `vercel --prod`), the CI check can't be installed yet. Say so plainly: the only lock that can't be skipped is missing. Install the pre-push hook and the Claude Code guard if I agree, recommend setting up CI with the gate as a required check, and remember T3 already blocks until tests run before deploy.

## Limits to tell me

- Someone with write access could edit the verdict file to say READY. CODEOWNERS review on `.security-grill/` is what stops that; without it, the lock trusts whoever commits.
- Only the CI check, made required in branch protection, can't be skipped. The pre-push hook and the Claude Code guard can.
- The scripts need `python3` and `git`.
