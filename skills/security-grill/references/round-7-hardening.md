# Round 7: Hardening

Runs after Round 6, on by default.

Each class lists what to check, the proof that settles it, and a damage starter. The damage starter is a prompt, not the alert: rewrite it for this app's actual routes, data and users.

## Severe cases: these block shipping completely

Some problems in this round are severe enough to block production on their own. **Each severe case blocks while it is Confirmed, and also while it is Open, Claimed or Suspected.** It stops blocking only when it is **Verified OK** or **N/A**, with proof. There is no exception, no "accept the risk", and no deferring to later. Rate every Confirmed severe case **Critical** in the findings table.

| ID | Severe case | Proven absent by |
|---|---|---|
| **S1** | Passwords stored in plain text, encrypted reversibly, or hashed with a fast or unsalted hash (MD5, SHA-1, plain SHA-256) | The hashing call (bcrypt, scrypt, argon2 or PBKDF2 with a proper work factor) and a stored hash from the dev database |
| **S2** | A dependency with a known, exploitable Critical vulnerability (or High with a public exploit) in code that runs in production | Dependency audit output run against the **committed lockfile**, with no such finding, or each hit shown unreachable or dev-only. Without a committed lockfile, production may install different versions than the audit saw, so S2 stays **Open** |
| **S3** | Debug mode, stack traces, dev tools or an admin panel exposed in production | The production config value, and the admin route's auth and exposure |
| **S4** | No rate limiting or lockout on login, password reset, sign-up or one-time-code endpoints | The limiter config per endpoint, and a dev test showing requests rejected after the limit |
| **S5** | Logins, sessions or personal data sent over plain HTTP; HTTPS not enforced in production | HTTPS redirect or HSTS config, and `Secure` cookies |
| **S6** | Passwords, tokens, API keys or full card numbers written to logs | The logging calls and redaction config, and a dev log line after a login showing nothing sensitive |
| **S7** | Auth or permission checks that fail open: an error, timeout or missing value grants access instead of denying it | The error paths in auth and permission code, and a dev test where the check errors and access is denied |

If I say "skip hardening", don't run the full round, but **don't skip S1 to S7.** Ask for or gather the proof for each severe case anyway, and keep each one as Open, which blocks, until it's proven. Tell me that skipping leaves production blocked.

Everything else in this round that isn't a severe case goes in the findings table with its damage note, and blocks only if it is Confirmed Critical or High under the usual rules.

## Weak password storage and encryption
- **Check:** How are passwords hashed, and with what work factor? Is sensitive data (personal data, tokens, payment details) encrypted at rest? Is HTTPS enforced everywhere? Any home-made crypto, hard-coded keys or IVs, or `Math.random()` used for tokens? Severe cases: **S1**, **S5**.
- **Proof:** The hashing and encryption calls; a stored hash from the dev database; the HTTPS and HSTS config; the token generator.
- **Damage:** One database leak becomes every user's password, reused on their email and bank accounts.
- **Bad fix:** Switching to SHA-256 with a salt, which is still fast enough to crack in bulk, or rehashing new passwords only and leaving old ones weak.

## Missing rate limiting
- **Check:** Are login, password reset, sign-up, one-time-code, and expensive endpoints (search, exports, AI calls) rate-limited? Is there lockout or backoff after failed logins? Is the limit keyed per account as well as per IP? Severe case: **S4**.
- **Proof:** The limiter config per endpoint; a dev test that sends requests past the limit and gets 429s.
- **Damage:** Password guessing at scale, brute-forced one-time codes, spam sign-ups, and runaway bills from expensive endpoints.
- **Bad fix:** Limiting per IP only, which rotating IPs defeat, or limiting the login form while the API endpoint behind it stays open.

## Security misconfiguration
- **Check:** Debug mode, verbose errors and dev tools off in production? Security headers set (HSTS, CSP, `X-Content-Type-Options`, `frame-ancestors` or `X-Frame-Options`)? Default credentials changed? Admin panels, API docs, `.git`, `.env`, metrics or health endpoints exposed? Severe case: **S3**.
- **Proof:** The production config values; response headers from a dev copy running in production mode; the route list for admin, docs and debug paths.
- **Damage:** Attackers get a map of the app from stack traces and docs, or walk into an admin panel.
- **Bad fix:** Turning debug off in one config file while an environment variable still switches it on in production.

## Outdated or vulnerable dependencies
- **Check:** Does the dependency audit (`npm audit`, `pip-audit`, `govulncheck`, `bundle audit`, etc.) show known vulnerabilities? Are lockfiles committed? Any abandoned packages, or base images far behind? Severe case: **S2**.
- **Proof:** The audit output, with each Critical or High hit marked reachable or not; the lockfile; the base image tags.
- **Damage:** A known, public exploit works against the app with no custom effort.
- **Bad fix:** Silencing audit warnings, or upgrading the top-level package while the vulnerable sub-dependency stays pinned.

## Build pipeline and supply chain
**Critical-impact class.**
- **Check:** Are third-party CI actions pinned to a full commit SHA, not a moving tag? Can pull requests from forks run workflows that see secrets (`pull_request_target`, self-hosted runners)? Who can change the CI and deploy config, and is that change reviewed? Are lockfiles committed and installs locked (`npm ci`, `--frozen-lockfile`)? Any packages with install scripts, typo-like names, or very new or single-maintainer packages in critical paths? Are production deploy credentials scoped to the deploy job only?
- **Proof:** The workflow files with action versions; the workflow triggers and secret usage; branch protection or CODEOWNERS on CI files; the install command; the dependency list checked for install scripts and look-alike names.
- **Damage:** One compromised action, package or fork pull request runs code with the deploy keys: it can ship anything to production or steal every secret in CI.
- **Bad fix:** Pinning to version tags (which can be moved), or protecting the main workflow while another workflow with the same secrets stays open to forks.

## Logging and alerting
- **Check:** Are logins, failed logins, permission and role changes, password resets and payments logged with who and when? Is anything sensitive logged? Does anyone get alerted on suspicious patterns? Severe case: **S6**.
- **Proof:** The logging calls for those events; the redaction config; a dev log sample; where alerts go.
- **Damage:** A breach goes unnoticed for months, and logs either leak secrets themselves or can't show what happened.
- **Bad fix:** Logging everything, including request bodies with passwords and tokens.

## Error handling
- **Check:** Do auth and permission checks deny access when something errors, times out or returns empty? Do error responses hide internal details (queries, paths, stack traces)? Are exceptions in background jobs and webhooks handled rather than silently skipping the security step? Severe case: **S7**.
- **Proof:** The error paths in auth and permission code; a dev test that forces the check to error; a sample error response.
- **Damage:** An attacker triggers the error on purpose and gets in, or reads internals from the error message.
- **Bad fix:** A catch-all that logs the error and carries on as if the check passed.
