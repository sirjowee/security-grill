# Round 4: Cross-origin and outbound

Each class lists what to check, the proof that settles it, and a damage starter. The damage starter is a prompt, not the alert: rewrite it for this app's actual routes, data and users.

## Cross-site request forgery (CSRF)
- **Check:** Are cookie-authenticated, state-changing routes protected by CSRF tokens or `SameSite`? Any GET routes that change state?
- **Proof:** The CSRF middleware or cookie flag; the list of state-changing GET routes (ideally empty).
- **Damage:** A link or page the user visits makes changes in their account: email changes, transfers, deletions.
- **Bad fix:** Checking only the `Referer` header, or protecting POST while leaving state-changing GETs.

## Misconfigured CORS
- **Check:** Is `Origin` reflected back? Is `*` combined with credentials? Is the allowlist exact or a loose regex?
- **Proof:** The CORS config line; a preflight from `https://evil.example` against dev not being allowed.
- **Damage:** Any website can read logged-in users' API responses.
- **Bad fix:** A regex like `/yourapp\.com/` that also matches `yourapp.com.evil.example`.

## Server-side request forgery (SSRF)
- **Check:** Does the server fetch any URL a user supplies (webhooks, image previews, imports)? Are internal IPs, metadata endpoints (169.254.169.254) and redirects blocked?
- **Proof:** The fetch call sites and the guard; a dev request with an internal address being refused.
- **Damage:** The server fetches internal services and cloud metadata for the attacker, which can hand over cloud credentials.
- **Bad fix:** Blocking `localhost` and `127.0.0.1` while redirects, DNS rebinding and other internal ranges still work.

## Unverified webhooks
**Critical-impact class when the webhook moves money or data.**
- **Check:** Is every inbound webhook's signature verified with a constant-time compare, against the raw body? Replay protection via timestamp or idempotency key?
- **Proof:** The verification line for each webhook; an unsigned dev request being rejected.
- **Damage:** Forged "payment succeeded" or "order shipped" events: free goods, fake credits, corrupted records.
- **Bad fix:** Verifying against the parsed JSON instead of the raw body, or no replay protection.
