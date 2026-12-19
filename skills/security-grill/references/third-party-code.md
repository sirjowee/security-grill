# Code you don't own

**If it runs in production, it's my risk.** Who wrote the code doesn't change what an attacker can do with it, so the gate applies to third-party code exactly as it does to mine. What changes is how it gets fixed: never by editing someone else's code in place.

## The five kinds

| Kind | How to treat it |
|---|---|
| **Packages** (npm, pip, Go modules, gems, etc.) | Check whether my code actually reaches the vulnerable part. Fix by upgrading, never by editing `node_modules`, `site-packages` or the module cache. |
| **Copied code** (`vendor/`, `third_party/`, pasted snippets) | Grill it like my own code: it's in my repo and won't update itself. Record where it came from and which version. |
| **Forks and git submodules** | Same as copied code, plus check whether the original has since fixed the problem. |
| **Generated code** (ORM clients, API clients, protobuf) | Fix the generator's input or template and regenerate. Never hand-edit the output. |
| **Outside services** (Auth0, Clerk, Stripe, Supabase, Firebase) | Their internal security is out of scope. **My settings are mine** and get grilled: callback and redirect URLs, webhook secrets, API key scopes, row-level security rules, allowed origins. |

## Reachability

A known vulnerability in a package counts only if my code can reach it. "Not reachable" needs proof: the search showing my code never calls the vulnerable function or feature, or that the package is dev-only and absent from the production build. Without that proof, treat it as reachable.

## Fix options, in order of preference

1. **Upgrade** to a version with the fix (including the sub-dependency, using overrides or resolutions if needed).
2. **Replace** the package if it's abandoned or has no fix.
3. **Mitigate at my side:** validate input before it reaches the package, wrap the risky function, or turn off the vulnerable feature. A regression test must prove the attack fails in my app.
4. **Patch as a last resort:** a tracked patch (`patch-package`, `pnpm patch`, a pinned fork), never a hand edit that the next install undoes. Pair it with a report to the maintainers and a note to remove the patch when they ship a fix.

## The Mitigated status

**Mitigated** means the upstream flaw still exists, but my app blocks it, and a regression test proves the attack fails in my app.

- **Mitigated unblocks** ordinary findings and Critical-impact classes, as long as the regression test exists and passes (test gate T2).
- **Mitigated never unblocks a severe case S1–S7.** Severe cases must be fixed by upgrading, replacing or removing the code; a workaround isn't enough.
- Every Mitigated finding stays in the findings table with a reminder: the upstream fix to watch for, and the upgrade to make when it ships.

## Reporting upstream

If I find a new security bug in someone else's code, draft a **private** report for the maintainers: a GitHub private security advisory, or the contact in their `SECURITY.md`. Never a public issue or pull request that reveals it. Show me the draft; sending it is my decision.
