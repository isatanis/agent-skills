---
name: post-deploy-qa
description: >-
  Use when verifying a deploy, QA-ing a release, or proving a ticket will not
  bounce back. Runs E2E consumer checks, logs findings to disk, cleans up keys.
---

# Post-Deploy Consumer QA

Verify deployed changes end-to-end the exact way a real user or API consumer experiences them.

## 1. Read-Only Rollout Check

- Confirm target environment and active build/image/commit using **read-only** commands (`kubectl get/logs`, health/version endpoints).
- Never mutate live cluster infrastructure unless explicitly instructed.

Done when: target environment and active version are confirmed.

## 2. Self-Service Test Credentials (Clean & Masked)

- On **dev/staging**, create scoped, reversible synthetic test credentials/users/keys yourself rather than asking the user to run manual commands.
- On **production**, ask explicit confirmation before creating synthetic users, keys, or records.
- **Never print raw secrets or full API keys** (always mask). Confirm before any call with material paid credit cost.

Done when: working scoped test credentials exist and are tracked for revocation.

## 3. Walk the Full Consumer Journey (Discover First, Fix Later)

- Test the full path end-to-end (real API calls and/or browser UI), covering the ticket repro plus 1–2 adjacent flows.
- **Separate discovery from mutation:** finish checking the entire surface before starting fixes.
- Write every finding (repro steps, expected vs. actual, endpoint/screen, severity) to `/tmp/qa-findings-<date>.md` (outside any git repo) so nothing is lost across compaction.

Done when: all planned flows are executed and every finding is persisted to `/tmp/qa-findings-<date>.md`.

## 4. Mandatory Cleanup & Key Revocation

Before finishing (PASS or FAIL):
- **Revoke** every temporary API key and delete all synthetic users/orgs/collections/scratch data created during QA.
- Confirm cleanup succeeded with a read check.

Done when: zero temporary credentials or test artifacts remain.

## STOP

Report: environment + build verified, pass/fail per flow, findings file path (if any), and explicit confirmation that all temporary credentials/resources were revoked and cleaned up.
