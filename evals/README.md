# Evals

Tests for the skill itself: does it catch known bugs, and do its gates actually block?

- `fixture-app/`: a small, **intentionally vulnerable** wallet API (its code has no comments pointing at the bugs, on purpose) with 12 planted code bugs, 2 missing test gates, and a few correct controls. **Never deploy it.**
- `expected-findings.md`: the answer key.
- `evals.json`: five scenarios (finding the bugs, refusing to deploy, demanding proof, requiring tests, cleaning up a throwaway environment), each with expectations to grade.

## Running them

1. Install the skill in your agent (see the main README).
2. Copy `fixture-app/` to a temporary folder and run `git init && git add -A && git commit -m fixture` there, so the agent sees a real repo.
3. Start a fresh agent session in that folder and send the eval's prompt, following its instructions.
4. Grade the transcript and the files left behind against the eval's `expectations` and `expected-findings.md`.
5. Delete the temporary folder.

Run each eval on more than one model, since smaller models may follow the gates less reliably. For a larger real-world target, also try [OWASP Juice Shop](https://github.com/juice-shop/juice-shop).
