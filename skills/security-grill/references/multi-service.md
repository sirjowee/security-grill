# Several services in one repo

Use this when Round 0 finds more than one deployable service: a monorepo, microservices, an API plus workers, a gateway in front of internal services, or serverless functions.

## Step 1: Find the services

Look for:
- workspace configs: `pnpm-workspace.yaml`, `package.json` `workspaces`, `nx.json`, `turbo.json`, `lerna.json`, Cargo or Go workspaces;
- more than one `package.json`, `go.mod`, `pyproject.toml`, `pom.xml`, `Gemfile` or `Dockerfile`;
- services in `docker-compose.yml`, Kubernetes manifests, Helm charts, `serverless.yml`, Terraform, or CI deploy jobs;
- folders such as `apps/`, `services/`, `packages/`, `functions/`, `workers/`.

Shared libraries (`packages/auth`, `libs/common`) aren't services, but record them: they're checked once in Step 3.

## Step 2: Draw the service map

For each service, record and cite where each fact came from:

| Service | Stack | Exposure | Auth | Data it touches | Calls / receives from | Deploys via |
|---|---|---|---|---|---|---|
| `api-gateway` | Node, Express | Internet | JWT check | — | → `orders`, `users` | `deploy-gateway` CI job |
| `orders` | Go | Internal | Trusts `X-User-Id` | Payments (money) | ← gateway; → queue `order.created` | `deploy-orders` |

- **Exposure:** Internet, Internal, or Unknown. Treat Unknown as Internet until proven otherwise.
- **Data it touches:** flag money, personal data, credentials and files.
- **Deploys via:** how this service reaches production, so the gate can name it.

Show the map, then ask me to confirm it and to say which services are **in scope**. Out-of-scope services stay on the map, marked out of scope, so their links to in-scope services are still checked.

## Step 3: Run the rounds shared first, then per service

**Shared pass, once:** before the per-service passes, run each round's checks on what all services share:
- shared libraries (auth, validation, database access, HTTP clients);
- the gateway or edge (auth, CORS, rate limits, routing);
- infrastructure and config: secrets management, storage buckets, CI/CD, container base images.

A flaw found here is **one finding** that lists every service it affects, not one finding per service.

**Per-service pass:** then run the rounds for each in-scope service, asking only about what's specific to it: its own routes, queries, uploads, webhooks and AI features. If a service only uses the shared code for a class, mark the class with "covered by shared finding #N" or "Verified OK via shared control #N" and move on.

**Order:** internet-facing services first, then internal services that touch money or personal data, then the rest.

**Pace:** state which service you're on at the top of every round (e.g. "Round 3: Input and injection — `orders`"). Each round still asks at most 7 questions.

## Step 4: Check trust between services

Run this in Round 1's shared pass. Use the "Service-to-service trust" class in `references/round-1-identity.md`. It is a Critical-impact class.

## Step 5: The gate with several services

- **One verdict per service**, plus an **overall** verdict. A service is BLOCKED or READY by the usual rules, applied to its own findings.
- **Shared blockers spread.** A blocking finding in shared code, the gateway, shared infrastructure, or trust between services blocks **every service that depends on it**, even if that service's own findings are clean.
- **Overall verdict:** READY only if every in-scope service is READY.
- The no-production rule covers every service: you never deploy any of them to production during the session, including READY ones. READY means *I* may ship it, outside this session.

At the end of each round, show the verdicts as a short list:

> **Ship verdicts:** `api-gateway` BLOCKED (shared #2) · `orders` BLOCKED (#5, #2) · `users` READY · **Overall: BLOCKED**

## Step 6: Findings table

Add a **Service** column. A shared finding lists the affected services (e.g. "shared: `orders`, `users`"):

| # | Service | Class | Status | Severity | Proof | Damage if unhandled | Fix |
|---|---|---|---|---|---|---|---|

Sort blocking items first, shared blockers before per-service ones, since one fix unblocks several services.

## Step 7: Test copies

Build only what the current check needs: the service under test plus its real dependencies (its database, cache or queue). Replace other services with stubs where possible, and say which ones you stubbed. Run the setup plan, cleanup ledger and teardown from `references/test-environment.md` as usual; one ledger covers every service.
