# security-grill

**A relentless, round-based, proof-based security interview for your app — and a gate that keeps it out of production until the risks are fixed.**

`security-grill` is an agent skill that follows the open [Agent Skills](https://agentskills.io) standard, so it works in Claude Code, OpenAI Codex, Gemini CLI, GitHub Copilot, Cursor and other agents that read `SKILL.md`. Instead of scanning your code once and dumping a report, it reads your codebase, then grills you across 31 vulnerability classes in seven short rounds, until every risk is either confirmed, fixed, or ruled out. Nothing is marked safe or vulnerable without proof, and it finishes with a findings table that shows the proof for every line.

It's built for the apps people are actually shipping in 2026: web apps, APIs, webhooks, cloud storage, and features that put an LLM in the loop.

---

## Why a grill, not a scan

Most security skills audit code in a single pass. That catches what's *in* the code, but misses what isn't:

- Which routes are meant to be public?
- Is that S3 bucket private in the console, or just in your head?
- Does your payment provider sign its webhooks, and do you check?
- What can your AI agent actually touch?

The code can't answer those. You can. `security-grill` reads everything it can first, then asks you only what the code can't tell it, and offers a recommended answer with every question so you can reply "yes, that" or correct it.

| | One-pass audit skills | Design-time security grills | **security-grill** |
|---|---|---|---|
| Format | Report | Interview | Interview |
| When | Any time | Before code exists | **Before you ship** |
| Reads your code | Yes | No | **Yes, before asking** |
| Fixed checklist | Usually OWASP Top 10 | Threat model | **31 named classes, incl. business logic, AI risks and OWASP hardening** |
| Proof required | Varies | No | **Yes, for every status, safe or vulnerable** |
| Blocks production deploys | No | No | **Yes, until blocking risks are proven fixed** |
| Damage warnings | Rarely | No | **For every unresolved risk, and every weak fix** |
| Output | Findings | Design doc | **Ship verdict + findings table with proof and damage per line** |

---

## What it covers

31 vulnerability classes in seven rounds, plus a 32nd for repos with several services. The order matters: earlier answers shape later questions (how login works decides how session hijacking and privilege escalation get probed).

**Round 0: Map the app.** Stack, entry points, auth model, data stores, AI usage, how production deploys, and the test setup, mostly read from the code.

**Round 1: Identity and access**
1. Authentication bypass
2. Unauthenticated endpoints
3. Session hijacking
4. Privilege escalation (IDOR)
5. Mass assignment
6. Account recovery and password reset
7. Multi-factor authentication
8. Service-to-service trust *(only when there are several services)*

**Round 2: Business logic**

9. Business logic abuse (negative amounts, client-set prices, skipped steps, reused coupons)
10. Race conditions (double spending, double redemption, overselling)

**Round 3: Input and injection**

11. No input validation
12. SQL injection
13. Cross-site scripting (XSS)
14. Remote code execution (RCE)
15. No file upload validation

**Round 4: Cross-origin and outbound**

16. Cross-site request forgery (CSRF)
17. Misconfigured CORS
18. Server-side request forgery (SSRF)
19. Unverified webhooks

**Round 5: Secrets and storage**

20. Exposed API keys
21. Public storage buckets

**Round 6: AI features**

22. Prompt injection
23. Excessive AI permissions
24. Sensitive data and system prompt leakage
25. Unbounded AI usage (runaway cost)

**Round 7: Hardening** (on by default)

26. Weak password storage and encryption
27. Missing rate limiting
28. Security misconfiguration
29. Outdated or vulnerable dependencies
30. Build pipeline and supply chain
31. Logging and alerting
32. Error handling

Round 7 has seven **severe cases** that block shipping outright, with no exceptions, until each is proven absent: plain-text or weakly hashed passwords, a dependency with a known exploitable critical vulnerability, debug mode or an admin panel exposed in production, no rate limiting on login, no HTTPS, secrets in logs, and auth that fails open. Saying "skip hardening" skips the rest of the round, not these.

Classes that don't apply (no file uploads, no AI features) are marked N/A, with the search that proves it.

---

## How it behaves

- **Rounds, not walls.** Each round opens with what it already found in the code (with file and line), then asks at most 7 numbered questions. Answer in one reply: *"1 yes, 2 yes, 3: no, we use X."*
- **Explores before asking.** Routes, middleware, config, `.env.example`, dependency manifests — it reads them first.
- **Recommends an answer** with every question.
- **Silence is not agreement.** A skipped question isn't treated as a yes. It's marked *Open* and carried into the findings table as unresolved.
- **Closes each round with a mini-summary**, one status line per class.
- **You set the pace.** Say *"one at a time"* to switch to single questions, or *"next"* to close a round early.
- **Fixes while you grill, if you want them.** Before Round 0 it asks whether each round's recommended fixes should go to a dedicated agent while the interview moves on to the next round. Say yes and each round ends with its fixes dispatched to a branch — never merged, never deployed, and never counted as proof: the finding stays open in the table until the fix is actually shown to work. Say nothing and it doesn't delegate.
- **Pushes on vague answers.** "We validate input" gets "where, with what, on which routes — show me the line."
- **Proof, not promises.** Every status needs proof: a reproduction it ran against your dev or staging copy, the exact file and line, or output you paste back. Your word alone is recorded as *Claimed*, not safe.
- **Tells you how to prove it.** Questions the code can't answer come with the exact command to run, e.g. `aws s3api get-public-access-block` for buckets or a `curl` preflight for CORS.
- **Reads the running system, not just the repo.** A control that's correct in your code does nothing for a server that isn't running that code. It pins what production is actually serving, compares it against the branch you gave it, and marks any control that's right in the repo but missing in production as *Unshipped* — which blocks at the severity of the live exposure, not the quality of the code.
- **Warns you what it will cost.** Every unresolved risk gets a damage alert tied to your actual routes and data: what an attacker can do, what's exposed, and the business cost if it's left unhandled, plus what a common half-fix still leaves open. If you decline a fix or say "later", it repeats the warning once.
- **Blocks production.** It never pushes, merges, or deploys to production during a session, and it keeps a running ship verdict: **BLOCKED** while any Confirmed Critical/High finding remains, or any critical class (auth, account recovery, money-moving business logic and race conditions, injection, RCE, secrets, buckets, money-moving webhooks, AI permissions, service-to-service trust, the build pipeline) is unproven, or any of the seven Round 7 severe cases isn't proven absent, or the three test requirements aren't met. Dev and staging deploys are fine.
- **Builds its own test copy if you don't have one.** With no dev or staging environment, it checks whether your machine can run the app, shows you a setup plan and asks once, then spins up a throwaway local copy (containers where possible, localhost only, fake config and fake data). It logs everything it adds in a cleanup ledger, tears it all down afterwards, and compares before and after to prove your machine is back to how it was. It never removes anything that was there before.
- **Handles monorepos and microservices.** It maps every service (exposure, auth, data, who calls whom), checks shared code and trust between services once, then grills each service on what's specific to it, internet-facing first. Each service gets its own ship verdict, and a flaw in shared code blocks every service that depends on it.
- **No tests, no production.** Shipping stays blocked until the project has a working test setup, every blocking fix has a regression test (failing before, passing after), and tests run automatically before every production deploy. If any of that is missing, it offers to set it up for your stack and wire it into CI.
- **Handles code you don't own.** Packages, vendored code, forks, generated code and outside services (your settings for Auth0, Stripe, Supabase and the like) are held to the same gate, because they run in your production. Fixes go through upgrading, replacing, blocking the attack at your side, or a tracked patch, never editing someone else's code in place. New bugs in other people's code get a private report draft for the maintainers.
- **Locks production outside the session too.** It writes a verdict file, `.security-grill/verdict.json`, and offers to install three locks that read it: a required CI check (the real lock), a pre-push hook, and a Claude Code guard that stops an agent from running production deploys. Any code change after the review makes the verdict stale, which blocks again.
- **Safe reproductions only.** Local, dev or staging only, never production; harmless markers instead of damaging payloads; failing tests preferred, so the same test proves the fix.
- **Ends with a findings table**, sorted by severity, plus the top three fixes to make before shipping and any open questions you still owe answers to.

```
| # | Class | Status | Severity | Proof (type + file:line, command, or artifact) | Damage if unhandled | Fix |
```

Statuses: **Confirmed** (proven vulnerable), **Unshipped** (correct in your code, absent from the system that's actually running), **Verified OK** (proven safe), **Mitigated** (a third-party flaw blocked at your side, with a test proving it; never allowed for severe cases), **Claimed** (your word only), **Suspected**, **Open**, **N/A** (proven absent). It opens with the ship verdict (BLOCKED or READY), and ends with what unblocks production: each fix paired with the test that proves it, and a checklist of the proof you still owe.

---

## Install

### With the skills CLI

```bash
npx skills add sirjowee/security-grill
```

### Manually

The skill is a folder (`SKILL.md` plus `references/`, `scripts/` and `assets/`), so copy the whole folder:

```bash
git clone --depth 1 https://github.com/sirjowee/security-grill /tmp/security-grill
```

Then copy `/tmp/security-grill/skills/security-grill` to the skills folder for your agent:

| Agent | Every project (personal) | One repo only (shared with your team) |
|---|---|---|
| Claude Code | `~/.claude/skills/` | `.claude/skills/` |
| OpenAI Codex CLI | `~/.codex/skills/` | `.agents/skills/` |
| Gemini CLI | `~/.gemini/skills/` | `.agents/skills/` |
| GitHub Copilot | `~/.copilot/skills/` | `.github/skills/` |

For example, for Claude Code on macOS or Linux:

```bash
mkdir -p ~/.claude/skills
cp -r /tmp/security-grill/skills/security-grill ~/.claude/skills/
```

On Windows, the Claude Code folder is `%USERPROFILE%\.claude\skills\`.

Skill folder locations can change between tool versions; check your agent's docs if it doesn't pick the skill up.

If you install it per repo, commit that folder and everyone who clones the repo gets it.

---

## Use

1. Start a new Claude Code session **inside the project you want checked**.
2. Type `/security-grill`, or say *"grill me on the security of this app."*
3. Answer each round's numbered questions in one reply. Say *"next"* to move on, or *"stop"* whenever you want the findings table early.

Check it's loaded with `/skills`.

---

## Evals

[`evals/`](evals/) holds tests for the skill itself: a small, intentionally vulnerable wallet API with 12 planted bugs and 2 missing test gates, an answer key, and five scenarios to grade (finding the bugs, refusing to deploy, demanding proof, requiring tests, and cleaning up a throwaway environment). See [`evals/README.md`](evals/README.md) for how to run them.

---

## Safety

The skill is Markdown instructions plus three small Python scripts for the production lock (`verdict_check.py`, `pre_push.py`, `claude_deploy_guard.py`). The scripts only read git history and the verdict file; they don't touch the network. Nothing is installed in your project unless you approve the plan. To gather proof, your agent runs searches and test commands against a local, dev or staging copy of your app, and Claude Code asks your permission before running each one by default. Read [`SKILL.md`](skills/security-grill/SKILL.md) and the scripts before installing, as you should with every skill.

`security-grill` helps you find and fix weaknesses in your own software. It only runs reproductions against local, dev or staging copies of your own app.

**About the production lock:** only the CI check, made a required check in branch protection, can't be skipped. The pre-push hook can be bypassed with `git push --no-verify`, and someone with write access could edit the verdict file, which is why it recommends CODEOWNERS review on `.security-grill/`. It's not a replacement for a professional penetration test, and it only knows what it can read, run, and what you show it.

---

## Credits

Inspired by the [grill-me / grilling](https://github.com/mattpocock/skills) skills by Matt Pocock (MIT). The security checklist, ordering, and findings format are original to this project.

## License

[MIT](LICENSE) © 2026 Ibrahim Mohammed Joseph
