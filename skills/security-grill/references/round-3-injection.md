# Round 3: Input and injection

Each class lists what to check, the proof that settles it, and a damage starter. The damage starter is a prompt, not the alert: rewrite it for this app's actual routes, data and users.

## No input validation
- **Check:** Is there a schema (zod, joi, pydantic, etc.) at every trust boundary? Types, lengths, ranges and enums enforced server-side?
- **Proof:** The schema for each route; the routes without one, listed.
- **Damage:** The entry point for most other classes, plus crashes and corrupted data.
- **Bad fix:** Validating in the frontend only.

## SQL injection
**Critical-impact class.**
- **Check:** Any string-built queries, raw SQL, ORM `raw()` / `$queryRawUnsafe`, dynamic `ORDER BY` or column names?
- **Proof:** The search for raw-query patterns, and each hit reviewed.
- **Damage:** The whole database read, altered or deleted, often including password hashes and payment data.
- **Bad fix:** Escaping quotes by hand or blocklisting keywords instead of parameterized queries.

## Cross-site scripting (XSS)
- **Check:** Any `dangerouslySetInnerHTML`, `v-html`, `innerHTML`, unescaped templates, or markdown rendered without sanitizing? Is there a Content-Security-Policy?
- **Proof:** The search and each hit; the CSP header from a dev response.
- **Damage:** Attacker script runs as the victim: stolen sessions, actions taken in their name, fake login forms on the real domain.
- **Bad fix:** Stripping `<script>` tags while event handlers and `javascript:` URLs still work.

## Remote code execution (RCE)
**Critical-impact class.**
- **Check:** Any `eval`, `exec`, `child_process` with user input, unsafe deserialization (pickle, YAML load), template injection, or dependencies with known RCE CVEs?
- **Proof:** The search; the output of the project's dependency audit (`npm audit`, `pip-audit`, etc.).
- **Damage:** Full control of the server: every secret, every database, and a foothold into the rest of the infrastructure.
- **Bad fix:** Filtering a few shell characters instead of removing the dynamic execution.

## No file upload validation
- **Check:** File type checked by content, not extension? Size limits? Files renamed and stored outside the web root? Served with safe `Content-Type` and `Content-Disposition`? SVG and HTML uploads blocked or sanitized?
- **Proof:** The upload handler lines; a dev upload of a renamed `.html` file being rejected.
- **Damage:** Malware hosted on the app's domain, stored XSS through SVG or HTML, storage bills from huge files, or code execution if uploads are served from the app.
- **Bad fix:** Checking the file extension or the client-sent MIME type.
