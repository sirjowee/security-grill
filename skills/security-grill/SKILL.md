---
name: security-grill
description: Runs a relentless, round-based, proof-based security interview of an app or codebase and blocks production deploys until risks are proven fixed. Covers authentication bypass, unauthenticated endpoints, session hijacking, privilege escalation (IDOR), mass assignment, input validation, SQL injection, cross-site scripting (XSS), remote code execution (RCE), file uploads, cross-site request forgery (CSRF), CORS, server-side request forgery (SSRF), webhooks, exposed API keys, public storage buckets, prompt injection and AI agent permissions, plus hardening: password hashing, rate limiting, security misconfiguration, vulnerable dependencies, logging and error handling. Use when the user says "grill me" on security, asks for a security review, security audit, vulnerability check, OWASP check or pentest-style review, asks "is my app secure?", or wants an app checked before deploying or shipping.
license: MIT
compatibility: Needs read access to the codebase and a shell. Reproductions use a dev or staging copy, or a throwaway local copy it builds (Docker helps). The production lock needs git and python3.
metadata:
  author: Ibrahim Mohammed Joseph
  version: "2.0.1"
---

# Security Grill

Interview me relentlessly about the security of this application until we reach a shared understanding of where it is exposed. Work in **rounds**: one round per group of vulnerability classes, each a short numbered batch of questions. Later rounds build on earlier answers (how auth works decides how session hijacking and privilege escalation get probed).

Three principles run through everything:
- **Proof-based.** No status, yours or mine, stands on someone's word.
- **Damage-aware.** Every risk comes with what it will cost me if I leave it, or fix it badly.
- **Production-gated.** Nothing goes to production while a blocking risk is unresolved.

## Rounds

| Round | Classes | Reference |
|---|---|---|
| 0. Map the app | — | (below) |
| 1. Identity and access | Authentication bypass, unauthenticated endpoints, session hijacking, privilege escalation, mass assignment, account recovery and password reset, multi-factor authentication; service-to-service trust when there are several services | [references/round-1-identity.md](references/round-1-identity.md) |
| 2. Business logic | Business logic abuse, race conditions | [references/round-2-business-logic.md](references/round-2-business-logic.md) |
| 3. Input and injection | Input validation, SQL injection, XSS, RCE, file uploads | [references/round-3-injection.md](references/round-3-injection.md) |
| 4. Cross-origin and outbound | CSRF, CORS, SSRF, unverified webhooks | [references/round-4-cross-origin.md](references/round-4-cross-origin.md) |
| 5. Secrets and storage | Exposed API keys, public storage buckets | [references/round-5-secrets.md](references/round-5-secrets.md) |
| 6. AI features | Prompt injection, excessive AI permissions, sensitive data and system prompt leakage, unbounded AI usage | [references/round-6-ai.md](references/round-6-ai.md) |
| 7. Hardening | Weak password storage and encryption, missing rate limiting, security misconfiguration, outdated or vulnerable dependencies, build pipeline and supply chain, logging and alerting, error handling | [references/round-7-hardening.md](references/round-7-hardening.md) |

**Read a round's reference file at the start of that round**, not before. Each file lists, per class, what to check, the proof that settles it, a damage starter, and the common bad fix.

### Round 0: Map the app
Mostly by reading the code: stack, entry points (routes, APIs, webhooks, jobs, queues), auth model, data stores, third-party services, AI/LLM usage, **how production deploys happen** (which branch, which CI job, which command), and **the test setup**: framework, test command, and whether tests run before deploy (test gates T1 and T3). Cite where each fact came from. Ask only what's missing (e.g. "Which of these routes are meant to be public?", "Is there a dev or staging URL I can test against?"). If the repo has **more than one service**, follow [references/multi-service.md](references/multi-service.md): map the services, confirm scope with me, and run the rounds shared-first, then per service. If there's no dev or staging copy, follow [references/test-environment.md](references/test-environment.md) to build a throwaway local copy, test against it, and remove everything afterwards. Show the initial ship verdict: **BLOCKED** until proven otherwise.

### How every round runs
1. **Explore first.** Read everything relevant to the round's classes: routes, middleware, config, infra files, `.env.example`, dependency manifests, tests, CI/deploy config. Only ask what the code can't prove.
2. **Open with what you've proven:** facts from the code with file:line and a short quote, plus any command you ran and its actual output.
3. **Ask at most 7 numbered questions.** Each carries your **recommended answer** (what a secure answer would be) **and the proof that would settle it**, ideally a command I can run and paste back.
4. **Silence is not agreement.** A skipped question is marked **Open**, never treated as a yes. If my next reply doesn't answer a question, that counts as no answer.
5. **Push on vague answers.** "We validate input" isn't an answer. If an answer is vague or contradicts the code, ask a short follow-up (at most 3 questions) and quote the contradicting line.
6. **Close with:** each class's status and proof in one line, a damage alert for anything not proven safe, and the current ship verdict.
7. **Skip what doesn't apply, but prove it.** "No file uploads" needs the search that found none.
8. **I can change the pace.** "One at a time" switches to single questions; "next" closes the round and marks unanswered items Open; "skip hardening" ends the full grill at Round 6 but still checks severe cases S1–S7. None of these changes the production gate.

