# Throwaway test environment

Use this when there's no dev or staging copy to test against. Build a local copy of the app, run the reproductions against it, then remove everything you added so the machine is back to how it was.

The rule that matters most: **you remove only what you added.** Anything that was there before you started stays, even if you used it.

## Step 1: Check what the machine can do

Before planning anything, check and report:
- **Runtimes and tools** the app needs and which versions are present: e.g. `node --version`, `python3 --version`, `go version`, `docker --version`, `docker compose version`, package managers.
- **Services** the app needs (database, cache, queue) and whether they're already running or can run in containers.
- **Resources:** free disk (`df -h .`), memory, and whether the ports the app needs are free.
- **What the app expects:** read `README`, `docker-compose.yml`, `Dockerfile`, `package.json` scripts, `Makefile`, `.env.example`, and migration and seed files.

If the machine can't run it (no container runtime and no way to install the runtime without admin rights, too little disk or memory, or a dependency on a service that can't be run locally), stop here. Fall back to code and pasted proof, and say so in the round summary.

If the repo has several services, build only the service under test plus its real dependencies and stub the rest, as described in `references/multi-service.md`.

## Step 2: Take a "before" snapshot

Record the state you'll restore to, and save it to the ledger (Step 4) before installing anything:
- `git status --porcelain` and the current branch and commit;
- containers, images, volumes and networks (`docker ps -a`, `docker images`, `docker volume ls`, `docker network ls`) if Docker is present;
- globally installed packages for any package manager you might use (e.g. `npm ls -g --depth=0`, `pip list`);
- listening ports;
- whether files you'll create already exist (`.env`, test files, `node_modules`, virtualenvs, build output).

## Step 3: Show the setup plan and get one yes

Present the plan in one message:
- what you'll pull or install, from where, and roughly how big;
- what you'll start (containers, processes) and on which ports;
- which files you'll create or change in the repo;
- the fake config you'll use (see Step 5);
- how you'll remove it all afterwards.

Wait for one yes, then do the whole plan without asking again. If something new comes up that the plan didn't cover (an extra download, a system-wide install), ask again just for that.

## Step 4: Keep a cleanup ledger

Create a ledger **outside the repo**, at `${TMPDIR:-/tmp}/security-grill-<repo-name>-<date>/ledger.md`, and tell the user its path. Write each item to it **before** you add it, so an interrupted session can still be cleaned up:
- every package, image, container, volume, network, process (with its PID) and port;
- every file and folder created, and every file changed (with a backup copy in the ledger folder);
- every git branch or stash you create.

## Step 5: Build the copy safely

- **Prefer isolation.** Use containers and the project's own `docker-compose.yml` if it has one. Name everything with a `sg-` prefix and label containers `security-grill=1` so they're easy to find and remove. Otherwise use project-local installs (`npm ci` in the repo, a virtualenv inside the ledger folder) rather than global ones.
- **No admin installs** (`sudo`, system package managers) without asking separately, even after the plan was approved.
- **Bind to localhost only** (`127.0.0.1`), never `0.0.0.0`, so the vulnerable copy isn't reachable from the network.
- **Fake config only.** Give the app dummy values the way it actually reads config: a `.env` from `.env.example` if it loads one, otherwise environment variables on the command. Never copy real secrets, never point at a production database, and never call real third-party services that move money or send messages. Use the provider's test mode or a local stub, or skip that check and mark it **Claimed** or **Open**.
- **Fake data only.** Seed at least two test users (user A and user B) and an admin, so access-control tests can run. Never import a production data dump.
- **Pin to the current commit.** Test the code as it is; don't pull new commits.

## Step 6: Run the checks

Run the round's reproductions against the local copy, following the rules of engagement in SKILL.md. A copy you built this way counts as a local environment for proof. Record each command and its actual output.

## Step 7: Tear down and prove it's clean

Do this at the end of the session, or when the user says "stop", or before switching to a different repo, even if checks failed halfway. Work through the ledger in reverse:
1. Stop the processes and containers you started; remove your containers, volumes and networks.
2. Remove images you pulled, unless they were in the "before" snapshot.
3. Uninstall packages you installed, and delete virtualenvs, `node_modules` and build output that didn't exist before.
4. Delete files you created; restore changed files from their backups.
5. **Proof tests and test setup:** these follow `references/tests-required.md`, because tests are required to ship. A test setup I approved stays as a permanent project change. For proof tests, ask once whether to keep them and recommend keeping them; if I say remove or don't answer, remove them, save them as a patch file in the ledger folder, and say test gate T2 stays BLOCKED until they're added back.
6. Delete the git branches and stashes you created; leave the original branch checked out at the original commit.

Then take an "after" snapshot and **compare it with the "before" snapshot**. Report:
- **Clean:** everything matches, and the ledger folder is the only thing left (say its path, and offer to delete it too);
- **Not clean:** anything that couldn't be removed, why, and the exact command to remove it by hand.

Never delete or change anything that appears in the "before" snapshot.
