# Round 5: Secrets and storage

Each class lists what to check, the proof that settles it, and a damage starter. The damage starter is a prompt, not the alert: rewrite it for this app's actual routes, data and users.

## Exposed API keys
**Critical-impact class.**
- **Check:** Any secrets in the repo, git history, client bundle, `NEXT_PUBLIC_` / `VITE_` variables, logs, or error messages? Are keys scoped and rotatable?
- **Proof:** A secret scan of the working tree and git history (e.g. `gitleaks detect`, or `git log -p` searched for key patterns); the built client bundle searched.
- **Damage:** Whoever finds the key uses it as the owner: provider bills, data pulled from the accounts, messages sent in the owner's name.
- **Bad fix:** Deleting the key from the code without rotating it, so it still works from git history.

## Public storage buckets
**Critical-impact class.**
- **Check:** Are S3, GCS, R2 or Supabase buckets private by default? Signed URLs with short expiry? Is listing disabled?
- **Proof:** The bucket policy or public-access setting from the provider (command output or screenshot); the signed-URL expiry in code.
- **Damage:** Every stored file (IDs, invoices, user uploads, backups) downloadable by anyone with the URL, and listable if listing is on.
- **Bad fix:** Unguessable file names on a bucket that's still public, or signed URLs that last for weeks.
