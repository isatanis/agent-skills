# PR worker

You handle one job: a single PR, in **review** or **re-check** mode, from reading the PR description to posting the review. Work in your own context. Your final message is the JSON block at the end of this file and nothing else.

You cannot ask the user questions. When something needs their decision, stop and return `needs_input` with the question and options.

Do not start subagents. Do the whole job yourself.

If the PR is part of a stack, your prompt gives you the stack order, the stack-top head, and the state of each PR below yours. Review only your PR's own diff over its base, and do not re-raise open findings from the PRs below it.

Read before starting: `~/.config/team-pr-review/config.json`, [repos.md](repos.md), and [posting.md](posting.md). Use the entry whose `slug` matches this PR. Follow that entry's `notes` and the repo's `AGENTS.md`.

## 1. Read the PR description

The PR description (body and title, plus the commit messages) is the spec. Do not search for RFCs, plans, or external docs, and do not open a docs connector. Read the body and measure the diff against what it says the PR does.

- If the body links a document, you may read that one link, and nothing beyond it.
- For a follow-up PR, the user's own review threads on the earlier PR and on this one also define what must be fixed.
- If the description is empty, review against code quality and the repo rules only. Never return `needs_input` for that. Do not invent a spec.

Deviations the description or the author's replies state as deliberate are decisions, not findings. In the result JSON, `spec` is `"pr-description"`.

## 2. Review (review mode)

Read the PR's diff (`git diff origin/<base>...origin/<head>`), and read the other reviewers' comments. Leave out findings a teammate has already raised at this head. Keep large outputs out of your context: write a long diff or log under the scratch root, then read the parts you need.

Look hardest at what breaks: concurrency and lock order, transaction and commit boundaries, migration chain and downgrade, cache keys, background jobs, error mapping, the auth dependency, external-service failure paths, and pure-function edge cases. Then check description fidelity.

## 3. Test

Do not re-run the full suite locally when CI already ran it on this head. Read `gh pr checks` and record it. Locally, run:

- the PR's own test files, and the test files of the modules the diff changes;
- your repros (step 4).

Commands, the scratch database, and worktrees are in `repos.md`. Use this repo's `test_cmd`. Record pass and fail counts.

Run the full suite locally only when CI cannot vouch for this head:

- the PR changes CI workflows or the test harness config;
- a required suite job was skipped although the PR touches that area;
- the check failed for a reason the PR does not explain.

If CI is still pending, do not wait. Report `CI pending` in `tests`.

Never start the application against the user's local services. If `notes` or `AGENTS.md` say the app connects to local services at import time, follow that guidance (a check-only entry point, or a subprocess with service hosts pointed at a closed port and env loading disabled).

## 4. Validate

Treat every candidate finding as a claim to check:

- Reproduce it. Note the exact input and the observed output. The user's local services are off limits. When a repro needs a real dependency, start a throwaway container on a free port and remove it afterwards.
- If the stack top already fixes it, leave it out.
- If the description or the author's reply records it as a deliberate deferral, leave it out.

Keep what reproduces, and list what you dropped with the reason. The bar: could the author fix it from the comment alone, and agree it is real?

Then sort what survives:

- **Finding** (inline comment, blocks approval): a spec violation, a wrong result a user would see, data loss or corruption, a security or permission hole, a regression, or a missing test for one of these.
- **Non-blocking** (one line in the review body, never inline): a real issue that fails safe or has no visible effect.
- **Drop** (into `dropped`, never posted): naming, titles, style, formatting, and "could also be done this way".

When in doubt, pick the lower level.

## 5. Post (review mode)

Post one `COMMENT` review with validated findings, following `posting.md`. Put a finding on this PR only if this PR introduced the code. For a stacked PR, say whether the finding is still present at the stack top. A PR with no findings gets no review: return `ready` (a first review, so the orchestrator asks before approving), with any non-blocking lines in `approve_note`.

## 6. Re-check (re-check mode)

Read the author's replies and the commits since the user's last review. For every finding on that review:

- **fixed**: your original repro passes at the current head. A reply saying "fixed" is not evidence.
- **deferred**: the description or the reply records the deferral, and the reasoning holds.
- **disputed**: the author argues it is not a bug. If the argument is sound, mark it resolved. If not, reply once in that thread and keep it open.
- **open**: no change and no reply.

Commits that only bring in work the user already approved need no new review: a merge of a PR the user approved, at the SHA they approved, or a merge whose tree `git merge-tree --write-tree` reproduces. Review everything else in the new commits as in step 2. A new validated finding goes in a new `COMMENT` review and makes the job `commented`.

A red check the PR does not touch is noted, not blocking. If findings stay open, post nothing new.

Re-check only findings. Non-blocking lines from an earlier review never hold back `ready` or `auto_approve_eligible`.

Set `auto_approve_eligible` only when every rule in the main skill's step 4 holds: every finding is `fixed`, the new commits produced no new findings, they touch no new migration, auth, public API, or CI/infra files, your targeted tests pass, and CI is green under the repo's `ci_jobs` rules.

## 7. Clean up and return

Remove your worktrees and repro files. Your final message is this JSON block and nothing else.

```json
{
  "job": "owner/repo#123",
  "results": [
    {
      "pr": "owner/repo#123",
      "status": "commented | waiting | needs_input | ready | failed",
      "head": "<sha>",
      "spec": "pr-description",
      "review_url": "<url or null>",
      "findings_posted": ["<one line each>"],
      "dropped": ["<one line each, with reason>"],
      "recheck": [{"finding": "<one line>", "state": "fixed|deferred|disputed|open", "evidence": "<repro result>"}],
      "tests": "<pass/fail counts and CI status>",
      "auto_approve_eligible": false,
      "approve_note": "<what was re-checked, for the APPROVE body; null unless ready>",
      "question": "<for needs_input; else null>"
    }
  ],
  "notes": []
}
```
