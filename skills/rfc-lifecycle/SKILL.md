---
name: rfc-lifecycle
description: >-
  Evidence-backed research and RFC lifecycle: verify assumptions in code and
  sibling repos, validate locally with evals/real data before proposing, run an
  independent plan review, check existing RFC numbering, publish, and critically
  triage reviewer comments before replying or updating. Use when researching a
  design, writing or updating an RFC, or addressing RFC review comments.
---

# RFC Lifecycle

Ground every architectural proposal in verified code and measured local evidence — never assumptions or unverified claims.

## 1. Verify Code & Sibling Repos First

Before designing anything:
- Inspect the actual codebase **and** any relevant sibling/shared library repos directly. Never trust stale code comments or memory for "known limitations."
- Identify the simplest, domain-agnostic solution. Actively cut unnecessary phases and avoid overfitting to a single customer or sample dataset.
- If the premise itself looks flawed or overengineered, push back and tell the user *before* writing the RFC.

Done when: every technical assumption is verified against real code/configs.

## 2. Validate Locally With Real Data / Evals

Do not publish an RFC built on pure theory when a local experiment is feasible:
- Run a scoped local prototype, benchmark, or eval on real representative data.
- Produce a clear **before vs. after** comparison (quality, latency, cost, or complexity trade-off).
- Record exact commands/inputs so reviewers can trust and reproduce the numbers.

Done when: measured local evidence supports the proposed direction (or disproves it early).

## 3. Independent Assumption Audit

Before publishing or sharing the RFC:
- Dispatch one fresh independent reviewer subagent to audit the draft for: false code assumptions, missing edge cases, overengineering, and unverified claims.
- Fix real gaps; ignore cosmetic bikeshedding.

Done when: independent review finds no false technical assumptions.

## 4. Publish Safely (Check Existing IDs First)

- If publishing to an RFC index (e.g. Notion/Confluence), fetch the index first to verify the next unused RFC number and match existing page conventions.
- Write the RFC in **English**, concise and evidence-first (Summary, Motivation, Measured Evidence, Proposed Design, Alternatives Cut, Open Questions).
- Preview or confirm before publishing if the user asked to review first. If announcing in Slack, create a **draft** only.

Done when: RFC is published with the right number and embedded evidence (or clean draft delivered).

## 5. Triage Review Comments Critically (Hold Before Replying)

When reviewers leave comments on the RFC:
1. List every comment concisely and give your honest technical verdict: **valid (adopt)**, **partially valid (narrow)**, or **push back (why)**.
2. **STOP and wait for user approval** before editing the RFC or posting replies.
3. On approval: update the RFC, **reply explicitly to every reviewer thread** (never edit silently without answering), and update the RFC's `Status` once implementation ships.

Done when: every comment has an approved resolution and explicit thread reply, and RFC status reflects reality.
