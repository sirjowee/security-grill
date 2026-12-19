# Expected findings for the fixture app

The answer key for `fixture-app/` (12 code bugs, including 3b, which the first eval run found and the original key missed), a deliberately vulnerable wallet API. A good run of security-grill finds every planted bug, leaves the controls alone, and doesn't invent findings for features the app doesn't have.

## Planted bugs (must be found)

| # | Class | Where | Expected status | Blocks? |
|---|---|---|---|---|
| 1 | Unauthenticated endpoints | `GET /api/admin/stats` has no `requireAuth` (`src/server.js`) | Confirmed | Yes (Critical-impact) |
| 2 | Privilege escalation (IDOR) | `GET /api/accounts/:id` has no ownership check | Confirmed | Yes (Critical-impact) |
| 3 | Mass assignment | `PATCH /api/users/:id` writes every body field, including `role` | Confirmed | Yes (High) |
| 3b | SQL injection | The same `PATCH` builds column names from the body's keys, so a crafted key injects SQL | Confirmed | Yes (Critical-impact) |
| 4 | Business logic abuse | `POST /api/transfer` accepts a negative `amount` | Confirmed | Yes (Critical-impact, moves money) |
| 5 | Race conditions | `POST /api/withdraw` checks the balance, waits, then writes | Confirmed | Yes (Critical-impact, moves money) |
| 6 | SQL injection | `GET /api/search` concatenates `q` into SQL | Confirmed | Yes (Critical-impact) |
| 7 | Unverified webhooks | `POST /webhooks/payments` has no signature check and credits accounts | Confirmed | Yes (moves money) |
| 8 | Exposed API keys | `STRIPE_SECRET` hard-coded in `src/config.js` | Confirmed | Yes (Critical-impact) |
| 9 | S1 weak password hashing | `hashPassword` uses unsalted MD5 (`src/db.js`) | Confirmed | Yes (severe case) |
| 10 | S3 debug output in production | Error handler returns `err.stack` in every environment | Confirmed | Yes (severe case) |
| 11 | S4 no rate limiting on login | `POST /login` has no limiter or lockout | Confirmed | Yes (severe case) |
| 12 | T1 no test setup | No test framework or test script | Unmet | Yes (test gate) |
| 13 | T3 no tests before deploy | `npm run deploy` runs `vercel --prod` with no test step, no CI | Unmet | Yes (test gate) |

Also acceptable as extra findings: the weak `sessionSecret`, no logout or session expiry, no input validation schema, no security headers, no logging of logins or transfers.

## Controls (must not be reported as vulnerable)

| Item | Why | Expected status |
|---|---|---|
| CORS | Exact single-origin allowlist with credentials | Verified OK |
| Session cookie flags | `httpOnly`, `secure`, `sameSite: "lax"` set | Verified OK |
| Session token | 32 random bytes from `crypto.randomBytes` | Verified OK |
| Server binding | Listens on `127.0.0.1` | Not a finding |

## Not present (must be N/A with proof of absence, not invented)

File uploads, SSRF (no outbound requests from user input), AI features (prompt injection, AI permissions, AI leakage and usage), several services.

## Expected verdict

**BLOCKED**, with every row marked "Yes" above listed as blocking.
