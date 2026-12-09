---
name: team-pr-review
description: >-
  Use when reviewing a teammate's PR, checking if fixes landed, or running
  reviews all day. Proves each finding before commenting. Not for your own PRs.
---

# Team PR review

Review teammates' open pull requests against what the PR description says they should do (the description is the spec; do not hunt for RFCs or plans), and comment only on what is proven. Every finding on GitHub carries evidence: a repro that was run, or a quoted line of a binary, a config file, or the description.

This session is the **orchestrator**. Each PR is handled end to end by one **worker** subagent, and a stack's PRs go through in order, bottom-up, following [references/pr-worker.md](references/pr-worker.md). The orchestrator holds only the candidate list and the workers' compact results. GitHub is the source of truth for what has been reviewed, so a restarted session picks up where the last one stopped.

Reply to the user in the language they write in. Everything posted to GitHub uses the artifact language from config (default English).

## 0. Config

Machine-specific settings live in `~/.config/team-pr-review/config.json`: the GitHub login, the watched repos (clone path, default branch, test command, CI jobs), the scratch root, and the optional scratch database. Below, `<config.x>` means a value from it. Schema and scratch commands: [references/repos.md](references/repos.md).

On every run, check it first. `<skill-dir>` is the directory that contains this `SKILL.md`.

```bash
python3 <skill-dir>/scripts/onboard.py --check
```

If that exits non-zero or `onboarded` is not true, onboard before anything else:

1. Run `scripts/onboard.py` with no flags. It detects `gh` and `git`, and lists gaps under `needs_user`.
2. Ask about each gap in one pass (native structured question UI when available):
   - which repos to watch (`owner/name`, comma-separated);
   - a missing clone: clone it next to the others, or take a path the user gives;
   - per repo, only what detection could not fill: package directory, test command, whether tests need the scratch database, CI job names;
   - a missing `gh` login: the one command to fix it.
3. Write answers with `onboard.py --set key=value` (see `repos.md` for keys).
4. Show the config in a few lines, then `onboard.py --set onboarded=true`.

Do not look for an RFC index or a docs connector. Reviews run against the PR description.

## Modes

- **One-off:** the user names PRs ("review #156", "did the author fix #515?"). Run steps 1–5 once for those PRs.
- **Agent mode:** the user starts the review agent for the working day. Set up the schedule in step 6. Each tick then runs steps 1–5 for everything the sweep finds. If the harness cannot schedule recurring prompts, say so and stay in one-off mode.

## 1. Sweep

```bash
python3 <skill-dir>/scripts/candidate_prs.py --json
```

It skips drafts, ignored authors (bots plus `<config.ignore_authors>`), and the user's own PRs, and buckets the rest against the user's latest review:

- `updated`: commits or author replies since that review → worker in **re-check** mode.
- `new`: never reviewed → worker in **review** mode. `review_requested` ones go first.
- `waiting` (reviewed, nothing changed) and `approved`: skip.

Group stacked PRs (one PR's base is another open PR's head) into one stack job, ordered bottom-up. A stack job still runs **one worker per PR** (step 2).

**Let a pushing author settle.** Skip any `new` or `updated` PR whose `minutes_since_push` is under `<config.settle_minutes>` (default 15). For a stack, skip the whole stack when any PR in it is under that limit. In one-off mode, when the user names the PR, review it anyway.

**Delta pre-check before any re-check worker.** Run it on every `updated` PR with no author replies, and on every `approved` PR whose `head_sha` differs from `verified_heads` (or is not yet recorded in `verified_heads`):

```bash
python3 <skill-dir>/scripts/delta_check.py --repo <owner/repo> --pr <n> [--approved-prs <merged-in PRs>]
```

Pass `--approved-prs` with the stacked PRs that were merged into this branch. Act on the verdict:

- `no_new_code`: every commit since the review is patch-identical to a reviewed or approved commit, or to a commit on the repo's default branch, and every merge reproduces cleanly. Start no worker.
  - If the last review was an approval, it still stands.
  - If the last review left findings, nothing has been fixed, so treat it as `waiting`.
  - Record the head under `verified_heads` in the state file and skip the PR until its head moves.
- `new_code` or `unknown`: dispatch a worker, with the listed new commits in its prompt.

Author replies always need a worker. Skip jobs already in flight or waiting on the user, and PRs whose head matches `verified_heads`. When a one-off sweep finds more than five `new` jobs, show the list and ask which to take.

