# Universal Project Workflow Standard

Status: DRAFT / NOT RELEASED
Applies to: every project onboarded to the project-workflow system.
Release authority: project owner only.

## Mandatory pipeline

1. **Register** — identify project, owner, repository/workspace, deliverables, dependencies, budget limits, and approval authority.
2. **Inspect** — scan the complete workspace; inventory files/assets; detect missing inputs, broken links, duplicate/stale outputs, secrets, licensing risks, and unfinished work.
3. **Plan** — create a task ledger with dependencies, acceptance criteria, evidence required, and rollback-safe checkpoints.
4. **Build** — execute tasks in dependency order; preserve known-good outputs; do not overwrite approved assets without versioning.
5. **Automated tests** — run project-specific unit, integration, build, format, security, and workflow checks where applicable.
6. **Quality assurance** — verify deliverables against project-specific criteria. Missing evidence is BLOCKED, never PASS.
7. **Correct and retest** — create actionable defect tasks, assign the responsible workstream, fix, and rerun affected checks plus regression tests.
8. **Human review** — require explicit owner review for subjective quality, correctness, accessibility, originality, audio/visual quality, or other checks that automation cannot prove.
9. **Release gate** — default status is DRAFT_ONLY / NOT_PUBLISHED. No merge to protected/default branch, public upload, publishing, scheduling, deployment, payment, or external distribution without separate explicit owner approval for the exact artifact and destination.
10. **Monitor** — after an approved release only, inspect errors, feedback, analytics, and operational health.
11. **Improve** — convert verified findings into prioritized tasks and regression tests for the next cycle.

## Fail-closed rules

- Any failed, missing, stale, or unverifiable required check blocks progression.
- Never label a deliverable READY, APPROVED, or RELEASED without evidence for every required gate.
- Separate machine-verifiable checks from human-review checks.
- Preserve logs, test results, artifact hashes, screenshots/contact sheets, and QA reports as evidence.
- Retries must be bounded and must not silently bypass a failing gate.
- Do not invent assets, data, permissions, approvals, or successful outcomes.
- Keep credentials and private data out of logs and generated artifacts.
- Respect the project's budget, licensing, privacy, platform, and age/safety constraints.

## Project-specific QA profiles

Each onboarded project must define its own profile before automation is enabled:
- software/app: build, tests, dependency/security scan, data integrity, device/browser checks, backup/rollback;
- video/content: originality, script/facts, render/decode, aspect ratio, audio, captions, watermark, metadata, platform compliance;
- creative/design: source assets, dimensions, legibility, accessibility, originality, export integrity;
- research/documentation: source quality, citations, factual checks, completeness, privacy.

## Required task ledger fields

`project_id`, `work_item_id`, `stage`, `owner_or_department`, `dependencies`, `status`, `acceptance_criteria`, `evidence_refs`, `attempt_count`, `blockers`, `last_verified_at`, `approval_scope`.

Allowed statuses: `PENDING`, `IN_PROGRESS`, `PASS`, `FAIL`, `BLOCKED`, `MANUAL_ACTION_REQUIRED`, `APPROVED`, `RELEASED`.

## Rollout rules

- This standard is a governance template, not proof that every external project is already connected or automated.
- Onboard each project by locating its actual repository/workspace and defining its QA profile.
- Start with non-destructive inspection and test runs. Do not modify production data or publish externally during onboarding.
- Enable automation only after a dry run proves the gates and evidence collection work.
- Keep release actions disabled by default.