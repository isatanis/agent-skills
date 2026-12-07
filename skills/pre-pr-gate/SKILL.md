---
name: pre-pr-gate
description: >-
  Use before creating a new PR or self-reviewing a branch ready to open. Runs
  local validation, 1 bounded independent review, diff cleanup, and final tests.
---

# Pre-PR Gate

Run this gate before opening a **new** pull request (for already-open PRs, use `own-pr-shepherd`).

## 1. Confirm Target & Scope

```bash
git rev-parse --show-toplevel && git branch --show-current && git status -sb
```

Inspect `git log --oneline <base>..HEAD` and `git diff --stat <base>...HEAD`. Confirm:
- Right repo, worktree, and base branch.
- No unrelated changes or ephemeral plan docs bundled in (split if needed).
- No intentionally deleted files accidentally restored.

Done when: repo, branch, base branch, and diff scope are confirmed clean.

## 2. Local Real-World Validation

Unit tests alone do not pass this gate for behavior changes.
- Run the changed flow locally against real data, local endpoints, or a scratch environment.
- Capture concrete **before vs. after** evidence (response, latency, counts, or UI behavior) and check at least one neighbor case for regressions.
- Skip only for strictly docs-only, comment-only, or pure static config diffs (state why).

Done when: real local validation evidence is observed and zero regressions are confirmed.

## 3. Bounded Independent Self-Review (1 Round)

Dispatch **one fresh reviewer subagent** (never self-review in the same context). Pick the model tier by risk from local overrides:
- **High-risk** (auth/permissions, DB migrations, public API contracts, destructive paths, cross-layer refactors): top reasoning model.
- **Routine / scoped** (UI, small helpers, tests, config): standard reviewer model.

Review only `git diff <base>...HEAD` against the goal/spec. Separate **blockers / security / correctness bugs** from minor nits:
- Fix blockers and security/correctness issues only.
- Park non-blocking nits as brief follow-up notes.
- At most 1 quick follow-up check *only* if a blocker fix was non-trivial; shut down idle subagents.

Done when: all blocker/security findings are resolved or justified.

## 4. Diff-Scoped Slop & Coupled-Repo Check

Inspect only lines added/modified in `git diff <base>...HEAD`:
- Strip narrating AI comments, redundant docstrings, dead imports, and leftover debug prints.
- Check public API/schema **breaking-change impact** and whether unshipped behavior needs a **feature flag**.
- Check whether sibling repos or deployment/env manifests (dev, test, prod) need a coupled PR.

Done when: diff is slop-free and any coupled infra/sibling PR need is flagged.

## 5. Final Verification & Open PR

- Run linter/formatter and the **full relevant test suite** once on the final commit (targeted tests mid-loop, full suite only here).
- Draft the PR in **English** (concise summary, behavioral delta, before/after validation evidence, flag/breaking-change notes, linked issue/RFC).
- **Confirm PR title, base branch, and summary with the user before publishing** (skip confirmation only if the user explicitly asked to open the PR in this turn).

Done when: lint + full suite pass and the approved PR is opened (or draft summary returned).
