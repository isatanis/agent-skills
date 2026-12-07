---
name: stakeholder-draft
description: >-
  Use when replying in Slack, writing release notes, or messaging PMs/execs/
  teammates. Verifies facts in code, tunes tone to audience, saves draft only.
---

# Stakeholder Draft

Write concise, accurate, human-sounding external messages without ever sending them automatically.

## 1. Verify Facts Before Writing

- Read the referenced Slack thread, ticket, PRs, or release diff completely.
- Double-check technical claims against live code or live config — never guess.
- Separate:
  1. Confirmed facts / outcomes (safe to share)
  2. Internal-only gaps, half-baked doubts, or blame (exclude from external messages; keep in a separate private note only if requested)

Done when: every claim in the planned message is verified.

## 2. Calibrate to the Audience

- **PM / Leadership / Broad team:** outcomes, impact, timeline, and blockers in 3–5 short lines — no file names, internal flags, or engineering minutiae.
- **Engineers / SRE:** crisp technical delta, concrete links/PRs, and exact action needed.

Tone: short, scannable, natural greeting when appropriate, polite, constructive, zero finger-pointing, zero unsolicited opinions. See [samples.md](samples.md) for concrete PM vs. engineer tone examples.

Done when: draft is concise, jargon-free for its audience, and strictly factual.

## 3. Save as Draft Only (Hard Rule)

- **Slack:** always use the draft tool unless the user explicitly says "send it now".
- **Notion / Confluence / Email / PR comments:** return clean pasteable text and wait for approval before posting.

Done when: draft is saved (or pasteable text shown) with zero unapproved external sends.
