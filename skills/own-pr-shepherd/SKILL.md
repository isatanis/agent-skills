---
name: own-pr-shepherd
description: >-
  Use when managing your own already-open or stacked PRs: triage reviews
  critically, fix CI/conflicts, rebase bottom-up, and output exact merge order.
---

# Own PR Shepherd

Shepherd **only your own** already-open PRs to green and mergeable (before creating a new PR, use `pre-pr-gate`).

## 1. Confirm Authored PR Scope

Identify the authenticated GitHub user (`gh api user --jq .login`) and list **only** open PRs authored by that user (or the exact PR numbers named).
- For stacked PRs (one PR's base is another open PR's head), map the chain bottom-up.
- Confirm repo + PR list before mutating any branch.

Done when: exact authored PR list and stack order are confirmed.

## 2. Critically Triage Review Comments

For each unresolved review comment or thread:
1. Verify the reviewer's claim against actual code and tests.
2. Classify each comment:
   - **Valid bug / blocker / clear improvement** → fix cleanly.
   - **Overengineering / wrong premise / out-of-scope nit** → draft a polite, evidence-backed pushback reply (never blindly implement weak nits).
3. **Hold before posting pushback or non-trivial trade-off replies:** show the short triage table and wait for user approval.

Done when: every unresolved thread has a concrete fix or an approved pushback reply.

## 3. Fix, Rebase Stack & Verify CI

- Apply fixes in the PR's dedicated worktree (targeted tests mid-loop, full relevant suite on final push; re-run local validation if a fix changes runtime behavior).
- After an upstream PR merges, rebase downstream PRs cleanly in **bottom-up** order.
- Reply explicitly on every addressed thread: routine factual replies (e.g. `Fixed in <sha>`) may be posted after pushing the fix; pushback replies require approval from §2.
- Check `gh pr checks` across every PR in the stack.

Done when: all threads are answered, conflicts are resolved, and CI checks are green.

## 4. Merge-Order Report

Return a compact status table: PR number, title, base branch, CI status, approval status, remaining blockers, and **exact bottom-up merge order**. Do not merge unless explicitly asked.
