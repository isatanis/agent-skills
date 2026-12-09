---
name: own-pr-shepherd
description: >-
  Use to check open PRs, address review comments, or rebase a PR stack (not for
  new PRs; use pre-pr-gate). Triages reviews, fixes CI, gives merge order.
---

# Own PR Shepherd

Shepherd **only your own** already-open PRs to green and mergeable (before creating a new PR, use `pre-pr-gate`).

## 1. Confirm Authored PR Scope

Identify the authenticated GitHub user (`gh api user --jq .login`) and list **only** open PRs authored by that user (or the exact PR numbers named).
- For stacked PRs (one PR's base is another open PR's head), map the chain bottom-up.
- Confirm repo + PR list before mutating any branch.

Done when: exact authored PR list and stack order are confirmed.

## 2. Critically Triage Review Comments

Fetch unresolved threads via GraphQL (GitHub REST does not expose `isResolved`):

```bash
gh api graphql -f query='query($o:String!,$r:String!,$n:Int!){repository(owner:$o,name:$r){pullRequest(number:$n){reviewThreads(first:50){nodes{id isResolved path comments(first:10){nodes{author{login} body}}}}}}}' -f o=OWNER -f r=REPO -F n=NUMBER
```

For each unresolved review thread:
1. Verify the reviewer's claim against actual code and tests.
2. Classify each comment:
   - **Valid bug / blocker / clear improvement** → fix cleanly.
   - **Overengineering / wrong premise / out-of-scope nit** → draft a polite, evidence-backed pushback reply (never blindly implement weak nits).
3. **Hold before posting pushback or non-trivial trade-off replies:** show the short triage table and wait for user approval.

Done when: every unresolved thread has a concrete fix or an approved pushback reply.

## 3. Fix, Rebase Stack & Verify CI

- Apply fixes in the PR's dedicated worktree (targeted tests mid-loop, full suite on the final push). If a fix changes runtime behavior, run that path via the same validation subagent rule as `pre-pr-gate` step 2 and record the request and observed response. A test suite does not replace it.
- If a fix adds or changes comments, run the `pre-pr-gate` diff-only comment cleanup on those lines. Skip it when the fix does not touch comments. List what you removed and what you kept.
- After an upstream PR merges, rebase downstream PRs cleanly in **bottom-up** order. If the upstream PR was **squash-merged**, use `git rebase --onto <base> <old-upstream-tip>` instead of a plain rebase so squashed commits are not replayed.
- Reply explicitly on every addressed thread: routine factual replies (e.g. `Fixed in <sha>`) may be posted after pushing the fix; pushback replies require approval from §2.
- Check `gh pr checks` across every PR in the stack.

Done when: all threads are answered, conflicts are resolved, and CI checks are green.

## 4. Merge-Order Report

Return a compact status table: PR number, title, base branch, CI status, approval status, remaining blockers, and **exact bottom-up merge order**. Do not merge unless explicitly asked.
