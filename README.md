<p align="center">
  <img src="assets/banner.jpg" alt="agent-skills: teach your AI coding agent how you work">
</p>

<p align="center">
  <a href="https://skills.sh/isatanis/agent-skills"><img alt="skills.sh" src="https://skills.sh/b/isatanis/agent-skills?style=for-the-badge" height="28"></a>
  <img alt="Works with Cursor (Grok Build)" src="https://img.shields.io/badge/Cursor%20(Grok%20Build)-supported-0a0a0a.svg?style=for-the-badge&labelColor=000000" height="28">
  <img alt="Works with Claude Code" src="https://img.shields.io/badge/Claude%20Code-supported-0a0a0a.svg?style=for-the-badge&labelColor=000000" height="28">
</p>

# agent-skills

One install that teaches Cursor (Grok Build) and Claude Code how you work, in every repo.

You stop repeating the same instructions in every chat: test it locally before a PR, don't ask "should I continue?" on an obvious next step, don't send the Slack message, push back when the plan is overbuilt. The habits live here. Your model names, branch, and repos stay on your machine.

## Install

```bash
npx skills add isatanis/agent-skills -g -y
```

Then, once, in a Cursor (Grok Build) or Claude Code chat:

```text
/agent-onboard
```

That asks a few questions and writes `~/.config/agent-skills/local.md`. It also links the always-on rule into whichever of these it finds:

| App | Always-on rule | Your machine only |
|---|---|---|
| Cursor (Grok Build) | `~/.cursor/rules/agent-autonomy.mdc` | `~/.cursor/rules/agent-autonomy-local.mdc` |
| Claude Code | `~/.claude/rules/agent-autonomy.md` | `~/.claude/rules/agent-autonomy-local.md` |

Use `-g`. A project-only install would tie the global rule to one folder, and onboarding refuses that.

