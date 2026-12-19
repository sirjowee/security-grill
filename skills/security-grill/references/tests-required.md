# Tests are required

No app ships to production without tests. These three test gates block shipping completely, with the same strictness as the Round 7 severe cases: each blocks until it is **proven**, with no exceptions, no accepted risk and no deferring.

| ID | Test gate | Proven by |
|---|---|---|
| **T1** | The project has a working test setup: a test framework configured and one command that runs the tests | The framework config and test command, and that command's actual output showing tests run and pass |
| **T2** | Every blocking finding that was fixed has a regression test: it failed before the fix and passes after | The test file path, its failing output before the fix, and its passing output after |
| **T3** | The tests run automatically before a production deploy, and a failing test stops the deploy | The CI workflow or deploy script showing the test step runs before the deploy step and fails the job on test failure |

With several services, each in-scope service needs T1 and T3 for itself (or a shared runner shown to cover it), and T2 for its own fixes.

## When to check
- **Round 0:** check T1 and T3 while mapping the app. If either is missing, say so up front: the ship verdict starts BLOCKED for this reason, whatever the rounds find. Make the test-setup offer at the end of Round 0, in the same message as any throwaway-environment plan, with a separate yes for each: the test setup is permanent, the environment is not.
- **Every round:** for each Confirmed finding, write the failing test as the proof (that is T2's "before").
- **After fixes:** run each regression test again and record the passing output (T2's "after").

## Setting up tests when there are none

Offer to set them up. Treat the setup as a **permanent change to the project**, not part of the throwaway test copy: it stays after teardown.

1. **Pick the conventional framework for the stack**, matching what the project already uses where it can: Vitest or Jest (JavaScript/TypeScript), pytest (Python), Go's built-in `go test`, PHPUnit (PHP), RSpec or Minitest (Ruby), JUnit (Java/Kotlin), xUnit (.NET). Add HTTP-level tools where routes need testing (e.g. Supertest, httpx, `net/http/httptest`).
2. **Show the plan and get one yes:** the packages to add as dev dependencies, the config files, the test folder, the test command, and the CI step.
3. **Set up the minimum:** the config, one test command (e.g. `npm test`, `pytest`), a test database or fixtures with fake data, and one smoke test that passes.
4. **Wire it into CI or the deploy script** so the tests run before every production deploy and a failure stops it. If there's no CI, add a minimal workflow for the CI the repo's host supports, or a test step at the top of the deploy script.
5. **Run it** and show the actual output: T1 proven. Show the CI or deploy config: T3 proven once it runs (a CI run link, or the deploy script's output on staging).

If I decline the setup, T1 and T3 stay Open, and the verdict stays BLOCKED. Say so once, with the damage alert below, and move on.

## When I decline the test setup

Still write a failing test for each Confirmed finding, using the language's **built-in** test runner with no new dependencies or config (e.g. `node:test`, Python `unittest`, `go test`), in a `security-tests/` folder. These are interim proof and the T2 candidates; they don't satisfy T1, which still blocks. If the language has no built-in runner, use a reproduction script instead and say so.

## Damage alert for missing tests

> **⚠ If left unhandled:** fixes can't be shown to work, and the next change can quietly undo them. A security fix with no test is a fix nobody can prove is still there next month.
> **⚠ If handled badly:** tests that never run before deploy, tests that check nothing (no assertions, or always-pass mocks), or deleting a failing test to get a green build.

## Proof tests and teardown

Tests written as proof of a finding are part of T2, so the teardown in `references/test-environment.md` changes for them:
- Ask whether to keep them. **Recommend keeping them**, since without them T2 can't be met.
- If I say keep, they stay in the repo as permanent project changes, marked "kept" in the ledger.
- If I say remove, or don't answer, remove them and save them as a patch file in the ledger folder, and say that T2 stays unmet (BLOCKED) until they're added back.

## What doesn't count
- A test command that runs zero tests, or a test suite that's skipped, commented out or marked to always pass.
- Tests that only run on a developer's machine and not before deploy (fails T3).
- A manual `curl` check or a one-off script. These are fine as extra proof during the grill, but they don't satisfy T1 or T2.
