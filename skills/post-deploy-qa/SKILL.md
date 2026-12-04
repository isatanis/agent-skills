---
name: post-deploy-qa
description: >-
  End-to-end live or staging verification as a real consumer: read-only rollout
  check, self-service temporary test credentials, full API/UI walkthrough,
  persistent findings log before any fixes, and mandatory cleanup/key revocation.
  Use when verifying a deploy, QA-ing a release, or proving a ticket will not
  bounce back.
---

# Post-Deploy Consumer QA

Verify deployed changes end-to-end the exact way a real user or API consumer experiences them, so tickets do not bounce back.

## 1. Read-Only Rollout Check

- Confirm the target environment and deployed version/image/commit using **read-only** commands (`kubectl get/logs`, health endpoints, version APIs).
- Never mutate live clusters or shared environments unless explicitly instructed.

Done when: target environment and active build/version are confirmed.

## 2. Self-Service Test Credentials (Clean & Masked)

- If authentication is needed, create a scoped temporary test user/org/API key yourself rather than asking the user to run manual commands.
- **Never print raw secrets or full API keys** in logs, files, or chat (mask them).
- Ask before making any call with material paid credit/cost impact.

Done when: working scoped test credentials exist and are tracked for revocation.

## 3. Walk the Full Consumer Journey (Discover First, Fix Later)

- Test the full path end-to-end (real API calls and/or browser UI), including the exact repro from the ticket plus 1–2 adjacent flows.
- **Separate discovery from mutation:** do **not** stop on the first bug to start coding a fix. Finish checking the entire surface first.
- Write every finding (repro steps, expected vs. actual, endpoint/screen, severity) to a durable local markdown file (e.g. `tmp/qa-findings-<date>.md` outside git tracking) so nothing is lost across compaction.

Done when: all planned flows are executed and every finding is persisted to disk.

## 4. Mandatory Cleanup & Key Revocation

Before finishing (whether PASS or FAIL):
- **Revoke** every temporary API key and delete test users/orgs/collections/scratch data created during QA.
- Confirm cleanup succeeded with a read check.

Done when: zero temporary credentials or test artifacts remain in the environment.

## STOP

Report: environment + build verified, pass/fail summary per flow, path to the findings file (if any), and explicit confirmation that all temporary credentials/resources were revoked and cleaned up.