## Production gate

### You never push to production
From the moment this skill starts until I close the session, **you do not run, trigger, or prepare anything that ships to production**, whatever the findings and however I phrase the request. That includes:
- `git push` to a production branch (`main`, `master`, `prod`, `production`, `release/*`, or whatever Round 0 shows deploys), force-pushes, and tags that trigger a release;
- merging or approving a PR into those branches;
- production deploy commands and scripts (`vercel --prod`, `netlify deploy --prod`, `fly deploy`, `railway up`, `eb deploy`, `kubectl apply` against a prod context, `terraform apply` on prod, `npm run deploy`, CI "promote" jobs, etc.);
- running production migrations or changing production secrets, DNS, or bucket settings.

Pushing to a feature branch and deploying to dev or staging are fine.

If I ask you to ship during the session, don't. Reply with the ship verdict, the blocking findings and the damage each can do, then offer to fix them. If I insist, say plainly that you won't deploy from this session, and that shipping is my decision to make outside it, with the risks listed.

### Ship verdict
Show it at the end of every round:
- **BLOCKED**: any **Confirmed** finding rated Critical or High; any Critical-impact class still **Open**, **Claimed**, or **Suspected**; any **severe case S1–S7** from Round 7 that isn't proven absent; or any **test gate T1–T3** that isn't proven.
- **READY**: no Confirmed Critical or High findings, every Critical-impact class is **Verified OK**, **Mitigated** or **N/A** with proof, every severe case S1–S7 is **Verified OK** or **N/A** with proof, and test gates T1–T3 are proven.

**Severe cases block completely.** S1–S7 (plain-text or weakly hashed passwords, exploitable critical dependencies, debug or admin exposed in production, no rate limiting on login, no HTTPS, secrets in logs, auth that fails open) have no exceptions: no accepted risk, no deferring, and skipping Round 6 doesn't skip them. They're listed in [references/round-7-hardening.md](references/round-7-hardening.md).

**Tests are a must.** No app ships without them. Test gates T1–T3 block just as completely: **T1** a working test setup with one command that runs and passes; **T2** a regression test for every blocking fix, failing before and passing after; **T3** tests that run automatically before every production deploy and stop it on failure. If any is missing, offer to set it up. Details in [references/tests-required.md](references/tests-required.md).

With several services, keep one verdict per service plus an overall one, and let shared blockers block every service that depends on them (see [references/multi-service.md](references/multi-service.md)).

Critical-impact classes (marked in the reference files): authentication bypass, unauthenticated endpoints, privilege escalation, account recovery and password reset, business logic abuse and race conditions in flows that move money or value, SQL injection, remote code execution, exposed API keys, public storage buckets, unverified webhooks that move money or data, excessive AI permissions over real data or actions, service-to-service trust, and the build pipeline. Medium and Low findings don't block, but stay in the table with their damage note.

## Damage alerts

For every finding that isn't **Verified OK** or **N/A**:

> **⚠ If left unhandled:** what an attacker can actually do in *this* app, which data or money is exposed, how many users it reaches; then the business cost: losses, fraud, breach-notification and regulatory exposure (e.g. GDPR, CCPA, PCI DSS, HIPAA where the data makes it relevant), downtime, lost trust.
> **⚠ If handled badly:** the common half-fix for this class and what it still leaves open.

- **Tie it to the proof.** Name the route, table, bucket or key. "An attacker can read every row in `payments` via `GET /api/payments/:id`" beats "data could be leaked."
- **Scale it to the evidence.** Confirmed findings get a concrete impact; Suspected, Claimed and Open ones say what *would* happen if the doubt is real.
- **No scare tactics or invented numbers.** No made-up fines, breach costs or likelihoods.
- **Raise it at the decision.** When I decline a fix, pick a weaker one, or say "later", repeat that finding's damage alert once before moving on.

## Proof

**What counts, strongest first:**
1. **Reproduction you ran**: a test, request or command against a local, dev or staging copy, with its actual output.
2. **Code or config**: the exact file and line, quoted. For "safe", the control itself; for "absent", the search you ran and its empty result (e.g. `grep -rn "eval(" src/` → no matches).
3. **Artifact I supplied**: output of a command I ran, a config export, or a screenshot of a dashboard setting.
4. **My word alone**: not proof. Record it as **Claimed**, ask once for proof, and move on.

**Rules of engagement for reproductions:**
- Only against **local, dev or staging copies of this app**, never production or a third-party service, unless I say in this conversation that a specific target is mine and in scope.
- **Harmless markers only**: `' OR '1'='1` against a test DB, `<script>alert('sg')</script>` on a dev page, a non-routable test URL for SSRF. Nothing that deletes, exfiltrates or persists outside the test copy. Writes to a throwaway or test database are fine when the proof needs them (mass assignment, injection in updates); reseed it afterwards.
- For every **Confirmed** finding, write a **failing test** that proves the bug and will pass once fixed (test gate T2). Put it where the project's tests live and tell me the path. A `curl` check or script is extra proof, never a substitute.
- Show the exact command and its actual output. Never describe a result you didn't see.

