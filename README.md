<p align="center">
  <img src="assets/banner.jpg" alt="agent-skills: teach your AI coding agent how you work">
</p>

<p align="center">
  <a href="https://skills.sh/isatanis/agent-skills"><img alt="skills.sh" src="https://skills.sh/b/isatanis/agent-skills?style=for-the-badge" height="28"></a>
  <img alt="Works with Cursor" src="https://img.shields.io/badge/Cursor-supported-0a0a0a.svg?style=for-the-badge&labelColor=000000" height="28">
  <img alt="Works with Claude Code" src="https://img.shields.io/badge/Claude%20Code-supported-0a0a0a.svg?style=for-the-badge&labelColor=000000" height="28">
</p>

# agent-skills

Portable engineering rules and workflow skills for AI coding agents (**Cursor**, **Claude Code**, and any harness that reads `SKILL.md`).

Instead of repeating *"don't ask me on every step"*, *"test it locally first"*, *"don't send that Slack message"*, or *"stop overengineering"* in every new chat, install this once and carry your engineering standards across every repo.

## How it works

```mermaid
flowchart LR
    Setup["1-time setup<br/>/agent-onboard"] -.->|"wires global rule<br/>+ local.md"| Rules

    subgraph AlwaysOn ["Always-On Rule (~840 tok / session)"]
        Rules["agent-autonomy.md<br/>Act don't ask · Prove locally<br/>Push back · Draft-only comms"]
    end

    subgraph Workflows ["On-Demand Workflow Skills (loaded only when needed)"]
        RFC["rfc-lifecycle<br/>Research & RFCs"]
        Gate["pre-pr-gate<br/>Before opening a PR"]
        Shepherd["own-pr-shepherd<br/>Manage open/stacked PRs"]
        QA["post-deploy-qa<br/>Live E2E checks"]
        Comms["stakeholder-draft<br/>Slack & exec updates"]
    end

    RFC --> Gate --> Shepherd --> QA
    Rules -.-> Workflows
    Shepherd -.-> Comms
```

Nothing here is tied to a company, repo, or model. Machine- and team-specific settings (model names, default branch, sibling repos, tools) stay in `~/.config/agent-skills/local.md` and never get committed.

## What `agent-autonomy` actually does

[`agent-autonomy.md`](skills/agent-onboard/agent-autonomy.md) is the **always-on standing rule** loaded automatically in every Cursor and Claude Code session. Here is what concretely changes in your day-to-day workflow:

- **No more "should I continue?" loops:** executes clear next steps automatically and stops only when done, genuinely blocked, or hitting an approval gate.
- **No more unverified PRs or RFCs:** requires checking real code/live configs and running local end-to-end validation (with before-vs-after proof) instead of relying on mocked unit tests or guesswork.
- **Pushes back instead of rubber-stamping:** speaks up *before* building flawed premises, weak review nits, or overengineered multi-phase designs.
- **Built-in second pair of eyes:** dispatches a fresh independent reviewer subagent before opening PRs, publishing RFCs, or sending external audits — never trusts self-review.
- **Safe by default around humans & production:** Slack messages are always **draft-only**, shared docs/pushback replies wait for your approval, live infra defaults to **read-only**, and temporary test keys/worktrees get cleaned up immediately.
- **Isolated & cost-conscious:** writes code in dedicated git worktrees (never your primary checkout), caps self-review at 1 round (blockers & security only), and runs targeted tests mid-loop with the full suite only on final push.

The rule plus all six skill descriptions add only **~1,300 tokens** per session (~0.6% of a 200K context window). Full skill bodies load only when triggered.

## Install

```bash
npx skills add isatanis/agent-skills -g -y
```

You can also browse the skills on [skills.sh](https://skills.sh/isatanis/agent-skills).

Then, in a Cursor or Claude Code chat, run the onboarding skill once:

```text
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

| Skill | Use when | What it gives you |
|---|---|---|
| [`agent-onboard`](skills/agent-onboard/SKILL.md) | Setting up a new machine or project | Links `agent-autonomy` into Cursor/Claude Code and generates your `local.md` overrides in 5 questions |
| [`pre-pr-gate`](skills/pre-pr-gate/SKILL.md) | About to open a **new** PR | Verifies scope, validates locally with before/after evidence, runs 1 independent review, strips AI comment slop from the diff, runs the full test suite, and confirms before publishing |
| [`own-pr-shepherd`](skills/own-pr-shepherd/SKILL.md) | Managing your **already-open** or stacked PRs | Sweeps only your PRs, triages review comments critically (fixes real bugs, drafts pushback on weak nits), fixes CI/conflicts, rebases bottom-up, and prints exact merge order |
| [`rfc-lifecycle`](skills/rfc-lifecycle/SKILL.md) | Researching a design or writing/updating an RFC | Verifies assumptions in code & sibling repos, runs local evals first, gets an independent audit, checks RFC numbering, and holds replies to reviewers until you approve |
| [`stakeholder-draft`](skills/stakeholder-draft/SKILL.md) | Replying in Slack, writing release notes, or messaging PMs/execs | Fact-checks against code/config, matches tone and length to the reader, and **always saves as a draft** |
| [`post-deploy-qa`](skills/post-deploy-qa/SKILL.md) | Verifying a deploy or release | Tests end-to-end like a real consumer, keeps temporary dev/staging tokens out of model context, logs every finding to `~/.config/agent-skills/qa/` before fixing, and cleans up/revokes keys |
| [`team-pr-review`](skills/team-pr-review/SKILL.md) | Reviewing a teammate's PR, or checking whether review fixes landed | Reviews against the PR description, proves every finding with a repro, re-checks fixes, and approves only when they hold. Watched repos live in your local config, filled in on first run |

Skills trigger automatically from their descriptions. You can also call them directly by name, for example `/pre-pr-gate`.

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

`install.sh` symlinks every skill into `~/.agents/skills/` (and `~/.claude/skills/` if Claude Code is installed), links the global rule into Cursor and Claude Code, and links `local.md` if it exists. Edits in the clone take effect right away. If an existing non-symlink skill folder is in the way, the installer backs it up to `<name>.bak.<timestamp>` before creating the symlink.

## Repository layout

```text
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
    ├── stakeholder-draft/SKILL.md
    └── team-pr-review/
        ├── SKILL.md
        ├── references/          # worker, posting, config schema
        └── scripts/             # sweep, delta check, onboard
```
