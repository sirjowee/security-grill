# Round 1: Identity and access

Run this round first. How the app proves who a user is shapes every later round.

Each class lists what to check, the proof that settles it, and a damage starter. The damage starter is a prompt, not the alert: rewrite it for this app's actual routes, data and users.

## Authentication bypass
**Critical-impact class.**
- **Check:** How does a request prove who it is? Any route, method (HEAD/OPTIONS), or debug path that skips the auth middleware? Default credentials, magic tokens, JWT `alg: none` or unverified signatures?
- **Proof:** The middleware registration and the routes it covers; an unauthenticated request to a protected dev route returning 401.
- **Damage:** Anyone becomes any user, including admins.
- **Bad fix:** Blocking the one route that was found while the middleware stays opt-in.

## Unauthenticated endpoints
**Critical-impact class.**
- **Check:** Which routes are public on purpose? Is auth applied by default (deny-by-default) or opt-in per route?
- **Proof:** The full route list with each route's auth status.
- **Damage:** Internal data and actions open to the internet, often found by scanners within days.
- **Bad fix:** Hiding the route or obscuring its URL instead of requiring auth.

## Session hijacking
- **Check:** Cookie flags (`HttpOnly`, `Secure`, `SameSite`)? Session rotated on login and privilege change? Expiry and server-side revocation? Tokens ever in URLs or logs?
- **Proof:** A real `Set-Cookie` header from a dev login; the code that rotates and revokes sessions.
- **Damage:** A stolen token lets someone act as the user for as long as it lives, with no way to cut them off.
- **Bad fix:** Adding `HttpOnly` but leaving tokens in URLs or logs, or no server-side revocation.

## Privilege escalation
**Critical-impact class.**
- **Check:** Where are role and ownership checks done: server or client? Can a user reach another user's object by changing an ID (IDOR)? Can a user change their own role?
- **Proof:** The ownership-check line; a dev request as user A for user B's object returning 403 or 404.
- **Damage:** Any user reads or edits every other user's records, or makes themselves admin.
- **Bad fix:** Hiding buttons in the UI, or switching to UUIDs without an ownership check.

## Mass assignment
- **Check:** Do create and update handlers bind the raw request body to models? Is there an allowlist of writable fields? Can `role`, `isAdmin`, `ownerId` or `balance` be set from the request?
- **Proof:** The allowlist or DTO; a dev request setting `role` that's ignored.
- **Damage:** Users grant themselves roles, credit, or ownership of others' data in one request.
- **Bad fix:** A denylist of a few fields, which misses the next field added to the model.

## Account recovery and password reset
**Critical-impact class.**
- **Check:** Are reset tokens random, single-use, short-lived, and invalidated when a new one is issued or the password changes? Is the reset link built from a trusted base URL rather than the request's `Host` header? Do login, sign-up and reset responses reveal whether an email has an account (enumeration)? Can email or phone be changed without re-authenticating? Are existing sessions ended after a password reset?
- **Proof:** The token generation and validation code; a dev test reusing a token and using an expired one, both rejected; identical responses for known and unknown emails; the session invalidation on reset.
- **Damage:** Account takeover without the password: an attacker resets the password or changes the email, then owns the account and everything in it.
- **Bad fix:** Expiring tokens while still letting one token be used many times, or hiding enumeration on login while the reset form still reveals it.

## Multi-factor authentication
- **Check:** Is MFA available for users, and required for admins and anyone who can move money or change permissions? Can the MFA step be skipped by calling the next endpoint directly? Are one-time codes rate-limited and single-use? Are recovery codes stored hashed? Does resetting MFA require strong re-verification?
- **Proof:** The MFA enforcement middleware and which roles it covers; a dev request to a post-MFA route with only a password session, rejected; the code rate limit and recovery-code storage.
- **Damage:** One phished or reused password becomes full admin access.
- **Bad fix:** MFA that's offered but optional for admins, or enforced in the login UI while the API accepts the half-authenticated session.

## Service-to-service trust
**Critical-impact class. Only when the repo has more than one service** (see `references/multi-service.md`). Check it in the shared pass.
- **Check:** Do internal services trust identity headers (`X-User-Id`, `X-Role`, `X-Tenant`) set by the gateway? Can those services be reached without going through the gateway (open ports, public load balancers, other services, a compromised container)? Do services prove who they are to each other (signed service tokens, mTLS)? Are queue and event messages validated, or trusted because they're "internal"? Does each service have its own database credentials, or can one service read another's data?
- **Proof:** The code where downstream services read identity headers and whether they verify them; network or compose config showing which ports are exposed; a dev request sent straight to an internal service with a forged `X-User-Id` being rejected; the service-auth or mTLS config.
- **Damage:** One reachable internal service, or one compromised container, lets an attacker act as any user across the whole system, or move from a low-value service into the one holding payments or personal data.
- **Bad fix:** Relying on "it's only on the internal network" while a port is exposed or any other service can call it, or checking a shared static secret that's in every service's config.