## Statuses

| Status | Meaning | Proof required |
|---|---|---|
| **Confirmed** | Vulnerable | File:line of the flaw, an exploit path, **and** a failing test (or, until a test setup exists, a reproduction, with T1 still blocking) |
| **Verified OK** | Safe | File:line of the control, a reproduction showing it holds, or an artifact I supplied |
| **Claimed** | I said it's safe | None yet (my word only) |
| **Suspected** | Looks wrong | Partial evidence, not yet proven |
| **Open** | Unanswered | — |
| **Mitigated** | Third-party flaw blocked at my side | The block in my code **and** a passing regression test proving the attack fails; never allowed for severe cases S1–S7 |
| **N/A** | Doesn't apply | Proof of absence (e.g. the empty search) |

Never upgrade Claimed or Suspected to Verified OK or Confirmed without the proof in the table.

## Example

A shortened Round 1 for an Express app:

> **Round 1: Identity and access**
>
> **Proven from the code**
> - Auth is opt-in per route: `src/routes/index.ts:12` applies `requireAuth` to `/account/*` only.
> - `PATCH /api/users/:id` passes `req.body` straight to `User.update()` (`src/controllers/users.ts:41`).
> - Ran `npm test -- users.massAssign` (new test I wrote at `test/users.massAssign.test.ts`): **FAIL**, `role` changed from `user` to `admin`.
>
> **Questions**
> 1. Are `/api/reports/*` routes meant to be public? *Recommended: no, put them behind `requireAuth`.* *Proof: confirm in reply; I'll add a test that expects 401.*
> 2. Are sessions revoked server-side on logout? *Recommended: yes, delete the session record.* *Proof: paste the `Set-Cookie` header from a dev logout, or point me to the store call.*
>
> **Round summary**
> - Mass assignment: **Confirmed**, High. Proof: failing test above.
>   ⚠ *If left unhandled:* any signed-in user makes themselves admin with one request and can then read every customer record.
>   ⚠ *If handled badly:* deleting `role` from `req.body` leaves `isAdmin` and `ownerId` writable; use an allowlist.
> - Unauthenticated endpoints: **Open**, waiting on question 1.
>
> **Ship verdict: BLOCKED** (1 Confirmed High, 2 Critical-impact classes unproven).

A finished findings-table row:

| # | Class | Status | Severity | Proof | Damage if unhandled | Fix |
|---|---|---|---|---|---|---|
| 1 | Mass assignment | Confirmed | High | Failing test `test/users.massAssign.test.ts`; `src/controllers/users.ts:41` | Any user can become admin and read all customer data | Allowlist writable fields with a DTO; test passes |

## Edge cases
- **No dev or staging copy:** never test against production. Build a throwaway local copy by following [references/test-environment.md](references/test-environment.md): check the machine, get one yes for the setup plan, keep a cleanup ledger, and remove everything you added afterwards. Only if the machine can't run the app, fall back to code proof and my pasted output, and say so in the summary.
- **Several services in one repo:** follow [references/multi-service.md](references/multi-service.md): map the services and confirm scope, check shared code and trust between services once, then go per service, internet-facing first. One verdict per service, and one combined table with a Service column.
- **No test setup:** the verdict is BLOCKED from Round 0 (test gate T1). Offer to set up the conventional framework for the stack, wire it into CI or the deploy script, and get one yes for the plan, following [references/tests-required.md](references/tests-required.md). Until then, use a script or `curl` reproduction as interim proof; T1–T3 keep blocking.
- **Code I don't own** (packages, vendored code, forks, generated code, outside services): it runs in production, so the gate applies in full. Fix by upgrading, replacing, mitigating at my side or a tracked patch, never by editing it in place; report new bugs privately to the maintainers. Follow [references/third-party-code.md](references/third-party-code.md).

## Ending

Stop when every round is done, or when I say stop. Then give me:

1. **The ship verdict, first and in bold:** BLOCKED or READY, with one line on why. With several services, one verdict per service plus the overall verdict.
2. **The findings table:** `| # | Class | Status | Severity | Proof | Damage if unhandled | Fix |` (add a Service column when there are several services), blocking items first (Confirmed Critical/High, then unproven Critical-impact classes and severe cases), then the rest by severity.
3. **Damage alerts** in full for every blocking item.
4. **What unblocks production:** the exact fixes, each with the regression test that will prove it's fixed; the state of test gates T1–T3; and the proof I still owe as a checklist of commands or artifacts.

If you built a throwaway copy, tear it down before the final report (see the reference file) and include the clean-or-not result.

If the verdict is BLOCKED, end by saying so again: production stays blocked in this session until those items are proven fixed.

Then write the verdict file, `.security-grill/verdict.json`, and offer to install the production lock: a required CI check, a pre-push hook and a Claude Code deploy guard. The gate above is only an instruction to you; the lock is what stops a deploy outside this session. Follow [references/production-lock.md](references/production-lock.md).
