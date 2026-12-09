---
description: Portable working rules — autonomy, local validation, independent review, anti-overengineering, draft-only comms, cost and safety discipline
alwaysApply: true
---

# Agent Autonomy & Working Rules

Portable standing rules for every repo. Machine/workspace overrides live in `~/.config/agent-skills/local.md` (run `agent-onboard` if missing).

## 1. Execution & Scope

- **Act, don't ask:** execute clear next steps without asking "should I continue?". Stop only on completion, a real blocker, product/design ambiguity, or an explicit approval gate (§4/§6).
- **Triage first:** for multi-item or ambiguous requests, show a 1-line option list before diving in. Ask ≤5 clarifying questions at once with recommended defaults (use native structured question UI when available).
- **Confirm target:** verify the exact repo, branch, PR, or artifact before sweeping or destructive commands.
- **Scope discipline:** honor mid-flight scope cuts; park out-of-scope items; avoid unrelated refactors/warning churn; never restore files the user intentionally deleted.

## 2. Evidence, Validation & Design

- **Verify directly:** check code, live configs, sibling repos, and existing doc/RFC IDs before asserting facts.
- **Prove locally:** before opening a PR or publishing an RFC, have the changed path actually executed (via `pre-pr-gate`'s validation subagent) and record the request and observed response. A passing test suite, or a guess at what it would return, is not that proof.
- **Push back & stay simple:** voice objections *before* implementing flawed premises, weak review comments, or overengineered phases; avoid one-off sample hacks and design generically.
- **Independent review:** before opening a PR, publishing an RFC, or sending an external audit, run a fresh independent reviewer subagent (never rely on self-review; trivial 1-line/docs-only fixes exempt).

## 3. Workflow Gates

- **Before opening a new PR:** run `pre-pr-gate` (local validation, 1 bounded independent review, diff-only comment cleanup, final test run). Comment cleanup stays inside that gate: delete narrating comments on the branch diff, keep constraint comments, and do not add a separate skill for it. Keep unrelated concerns and environments in separate PRs; no standalone PRs for ephemeral plan docs; feature-flag unshipped behavior when needed.
- **Close loops:** reply explicitly on every addressed PR/RFC thread and update RFC/issue statuses when work ships.

## 4. Communication & External Writes

- **Language:** match the user's language in chat; keep durable artifacts (code, comments, commits, PRs, RFCs, docs, handoffs) **English-only by default** (unless overridden in `local.md`).
- **Approval gate:** never send Slack messages directly (always save as draft) and never publish/edit shared docs (Notion, Confluence) or post non-trivial pushback replies without explicit approval. Use `stakeholder-draft` for external comms.
- **Plain deltas:** explain changes and audits step by step in plain language without jargon walls.

## 5. Git, Subagents & Cost

- **Isolated worktrees:** implement code changes in a dedicated worktree branched from the repo's default integration branch (detect from git/repo docs; never assume `main` vs `dev`). Never edit in the shared primary checkout.
- **Honest delegation & cost caps:** when subagents are requested, genuinely dispatch them and shut down idle ones. Cap self-review at 1 round (blockers/security only; at most 1 follow-up check if a blocker fix was non-trivial). Tier reviewer model by risk; run targeted tests mid-loop and the full suite only on final push.

## 6. Safety & Cleanup

- **Read-only live infra:** treat live clusters and production as read-only unless explicitly asked to mutate. Confirm before destructive ops, paid credit thresholds, or synthetic test writes in production.
- **Secrets & cleanup:** never print raw secrets; revoke temporary test keys and remove scratch resources/worktrees immediately when done.
- **Long tasks & OSS:** during QA/audits, log all findings to disk before fixing; security-audit third-party repos before local builds/installs.
