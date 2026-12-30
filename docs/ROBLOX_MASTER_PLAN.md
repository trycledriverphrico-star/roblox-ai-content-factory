# ROBLOX CHALLENGE PH — Master Plan

**Scope:** Roblox short-form content production only. This plan does not include or connect any unrelated project.

**Channel identity**
- Brand: ROBLOX CHALLENGE PH
- Tagline: PLAY • JUMP • WIN
- Style: Gaming • Challenges • Fun
- Visual palette: navy, purple, cyan, white; Bangers-style display typography
- Formats: vertical 9:16 for YouTube Shorts, Facebook Reels, and TikTok
- Narration: consistent English female narrator
- Every episode must have a genuinely original hero, world, course, and obstacles. Recoloring or reusing a prior episode is not sufficient.

## 1. Main target

Build one dependable, mostly hands-off automated production line so Roblox episodes can be created faster with minimal manual work. The creator should only need to review the finished preview and explicitly approve any public release.

**Target workflow**

1. Capture topic/trend ideas and record source/evidence.
2. Generate and validate an episode concept, story, and script.
3. Design a new episode-specific hero, world, course, and obstacles.
4. Create scene plans, camera direction, and motion cues.
5. Generate narration using the established female English voice; create original music and sound effects.
6. Generate timed captions and platform-specific metadata/hashtags.
7. Render the complete vertical MP4 and thumbnail assets.
8. Run automated technical QA on files, video/audio streams, dimensions, duration, captions, branding, and episode identity metadata.
9. Compare against approved previous episodes; flag suspected reuse or insufficient visual difference.
10. Produce a creator-review package with preview, QA report, captions, metadata, and checklist.
11. If an automated check fails, diagnose, make a bounded safe correction, and rerun the affected checks.
12. Stop at human review. The creator watches/listens to the actual preview and approves or requests changes.
13. Only after separate explicit approval for the exact episode and destination may a release action be considered.
14. After release, enter real platform metrics and use them to improve future topics, hooks, pacing, and packaging.

## 2. Automation principles

- Automate repeatable production, validation, packaging, and reporting wherever technically reliable.
- Use deterministic local/free tooling where practical; avoid unnecessary paid credits and duplicate manual editing.
- Use no more than two AI calls per episode by default: one producer/generator pass and one auditor pass. Any exception must be justified by a measurable quality need.
- Keep an episode task ledger with dependencies, status, attempt count, outputs, logs, and evidence.
- Never mark a task passed because it was merely attempted. Verify its actual outputs.
- Use bounded retries; after the retry limit, mark BLOCKED and report the exact failing check.
- Keep machine-verifiable checks separate from checks that require human eyes/ears.
- Preserve test results, QA reports, artifact hashes, and relevant preview evidence.
- Protect credentials and personal information; never commit API keys or tokens.
- Use only original or properly licensed assets, audio, and footage.
- Maintain broad-audience, family-friendly Roblox content.

## 3. Fail-closed QA and approval states

Required state model:
- `IN_PROGRESS`: production tasks are running.
- `BLOCKED`: a required task failed or evidence is missing.
- `AUTOMATED_QA_PASSED`: all configured machine checks passed.
- `AWAITING_CREATOR_REVIEW`: preview and review package are ready; human review is outstanding.
- `CHANGES_REQUESTED`: creator requested revisions.
- `APPROVED_FOR_RELEASE`: creator approved this exact artifact and specified destination.
- `RELEASED`: release was performed and verified.

Missing, stale, ambiguous, or unverifiable evidence must block progression. Automated QA passing is not the same as creator approval.

Human review must cover:
- Actual full-video playback and motion quality.
- New hero and positive channel-consistent expression.
- Genuinely new world/course/obstacles versus previous approved episodes.
- Narration pronunciation, consistency, volume, and mix.
- Music/SFX balance and synchronization.
- Caption accuracy, readability, and timing.
- Branding, watermark, thumbnail, title, description, hashtags, and platform fit.

## 4. Release safety

Default every output to `DRAFT_ONLY / NOT_PUBLISHED`. No automatic public upload, scheduling, publishing, merging, deployment, payment, or external distribution. A separate, explicit creator approval is required for the exact artifact and destination. A preview approval applies only to that exact preview/version and does not approve a different render or public release.

