---
name: pre-pr-gate
description: >-
  Pre-PR quality gate: verify target repo/branch, validate locally against real
  data/endpoints, run 1 bounded independent subagent self-review (blockers &
  security only), strip AI comment slop from the branch diff, check breaking
  changes/flags/coupled env PRs, and run the full test suite before opening a PR.
  Use whenever about to open a PR, finalize a branch, or self-review your own work.
---

# Pre-PR Gate

Run this gate before opening any pull request so broken assumptions, unverified fixes, comment bloat, and missed env changes never reach teammates.

## 1. Confirm Target & Scope

Verify you are in the exact intended repository, worktree, and branch:

```bash
git rev-parse --show-toplevel && git branch --show-current && git status -sb
```

Check the base branch against repo rules (`git log --oneline <base>..HEAD` and `git diff --stat <base>...HEAD`). Confirm:
- No unrelated changes or ephemeral plan docs are bundled in this PR (split if needed).
- No intentionally deleted files were accidentally restored.

Done when: repo, branch, base branch, and diff scope are confirmed clean.

## 2. Local Real-World Validation

Unit tests alone do not pass this gate for behavior changes.
- Run the actual changed flow locally against real data, local endpoints, or a throwaway scratch environment.
- Capture concrete **before vs. after** evidence (response, latency, row counts, or UI behavior) and check at least one adjacent/neighbor case for regressions.
- Skip only if the PR is strictly docs-only, comment-only, or pure static config (state why explicitly).

Done when: real local validation evidence is observed and zero regressions are confirmed.

## 3. Bounded Independent Self-Review (Max 1 Round)

Dispatch **one fresh reviewer subagent** (never self-review in the same context). Pick the reviewer model tier by risk from local overrides:
- **High-risk** (auth/permissions, DB migrations, public API contracts, destructive paths, cross-layer refactors): top reasoning model.
- **Routine / scoped** (UI, small helpers, tests, config): standard reviewer model.

Instruct the reviewer to check only the branch diff (`git diff <base>...HEAD`) against the goal/spec and return **blockers and security/correctness bugs** separately from minor nits.
- Fix **blockers and security/correctness issues** only.
- Park non-blocking nits as brief follow-up notes — do **not** start a second review-fix loop unless a blocker fix was non-trivial.
- Shut down / do not leave idle subagents open.

Done when: all blocker/security findings are resolved or explicitly justified.

## 4. Diff-Scoped Slop & Hygiene Check

Inspect only the lines added/modified in `git diff <base>...HEAD`:
- Remove narrating/obvious AI comments, redundant docstrings, dead imports, and leftover debug prints.
- Check **breaking-change impact** on public APIs/schemas and confirm whether unshipped behavior needs a **feature flag**.
- Check whether sibling repos or deployment/env manifests (dev, test, prod) need a coupled PR or env var update.

Done when: diff is clean, slop-free, and any coupled infra/sibling PR need is flagged.

## 5. Final Verification & Open PR

- Run the repo's linter/formatter and **full relevant test suite** once on the final commit (use targeted tests during earlier fixes, full suite only here).
- Open the PR in **English** with: concise summary, what changed, before/after validation evidence, breaking-change/flag notes, and linked issue/RFC if applicable.

Done when: lint + full suite pass and the PR URL is created (or ready to push if user asked for local-only).

## Common Mistakes

| Mistake | Fix |
|---|---|
| Running cleanup across the whole repo | Scope strictly to `git diff <base>...HEAD` |
| Endless review → fix → re-review loops | Cap at 1 round; blockers & security only |
| Relying on mocked unit tests only | Run a real local end-to-end check |
| Forgetting env/infra PRs | Check all environments (dev/test/prod) before finishing |
