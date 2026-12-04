---
name: own-pr-shepherd
description: >-
  Manage your own open or stacked PRs: sweep only your authored PRs, critically
  triage incoming review comments (fix valid issues, push back with evidence on
  weak nits), resolve CI failures and rebase conflicts cleanly, and output the
  exact merge order. Use when checking your own open PRs, addressing review
  feedback, or rebasing a PR stack for merge.
---

# Own PR Shepherd

Shepherd **only your own** open PRs to green and mergeable — never accidentally touch teammates' PRs.

## 1. Confirm Authored PR Scope

Identify the authenticated GitHub user (`gh api user --jq .login`) and list **only** open PRs authored by that user (or the exact PR numbers named by the user).
- If PRs are stacked (one PR's base is another open PR's head), map the dependency chain bottom-up.
- Confirm repo + PR list before mutating any branch.

Done when: exact authored PR list and stack order are confirmed.

## 2. Critically Triage Review Comments (Do Not Rubber-Stamp)

For each unresolved review comment or thread:
1. Verify the reviewer's claim against the actual code and tests.
2. Classify each comment:
   - **Valid bug / blocker / clear improvement** → fix it cleanly.
   - **Overengineering / incorrect premise / out-of-scope nit** → draft a polite, evidence-backed pushback reply (do not blindly implement weak nits).
3. If any pushback or trade-off is non-obvious, show the short triage table to the user before posting replies.

Done when: every unresolved thread has a concrete fix or an approved pushback reply.

## 3. Fix, Rebase Stack & Verify CI

- Apply fixes in the PR's dedicated worktree (targeted tests during edits, full relevant suite on final push).
- After an upstream PR in a stack merges, rebase downstream PRs cleanly in bottom-up order and resolve conflicts without dropping intended changes.
- Reply explicitly on every addressed review thread with the fix commit SHA or concise explanation.
- Check `gh pr checks` on every PR in the stack.

Done when: all threads are answered, conflicts are resolved, and CI checks are green.

## 4. Merge-Order Report

Return a compact status table:
- PR number, title, base branch, CI status, approval status, and any remaining blocker.
- **Exact merge order** (bottom-up for stacks) so the user can merge cleanly in one pass.
- Do not merge PRs unless the user explicitly asks to merge.

## Common Mistakes

| Mistake | Fix |
|---|---|
| Reviewing or editing teammates' PRs | Filter strictly by `--author <self>` |
| Blindly implementing every review nit | Evaluate critically; push back with evidence when warranted |
| Editing code without replying on threads | Reply explicitly on every resolved thread |
| Rebasing top-down on a stack | Always rebase and merge bottom-up |