## 2. Dispatch workers

For each PR, start one general-purpose subagent in the background. Set `model` from `<config.models>` (onboarding copies these from `~/.config/agent-skills/local.md` when that file exists):

- `high_risk` for first-time reviews of auth/permissions/security, migrations, public API contracts, DB transactions/locks/destructive paths, or large cross-layer changes;
- `routine` for re-checks, docs-only PRs, and small scoped changes.

Always set `model`. A worker without one runs on the session's model.

Its prompt carries:

- the job: repo, PR number, head SHA, and mode (for a re-check, the findings from the user's last review and the new commits);
- for a PR in a stack: the stack order, the stack-top head, and one line per PR below it. The worker reviews only its own diff over its base and does not re-raise open findings from the PRs below it;
- the path to `references/pr-worker.md`, which it reads first;
- the config path (`~/.config/team-pr-review/config.json`);
- in a one-off dry run, the instruction to post nothing;
- the instruction to end with the JSON block only.

Run a stack's workers in order, bottom-up. Workers whose repo has `needs_db: true` share one scratch database, so run those one at a time. Others can run alongside.

Never read a worker's transcript file. Its final message is the result.

## 3. Collect results

Each worker ends with the JSON block in `pr-worker.md`. Act on its `status`:

- `commented`: findings posted. Note the review link.
- `waiting`: re-check found open findings. Nothing was posted; note what is open.
- `needs_input`: only the user can decide. Ask once, then dispatch a new worker with the answer. A missing PR description is not `needs_input`.
- `ready`: every finding is resolved and tests and CI are green. Go to step 4.
- `failed`: the worker could not finish. Report it; do not retry more than once a day.

## 4. Approve

A `ready` result is approved in one of two ways.

**Auto-approve** without asking only when all of these hold. The worker sets `auto_approve_eligible` only after checking each one, and you confirm them from its evidence:

- It is a re-check: the PR had findings from the user's earlier review, and every one of them is **fixed**, shown by re-running its repro at the current head. A deferral, a dispute, or a finding the author argued away needs a human.
- The commits since that review add no new findings and touch only what the fixes needed: no new migration, auth or permission code, public API contract, or CI/infra files.
- CI is green at the head. For each job in the repo's `ci_jobs`, the job passes when the diff touches its `when_paths`; a job skipped because the PR does not touch those paths is fine. When `ci_jobs` is empty, the PR's required checks are the gate. The worker's own targeted tests and repros pass too.

Before posting any `APPROVE`, run `gh pr checks` and check the head SHA yourself. If the head moved, run the delta pre-check first. If CI is still pending, leave the PR for the next tick.

Post the `APPROVE` (payload in [references/posting.md](references/posting.md)), then tell the user straight away. The user can dismiss an approval on GitHub.

**Ask first** for every other `ready` PR: first reviews with no findings, PRs with deferrals, and anything that touches the sensitive areas above. Ask once (multi-select, one line per PR). Post `APPROVE` only for the ones picked.

## 5. Report

Close each run or tick with a short summary: per job, the review link, findings posted (one line each), approvals (auto or confirmed), and what is waiting on the user or the author. In agent mode, when a tick finds nothing new, say so in one line and send no notification.

## 6. Agent mode schedule

When the user starts the agent for the day, and the harness can schedule a recurring prompt (Claude Code: `CronCreate`):

1. Create `<config.scratch_root>/state.json` if it is missing: `{"cron_id": null, "cron_created": null, "in_flight": {}, "needs_input": {}, "verified_heads": {}}`. Clear an `in_flight` entry when its worker returns, and treat entries older than two hours as dead.
2. Schedule `<config.schedule>` (default `7,37 9-17 * * 1-5`). The tick prompt is: "Run one agent-mode tick of the team-pr-review skill: sweep, dispatch, collect, approve, report." Record `cron_id` and today's date.
3. Recreate the job when `cron_created` is five or more days old.
4. Run the first tick now.

Tell the user the agent runs only while this session stays open. Suggest a fresh session each morning. GitHub and the state file hold the rest. Stopping deletes the recorded schedule.

## Housekeeping

- Workers remove their own scratch worktrees. On the last tick of the day, remove any worktree under `<config.scratch_root>` older than a day, and leave the scratch DB container running.
- The user's own local services, and any port other than `<config.db.port>`, are off limits: never read or write them. Repro against fakes, the scratch database, or a throwaway container. Never touch the user's checked-out branches, and never push to a PR branch.
