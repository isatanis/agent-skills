---
name: pre-pr-gate
description: >-
  Use before opening a new PR (not an open one; use own-pr-shepherd). Run the
  changed path and record the response, then review, clean comments, and test.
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

## 2. Run the changed path (Validation Subagent)

A unit test, a passing suite, and a sentence about what the code would return do not pass this step. Step 6 does not replace it.

Dispatch **one fresh validation subagent** using a **low-cost, capable model** (use `Local E2E validation` from `~/.config/agent-skills/local.md` if set; otherwise pick a fast, capable model available in this harness, passing `model` explicitly):
- Call the behavior a real caller would hit: the endpoint, command, job, or screen this diff changes.
- Use real or scratch data. A mocked unit test is not that call.
- Return the exact request/command and the response actually observed after the change, plus one neighbor case (include a before-baseline if already captured or observable without mutating the worktree).
- Shut down the subagent when done.
- Skip only when the diff is strictly docs, comments, or static config, and name the files that make it so.

Done when: the validation subagent returns the recorded request and response with zero regressions. If the path was not run, stop — do not open the PR.

## 3. Bounded Independent Self-Review (1 Round)

Dispatch **one fresh reviewer subagent** (never self-review in the same context). Pick the model tier by risk from local overrides:
- **High-risk** (auth/permissions, DB migrations, public API contracts, destructive paths, cross-layer refactors): top reasoning model.
- **Routine / scoped** (UI, small helpers, tests, config): standard reviewer model.

Review only `git diff <base>...HEAD` against the goal/spec. Separate **blockers / security / correctness bugs** from minor nits:
- Fix blockers and security/correctness issues only.
- Park non-blocking nits as brief follow-up notes.
- At most 1 quick follow-up check *only* if a blocker fix was non-trivial; shut down idle subagents.

Done when: all blocker/security findings are resolved or justified.

## 4. Diff-Only Comment Cleanup

Look only at lines added or changed in `git diff <base>...HEAD`, including uncommitted edits on this branch. Do not open a separate comment-cleanup skill, and do not edit a file the diff does not touch.

Delete:

- comments that narrate what the next line does
- docstrings that only restate the function signature
- leftover debug prints and commented-out code

Keep a comment when it states a constraint the code cannot show (do not remove, a bug id, a protocol quirk, or why a safer-looking change is wrong). Write down why it stayed.

Do not delete or rewrite application logic in this step, and do not sweep the rest of the repo.

Show two short lists before continuing: **removed** (`file:line` and the comment) and **kept** (`file:line` and why).

Done when: the branch diff has no narrating comments, every kept comment has a reason, and no file outside the diff changed.

## 5. Coupled-Repo Check

Still on `git diff <base>...HEAD` only:

- Check public API or schema breaking changes, and whether unshipped behavior needs a feature flag.
- Check whether sibling repos or deployment manifests (dev, test, prod) need a coupled PR.

Done when: any coupled infra or sibling PR is flagged.

## 6. Final Verification & Open PR

- Run linter/formatter and the **full relevant test suite** once on the final commit (targeted tests mid-loop, full suite only here). The suite is the regression check. It does not replace step 2.
- Draft the PR in **English** (concise summary, behavioral delta, before/after validation evidence, flag/breaking-change notes, linked issue/RFC).
- **Confirm PR title, base branch, and summary with the user before publishing** (skip confirmation only if the user explicitly asked to open the PR in this turn).

Done when: lint + full suite pass and the approved PR is opened (or draft summary returned).