Browse the skills on [skills.sh](https://skills.sh/isatanis/agent-skills).

## Two layers

**1. A rule that is always on.** [`agent-autonomy.md`](skills/agent-onboard/agent-autonomy.md) is loaded in every session. It is short on purpose.

**2. Skills that load only when the task matches.** Saying "open a PR" or "review Sam's PR" pulls in that skill's steps. You can also call one by name, for example `/pre-pr-gate`.

```mermaid
flowchart LR
  Setup["/agent-onboard<br/>once per machine"] --> Rule["Every session<br/>agent-autonomy"]

  Rule --> Ship
  Rule --> Others["team-pr-review<br/>teammates' PRs"]
  Rule --> People["stakeholder-draft · weekly-update<br/>Slack, release notes, weekly Notion"]

  subgraph Ship ["Your own change"]
    direction LR
    RFC["rfc-lifecycle"] --> PR["pre-pr-gate"] --> Open["own-pr-shepherd"] --> Live["post-deploy-qa"]
  end
```

## What the always-on rule changes

| Without it | With it |
|---|---|
| Asks permission between obvious steps | Does the next step, and stops only when blocked, unsure, or about to publish something |
| Opens a PR because the unit tests passed | Runs the change locally and shows before vs. after |
| Builds the plan you sketched, even if it is too big | Objects before writing code |
| Reviews its own diff | Asks a separate reviewer before a PR, an RFC, or an external audit |
| Posts the Slack reply | Saves a draft and waits |
| Edits the checkout you already have open | Uses a separate worktree |
| Re-reviews and re-runs the full suite in a loop | One review pass for blockers, full suite once at the end |

Trivial one-line or docs-only edits skip the extra reviewer. Live clusters stay read-only unless you say otherwise. Temporary keys and scratch worktrees are removed when the task ends.

## Skills

### Set up

| Skill | You say | It does |
|---|---|---|
| [`agent-onboard`](skills/agent-onboard/SKILL.md) | "set this machine up" | Writes `local.md`, links the rule, and if `team-pr-review` is installed, asks which repos to watch |

### Ship your own work

| Skill | You say | It does |
|---|---|---|
| [`rfc-lifecycle`](skills/rfc-lifecycle/SKILL.md) | "write an RFC" | Checks the code first, measures locally, gets an independent review, and waits before publishing or answering comments |
| [`pre-pr-gate`](skills/pre-pr-gate/SKILL.md) | "open a PR" | Runs the changed path and records the response, then reviews, strips narrating comments, runs tests, and confirms before publishing |
| [`own-pr-shepherd`](skills/own-pr-shepherd/SKILL.md) | "address the review" | Only your already-open PRs: fixes real comments, pushes back on weak ones, rebases a stack, prints the merge order |
| [`post-deploy-qa`](skills/post-deploy-qa/SKILL.md) | "check the deploy" | Walks the real user path, keeps test tokens out of the chat, writes findings to disk, then deletes the test keys |

### Other people

| Skill | You say | It does |
|---|---|---|
| [`team-pr-review`](skills/team-pr-review/SKILL.md) | "review their PR" | Reviews teammates against the PR description, comments only with a repro, re-checks fixes, and approves when they hold |
| [`stakeholder-draft`](skills/stakeholder-draft/SKILL.md) | "reply in Slack" | Checks the claim in code, matches the reader, and saves a draft. It does not send |
| [`weekly-update`](skills/weekly-update/SKILL.md) | `/weekly-update` | Turns a week of GitHub PRs, reviews, and optional Notion RFCs into your outcome-focused section on the team's weekly Notion page (draft first, waits before writing) |

`pre-pr-gate` is for a PR that does not exist yet. `own-pr-shepherd` is for yours that are already open. `team-pr-review` is for someone else's.

## What stays on your machine

The git repo has no company names, repo names, or model slugs. Onboarding writes local config files, and none of them are committed:

| File | Holds |
|---|---|
| `~/.config/agent-skills/local.md` | Models, default branch, sibling repos, docs/issue/chat tools, language |
| `~/.config/team-pr-review/config.json` | Which repos to review, where they are cloned, how to test them, which CI jobs matter |
| `~/.config/weekly-update/config.json` | Display name, work GitHub orgs, extra repos, Notion weekly & optional RFC databases, issue-tracker links |

`local.md` looks like this:

```markdown
---
description: Machine- and workspace-specific agent overrides (generated by agent-onboard)
alwaysApply: true
---

# Local Agent Overrides

## Subagent Models
- Code writing / fixing: `<model>`
- Local E2E validation: `<model>` (fallback: `<model>`)
- High-risk review: `<model>`
- Routine review / lightweight: `<model>`

## Workspace Git & Worktrees
- Default integration branch: `<branch>`

## Sibling & Infra Repos
- `<repo>`: `<role>`

## External Tools & Language
- Docs/RFCs: `<tool>` | Issues: `<tool>` | Chat: `<tool> (draft-only)`
```

## Update

```bash
npx skills update -g
```

The always-on rule is a symlink into the installed `agent-onboard` skill, so this updates the rule too. `local.md` and the per-skill local configs are left alone.

## Edit the skills yourself

```bash
git clone https://github.com/isatanis/agent-skills.git
cd agent-skills
./install.sh
```

`install.sh` symlinks this clone into `~/.agents/skills/` (and `~/.claude/skills/` when Claude Code is installed), so a save is live. If a copied skill folder is already there, it is backed up under `~/.config/agent-skills/backups/<timestamp>/` first (outside the skill discovery folders).

```text
agent-skills/
├── install.sh
├── assets/banner.jpg
└── skills/
    ├── agent-onboard/
    │   ├── SKILL.md
    │   └── agent-autonomy.md    # the always-on rule
    ├── pre-pr-gate/
    ├── own-pr-shepherd/
    ├── rfc-lifecycle/
    ├── post-deploy-qa/
    ├── stakeholder-draft/
    ├── team-pr-review/          # skill, references, and scripts
    └── weekly-update/           # skill and onboarding script
```
