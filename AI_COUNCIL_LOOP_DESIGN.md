# AI Council Loop — queue integration spec

## Roles
- Jolly: research, evidence collection and grading; no code edits.
- ChatGPT: build changes in isolated branch/worktree, attach diff and test evidence.
- Claude: independent adversarial review of correctness, security, alternatives and rollback.
- Deterministic verifier: assertions/tests/security/resource gates. It cannot be overridden by AI votes.
- Mayank: owner; approval gates for spending, live payments/customer traffic, real OTP/WhatsApp, external send/post, secrets, production release, destructive data changes and risky worker reload.

## Council protocol per cycle
1. Record problem, baseline and measurable acceptance criteria.
2. Present at least two alternatives, including the simplest/free path.
3. State chosen proposal, counterproposal, strongest objection and failure modes.
4. Rank evidence: primary docs/logs and reproducible tests above secondary sources and model opinion. Link evidence to commit/test; mark unknowns.
5. Compare correctness/security, robustness across retries/cold start, free-tier fit, maintainability/rollback, latency and confidence.
6. Decision packet includes owner, deadline, next safe action, verifier assertions and rollback.
7. Verdict accept/revise/reject/park. One builder revision and one reviewer recheck; unresolved disagreement parks for owner rather than endless looping.

## State machine
queued -> research -> council_packet -> building -> review -> verify -> accepted -> next_step_queued. Rejection -> revise (max one) -> park_review. Approval needed -> awaiting_mayank_approval. Resource cap -> parked_resource. Worker offline -> checkpointed_worker_offline. Cancel -> cancelled without destructive cleanup.

## Auto-next-step policy
After verifier acceptance, queue only the next safe internal task from approved project scope. Each task has owner, deadline and explicit next_action. No automatic spend, live user/money, external sends/posts, secret exposure, destructive DB work, production release or live-worker restart. If scope/evidence is unclear, park and ask Mayank.

## Hard verifier assertions
- Acceptance tests and integration tests green; unknown is not pass.
- Secret/PII scan clean; no birth/contact data, tokens or credential values in logs.
- Test mode only; webhook signature, idempotency and duplicate/retry tests.
- PDF privacy, ownership/entitlement checks, signed-link expiry.
- Free-tier budget/RAM, timeout/retry, cold start, backup/restore evidence.
- Actual hosted build/deploy URL and health verified from provider.
- Artifact/diff hash, test output and evidence refs persisted.
- Any failed assertion parks; council cannot waive verifier failure.

## 24/7 worker
Bounded jobs, atomic checkpoints, lease/heartbeat, max runtime/retries, jittered retry, parked/dead-letter queue, graceful pause/resume. Worker offline leaves checkpoint intact; resume checks code/config hashes and reruns verifier. Resource/credit ceiling pauses cleanly. Do not interrupt unrelated jobs; live worker reload needs separate owner-approved window and rollback.

## Approval ledger
Job id, proposal/review/verifier hashes, owner, deadline, decision, approval scope, timestamp, next action, external-action flags. No secrets or sensitive profile data. Approval binds to one artifact version and expires if its hash changes.

## Phased implementation
A. Safe local: schema, queue adapter, mocked Jolly/Claude, deterministic verifier, checkpoint/park/resume, CLI/status, tests; no live worker patch.
B. Provider integration via secured environment secrets only after owner approves; budget-capped and log-redacted.
C. Fictional isolated test: research -> build -> review -> assertions -> auto-next, plus pause/resume, reject and parked cases.
D. Staging integration only after staging E2E. Existing 24/7 worker reload requires explicit separate approval.

## Current status
Design only. Existing queue.json and queue_prototype.py are draft fixtures, not production. Worker runbook states live reload not executed. Do not claim council loop is running until adapter tests and staging E2E pass.
