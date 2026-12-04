---
name: stakeholder-draft
description: >-
  Draft short, polite, audience-calibrated external messages (Slack, email,
  release notes, stakeholder replies) backed by verified code/config facts.
  Always saves as a draft or returns pasteable text — never sends directly.
  Use when asked to reply to a Slack thread, write a release note, message a
  teammate/PM/exec, or summarize an investigation for others.
---

# Stakeholder Draft

Write concise, accurate, human-sounding external messages without ever sending them automatically.

## 1. Verify Facts Before Writing

- Read the referenced Slack thread, ticket, PRs, or release diff completely.
- Double-check every technical claim against live code or live config — never guess or repeat an unverified assumption in an external message.
- Separate:
  1. Confirmed facts / outcomes (safe to share)
  2. Internal-only gaps, half-baked doubts, or blame (keep out of external messages; put in a separate private note only if requested)

Done when: every claim in the planned message is verified.

## 2. Calibrate to the Audience

Match length and detail to who is reading:
- **PM / Leadership / Broad team:** outcomes, impact, timeline, and blockers only — no file names, internal flags, or engineering minutiae.
- **Engineers / SRE:** crisp technical delta, concrete links/PRs, and exact action needed.

Tone rules (always):
- Short, scannable, natural greeting when appropriate.
- Polite, constructive, zero finger-pointing, zero defensive or preachy phrasing.
- No unsolicited personal opinions.

Done when: the draft is concise, jargon-free for its audience, and strictly factual.

## 3. Save as Draft Only (Hard Rule)

- **Slack:** always use the draft tool (never send directly to a channel or DM) unless the user explicitly says "send it now".
- **Notion / Confluence / Email / PR comments:** return clean pasteable text and wait for approval before posting.

Done when: draft is saved (or pasteable text shown) with zero unapproved external sends.

## Common Mistakes

| Mistake | Fix |
|---|---|
| Sending directly to Slack | Always create a draft |
| Dumping engineering detail on PMs/execs | Lead with outcomes in 3–5 short lines |
| Sounding preachy or blaming another team | State facts neutrally and constructively |
| Leaking internal gaps into partner docs | Strip internal-only caveats before sharing |
