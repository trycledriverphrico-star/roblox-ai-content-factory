# Roblox Content Workflow Standard

Status: DRAFT / NOT RELEASED
Applies only to: ROBLOX CHALLENGE PH and this Roblox AI Content Factory repository/workstation.
Explicit exclusions: CORICH and every other unrelated project, repository, workspace, dataset, credential, and automation flow. Do not inspect, import, link, or modify them from this workstream.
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

## Roblox Content QA profile

Before a Roblox episode can pass QA, verify:
- episode identity: new original hero, distinct world/course/obstacles, and visible differences in the rendered MP4 across multiple scenes;
- fixed channel branding and approved visual identity;
- complete MP4 render, playable motion, correct 9:16 format, resolution, duration, and decode integrity;
- narration, music, and sound effects exist, are audible, balanced, and synchronized; human listening is required;
- captions are complete, readable, correctly timed, and synchronized;
- watermark check, platform-specific title/description/hashtags, and age-appropriate content;
- evidence is retained: artifact hash, render metadata, frame/contact-sheet review, audio QA notes, captions, and CI logs.

Automation may verify file presence, technical metadata, hashes, and configured similarity thresholds. It cannot independently certify semantic originality, storytelling quality, or whether audio sounds good; those require human review.

## Required task ledger fields

`project_id`, `work_item_id`, `stage`, `owner_or_department`, `dependencies`, `status`, `acceptance_criteria`, `evidence_refs`, `attempt_count`, `blockers`, `last_verified_at`, `approval_scope`.

Allowed statuses: `PENDING`, `IN_PROGRESS`, `PASS`, `FAIL`, `BLOCKED`, `MANUAL_ACTION_REQUIRED`, `APPROVED`, `RELEASED`.

## Roblox-only rollout rules

- This standard is a governance template, not proof that every external project is already connected or automated.
- Onboard each project by locating its actual repository/workspace and defining its QA profile.
- Start with non-destructive inspection and test runs. Do not modify production data or publish externally during onboarding.
- Enable automation only after a dry run proves the gates and evidence collection work.
- Keep release actions disabled by default.