---
name: rfc-lifecycle
description: >-
  Use when researching a design, writing/updating an RFC, or triaging RFC
  comments. Verifies code/evals locally, runs independent audit, holds replies.
---

# RFC Lifecycle

Ground every architectural proposal in verified code and measured local evidence — never assumptions.

## 1. Verify Code & Sibling Repos First

- Inspect the codebase **and** relevant sibling/shared repos directly; never trust stale comments or memory for "known limitations."
- Propose the simplest domain-agnostic design; cut unnecessary phases and single-dataset hacks.
- If the premise itself is flawed or overengineered, push back *before* drafting the RFC.

Done when: every technical assumption is verified against real code/configs.

## 2. Validate Locally With Real Data / Evals

When a local experiment is feasible, run it before publishing:
- Execute a scoped prototype, benchmark, or eval on real representative data.
- Produce a clear **before vs. after** table (quality, latency, cost, or complexity) with reproducible commands/inputs.

Done when: measured local evidence supports the direction (or disproves it early).

## 3. Independent Assumption Audit

- Dispatch one fresh reviewer subagent to audit the draft for false code assumptions, missing edge cases, overengineering, and unverified claims.
- Fix real gaps; ignore cosmetic bikeshedding.

Done when: independent review finds no false technical assumptions.

## 4. Preview & Publish Safely

- If publishing to an RFC index (Notion/Confluence), fetch the index first to confirm the next unused RFC number and page conventions.
- Write the RFC in **English**, concise and evidence-first (Summary, Motivation, Measured Evidence, Proposed Design, Alternatives Cut, Open Questions).
- **Preview and get explicit approval before publishing or editing a shared RFC.** If announcing in Slack, save as a **draft** only.

Done when: approved RFC is published with the right number and embedded evidence.

## 5. Triage Review Comments Critically (Hold Before Replying)

1. List every reviewer comment concisely with your honest verdict: **valid (adopt)**, **partially valid (narrow)**, or **push back (why)**.
2. **STOP and wait for approval** before editing the RFC or posting replies.
3. On approval: update the RFC, **reply explicitly to every reviewer thread**, and update RFC `Status` once implementation ships.

Done when: every comment has an approved resolution and explicit thread reply, and status reflects reality.