## 5. Performance improvement loop

After a creator-approved release, record real metrics from YouTube, Facebook, and TikTok dashboards. Keep missing metrics blank; never invent or infer platform results. Review views, retention/watch time where available, engagement, follows/subscribers, and packaging performance. Use the evidence to recommend the next experiments while preserving the channel's identity and narrator.

## 6. Current implementation baseline (verified on 2026-12-30)

The repository already contains a dependency-aware episode command center and registered production departments for story, script, assets, camera, voice, captions, audio, thumbnail, render, and QA. GitHub Actions includes Python tests, Godot smoke tests, and an end-to-end episode workflow. The CI run associated with the universal workflow commit showed:
- Python Tests: SUCCESS.
- Godot Smoke Tests: SUCCESS.
- Episode End-to-End: still running at last inspection; its software-render pipeline job completed with a failure because the QA gate returned `BLOCKED_FOR_CREATOR_REVIEW`. The separate Godot render job was still running.
- The failed pipeline log showed production departments through render completed, but QA deliberately blocked the release path because creator review evidence was absent. No creator-review package was released and no publishing occurred.

This is a real integration issue to refine: automated technical QA should report its own pass/fail result separately from the human-review hold. A human-review hold must not be misreported as a technical production defect, while it must continue to block release.

## 7. Next engineering milestones

1. **Separate QA outcomes:** return a successful automated QA result when machine checks pass, while recording `AWAITING_CREATOR_REVIEW` as a distinct human gate. Ensure no release step can proceed until explicit approval.
2. **Reliable review bundle:** upload CI preview artifacts for private creator review, together with QA report, captions, metadata, and review checklist. Artifact upload is not public release.
3. **Full episode identity QA:** compare multiple frames/scenes with approved prior episodes and require semantic human confirmation for hero/world/course originality.
4. **Audio/caption QA:** verify actual audio streams, duration, levels, narration/music/SFX presence, caption timing and readability; retain human listening for pronunciation and mix quality.
5. **Automatic correction loop:** add bounded retry/remediation for deterministic failures; never auto-resolve subjective originality or creator-approval checks.
6. **One-command episode production:** provide a single safe command/trigger to create a fresh episode, run all ready departments, and return a review package.
7. **Three-platform metadata pack:** prepare platform-specific titles, descriptions, hashtags, and captions without connecting or publishing accounts.
8. **Analytics feedback:** create a metrics-entry process and evidence-based improvement report after real platform performance data exists.
9. **Operational verification:** test the full pipeline on a fresh episode, inspect the actual MP4 and audio, and confirm every gate and artifact before calling the system production-ready.

## 8. Definition of done

The automation target is met only when a fresh episode can run from approved brief to a complete, technically verified creator-review bundle with one controlled workflow, reproducible evidence, bounded automatic fixes, and a clear human approval gate. No episode is called ready until its actual video/audio and required review evidence have been inspected. Public release remains separately controlled by the creator.


## 9. Episode-to-episode creative variety (mandatory)

- Every new episode must generate a fresh hero identity and visible 3D silhouette changes, not merely a palette swap. Vary face proportions, hair shape, headwear, outfit silhouette, skin tone, and a visible accessory set (for example a crystal pack, short cape, shoulder companion, or tool belt) while retaining a friendly smile and channel identity.
- Story beats must contain at least four distinct activity types when the runtime permits. Examples include exploring, collecting objects, interacting with machinery, solving a puzzle, climbing, riding a lift, sliding, gliding, helping a character, or discovering a secret.
- Repeated platform jumping is optional and must not be the default action loop. The renderer must follow the scene's activity/motion cues and visibly change the hero's pose and action between scenes.
- QA must fail if the script's scene list is effectively a repeated jump sequence or if the generated hero profile lacks episode-specific identity and accessory geometry. Human review still confirms semantic originality from the actual rendered preview.
- A new story template is not proof of a completed visual result. Rerun the full Godot render, inspect multiple frames, and compare against previous approved episodes before presenting the new preview as ready.
