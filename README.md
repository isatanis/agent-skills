<p align="center">
  <img src="assets/banner.jpg" alt="agent-skills: teach your AI coding agent how you work">
</p>

<p align="center">
  <a href="https://skills.sh/isatanis/agent-skills"><img alt="skills.sh" src="https://img.shields.io/badge/skills.sh-isatanis%2Fagent--skills-0a0a0a.svg?style=for-the-badge&labelColor=000000" height="28"></a>
  <img alt="Works with Cursor" src="https://img.shields.io/badge/Cursor-supported-0a0a0a.svg?style=for-the-badge&labelColor=000000" height="28">
  <img alt="Works with Claude Code" src="https://img.shields.io/badge/Claude%20Code-supported-0a0a0a.svg?style=for-the-badge&labelColor=000000" height="28">
</p>

# agent-skills

Portable working rules and workflow skills for AI coding agents (Cursor, Claude Code, and any harness that reads `SKILL.md`).

The repo has two parts:

- **One always-on rule** (`agent-autonomy`): how the agent should work in any repo. It acts on clear next steps without asking, proves changes locally before opening PRs, gets an independent review, pushes back on overengineering, keeps external messages as drafts, and cleans up after itself.
- **Six on-demand skills**: step-by-step workflows that load only when the task matches (opening a PR, writing an RFC, drafting a Slack reply, and so on).

Nothing here is tied to a company, repo, or model. Machine-specific settings (model names, default branch, sibling repos, tools) live in a local file that never gets committed.

## Install

```bash
npx skills add isatanis/agent-skills -g -y
```

You can also browse the skills on [skills.sh](https://skills.sh/isatanis/agent-skills).

Then, in a Cursor or Claude Code chat, run the onboarding skill once:

```
/agent-onboard
```

It asks up to five questions, writes `~/.config/agent-skills/local.md`, and links the global rule into every harness it finds on the machine:

| Harness | Global rule | Local overrides |
|---|---|---|
| Cursor | `~/.cursor/rules/agent-autonomy.mdc` | `~/.cursor/rules/agent-autonomy-local.mdc` |
| Claude Code | `~/.claude/rules/agent-autonomy.md` | `~/.claude/rules/agent-autonomy-local.md` |

Install with `-g`. A project-scoped install would point the global rule at one repo's folder, and `agent-onboard` refuses to do that.

## Update

```bash
npx skills update -g
```

The global rule is a symlink into the installed `agent-onboard` skill folder, so updating the skills updates the rule too. Your `local.md` is never touched.

## Skills

| Skill | Use when | What it does |
|---|---|---|
| [`agent-onboard`](skills/agent-onboard/SKILL.md) | Setting up a new machine or project | Links the global rule and writes your local overrides |
| [`pre-pr-gate`](skills/pre-pr-gate/SKILL.md) | About to open a new PR | Checks scope, validates locally with before/after evidence, runs one independent review, cleans the diff, runs the full suite |
| [`own-pr-shepherd`](skills/own-pr-shepherd/SKILL.md) | Managing your already-open or stacked PRs | Triages review comments critically, fixes CI and conflicts, rebases bottom-up, reports merge order |
| [`rfc-lifecycle`](skills/rfc-lifecycle/SKILL.md) | Researching a design or writing an RFC | Verifies assumptions in code, runs local evals, gets an independent audit, holds replies to reviewers until you approve |
| [`stakeholder-draft`](skills/stakeholder-draft/SKILL.md) | Replying in Slack, writing release notes, messaging PMs or execs | Fact-checks against code, matches tone to the reader, saves as a draft only |
| [`post-deploy-qa`](skills/post-deploy-qa/SKILL.md) | Verifying a deploy or release | Tests end to end like a real consumer, logs every finding before fixing, revokes temporary keys |

Skills trigger automatically from their descriptions. You can also call them by name, for example `/pre-pr-gate`.

## The always-on rule

[`skills/agent-onboard/agent-autonomy.md`](skills/agent-onboard/agent-autonomy.md) is loaded in every session. Its six sections:

1. **Execution and scope:** act on clear steps, triage multi-item requests first, confirm the target before destructive commands, respect scope cuts.
2. **Evidence and design:** verify in code and live config, prove changes locally, push back early, prefer simple general designs, get an independent review.
3. **Workflow gates:** run `pre-pr-gate` before new PRs, split unrelated work, reply on every review thread.
4. **Communication:** chat in the user's language, write durable artifacts in English, never send Slack or edit shared docs without approval.
5. **Git, subagents and cost:** use isolated worktrees, actually dispatch subagents when asked, cap self-review at one round, run the full suite only on the final push.
6. **Safety and cleanup:** treat live infra as read-only, never print secrets, revoke temporary keys, log long-task findings to disk, audit third-party code before installing it.

The rule plus the six skill descriptions cost about 1,300 tokens per session. Skill bodies load only when used.

## Local overrides

`~/.config/agent-skills/local.md` holds what differs per machine or project. `agent-onboard` generates it; you can also edit it by hand:

```markdown
---
description: Machine- and workspace-specific agent overrides (generated by agent-onboard)
alwaysApply: true
---

# Local Agent Overrides

## Subagent Models
- Code writing / fixing: `<model>`
- High-risk review: `<model>`
- Routine review / lightweight: `<model>`
- Disallowed unless explicitly requested: `<models>`

## Workspace Git & Worktrees
- Default integration branch: `<branch>` (exceptions: `<list>`)

## Sibling & Infra Repos
- `<repo>`: `<role>`

## External Tools & Language
- Docs/RFCs: `<tool>` | Issues: `<tool>` | Chat: `<tool> (draft-only)`
```

## Developing locally

If you clone the repo to edit the skills, run the installer instead of `npx skills add`:

```bash
git clone https://github.com/isatanis/agent-skills.git
cd agent-skills
./install.sh
```

`install.sh` symlinks every skill into `~/.agents/skills/` (and `~/.claude/skills/` if Claude Code is installed), links the global rule into Cursor and Claude Code, and links `local.md` if it exists. Edits in the clone take effect right away. If a copied skill folder from an earlier `npx skills add` is in the way, the installer replaces it with the symlink.

## Repository layout

```
agent-skills/
├── install.sh                      # local-dev installer (symlinks)
├── assets/banner.jpg
└── skills/
    ├── agent-onboard/
    │   ├── SKILL.md
    │   └── agent-autonomy.md       # the always-on rule
    ├── own-pr-shepherd/SKILL.md
    ├── post-deploy-qa/SKILL.md
    ├── pre-pr-gate/SKILL.md
    ├── rfc-lifecycle/SKILL.md
    └── stakeholder-draft/SKILL.md
```
