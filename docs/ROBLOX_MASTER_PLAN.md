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


## 10. Daily Roblox demand intelligence (core operating blueprint)

The channel must be guided by what Roblox players are actively exploring now, not by a fixed loop of generic obby templates. Run a dated research pass before selecting each episode or weekly batch.

### Daily signal collection
1. **Roblox-native demand:** inspect Roblox Philippines charts and discovery surfaces (Trending, Most Engaging, Top Playing Now, and relevant genre/category lists where available). Record the exact date, device/region context, game/topic, visible movement or recurrence, and source URL. Check official Roblox newsroom, event announcements, and creator/developer updates for new features or seasonal moments.
2. **Short-form demand:** inspect public YouTube Shorts search/results and creator/topic signals, TikTok search/discovery and current trend pages, Instagram Reels/Professional Dashboard guidance when available, and Facebook Reels/original-creator guidance. Record recurring questions, story formats, audience comments, and visible topic momentum. Do not assume a trend on one platform transfers to another.
3. **Freshness and corroboration:** prefer current first-party sources and dated evidence. A topic is not labelled "daily demand" or "trending" based on one undated post, a single creator's claim, or an old chart snapshot. Seek at least two independent signals when practical; mark thin evidence as LOW CONFIDENCE.
4. **Audience feedback:** after actual releases, include the channel's own comments, retention, average view duration/percentage viewed, chose-to-view where available, shares, saves, and follows/subscribers. Separate platform reach from audience satisfaction. Never fabricate missing metrics.

### Research ledger and decision
For every candidate, store source URL, platform, date/time checked (Asia/Manila), evidence summary, audience question/need, confidence, possible originality risks, and a short concept pitch. Score each candidate 0–5 for:
- current Roblox/audience signal;
- clarity and strength of the first-two-second hook;
- visual/story novelty against our own recent episodes;
- activity variety and payoff;
- fit for short-form retention and comments;
- production feasibility with the current renderer.
Record originality/IP risk separately as LOW / REVIEW / BLOCK. Reject copied game assets, characters, logos, UI, maps, dialogue, music, or near-identical story beats. A high score never overrides an originality or safety block.

### Daily-to-episode workflow
1. Collect and timestamp signals.
2. Compare candidates and select one strongest concept plus one backup; explain why rejected candidates lost.
3. Convert the selected signal into an original Roblox-inspired story, not a recreation of a trending game.
4. Define a new hero silhouette, distinct world, props, interactions, and a clear story payoff. Include at least four different activity types where runtime permits; jumping is optional, not the default.
5. Create platform-specific opening hooks, captions, titles, descriptions, and comment prompts from the same original master episode. Keep claims accurate to what the rendered video actually shows.
6. Run production and fail-closed QA. If a required visual or action is unsupported by the renderer, mark it as a render gap and implement/test it before approval.
7. Present the actual preview and evidence bundle for creator review. Remain DRAFT_ONLY / NOT_PUBLISHED until separate approval for the exact artifact and destination.
8. After release approval and verified publication, feed real platform analytics and comment themes into the next research pass.

### Demand-to-content guardrails
- Do not chase every trend. Prefer durable player needs—discovery, collection, building, role-play, mystery, progression, cooperation, and surprising reveals—when supported by current evidence.
- Avoid repetitive obby-only stories, recycled heroes/worlds, misleading hooks, engagement bait, unsafe real-world challenges, and unlicensed trending audio.
- Keep the channel family-friendly and make the creative work visibly original.
- Treat charts and trend reports as directional evidence, not view guarantees. No system can promise a "viral" result.
- If current public signals cannot be checked, label the research snapshot STALE or UNVERIFIED and do not pretend the topic reflects today's demand.

### Operating cadence and deliverables
- **Before each production batch:** refresh the research ledger; do not rely on a stale trend snapshot.
- **For each selected episode:** retain a one-page concept brief, source evidence, rejected alternatives, scene/activity map, hero/world identity, platform packaging, and QA report.
- **After each approved release:** record available platform metrics at consistent age checkpoints (for example 24 hours and 7 days); compare like with like and avoid conclusions from tiny samples.
- **Weekly:** summarize which audience needs, hooks, story formats, and platform adaptations earned evidence-backed attention, and propose the next batch. No minimum daily posting quota is required; quality and verified demand take priority.


## 11. Viewer-first creative and platform packaging standard

For every episode, the opening frame must immediately show the story problem, an intriguing visual, or a meaningful action. Do not spend the first seconds on a logo card or empty setup. The opening line and image must make the same truthful promise as the episode payoff.

Optimize for people choosing to watch and staying through the story—not for vanity tactics. Review available platform signals such as chose-to-view/ignored, average view duration, average percentage viewed, completion/retention, meaningful comments, shares, saves, and follows. Use each platform's current, account-specific Best Practices or native creator guidance when accessible (including Instagram Professional Dashboard); record when guidance was checked and what action it recommends. Do not invent personalized recommendations when account insights are unavailable.

Use a few accurate, relevant hashtags only. Hashtag volume and daily posting frequency are not success targets. There is no forced daily-upload quota: publish cadence must follow sustainable production quality and evidence-backed audience interest. Keep metadata concise, truthful, and specific to the actual rendered story.

### Locked next episode creative brief — THE LAST WIND BEACON: SKY ISLAND RESCUE

- Hook: "This sky island is losing its light… can one explorer save it?"
- Scene 1: first frame reveals a sky island fading into darkness and the failing beacon; hero discovers/inspects the island map.
- Scene 2: hero searches distinct locations and collects three missing wind keys, with a clearly visible pickup for each.
- Scene 3: hero solves a symbol puzzle at the beacon console; show the symbols changing and the mechanism responding.
- Scene 4: hero rides a wind lift to the beacon platform; show a clear vertical lift journey rather than a repeated jump montage.
- Scene 5: beacon lights up and opens the secret sky garden; friendly cloud sprites appear and the hero celebrates.
- Each beat must be visible in the actual render, supported by distinct props, animation, camera framing, and sound/caption timing. Any unsupported beat is a BLOCKING render gap until implemented and tested.
- This brief is the selected original concept, not proof that its final animation already exists. The final MP4 must pass the normal visual, audio, caption, originality, and creator-review gates.


## 12. Sky Island Rescue implementation checkpoint (2026-12-30)

The selected episode has moved from storyboard-only planning into a renderer implementation pass:
- Story selection now recognizes "THE LAST WIND BEACON" and "SKY ISLAND RESCUE" titles as the sky-fortress theme.
- Narration is aligned to the approved five beats: fading-island hook, three wind keys, symbol puzzle, wind lift, and secret garden/cloud-sprite reveal.
- Activity labels are carried into the generated scene script for downstream rendering and QA.
- Godot sky-world code now includes procedural wind-key stations, a three-symbol console, an animated lift platform, a secret garden deck/flowers, opening garden gates, and friendly cloud-sprite characters revealed in the final beat.
- The Godot E2E workflow has been changed to render the named Sky Island Rescue episode and assert the required story sequence and renderer elements.

**Verification status:** code and workflow updates are committed, but no Actions run has yet been returned for the latest implementation commit. Do not call the new render tested, visually verified, or ready. Next gate is a fresh successful Godot E2E run, then inspection of the actual MP4 across all five beats, hero/world originality, audio, captions, and QA evidence.

All outputs remain DRAFT_ONLY / NOT_PUBLISHED. No merge, schedule, upload, or release is authorized by this checkpoint.

## 13. Mandatory incident response and rapid repair protocol

**This protocol applies every time any production, automation, CI, renderer, QA, artifact, or release-safety component encounters a problem.** The objective is to resolve deterministic software defects quickly, prevent repeat failures, and preserve the creator-approval and no-publication safeguards.

### Required response sequence

1. **Detect and record immediately.** Create or update an incident/task-ledger entry with a unique incident ID, timestamp (Asia/Manila), affected component, failing run/job, exact error and log excerpt, current commit, affected artifact IDs, severity, and whether any output may be stale or unsafe. Never rely on a chat-only note.
2. **Classify the failure.** Use at least: CODE_DEFECT, CONFIGURATION, DEPENDENCY/ENVIRONMENT, RESOURCE/TIMEOUT, STALE_ARTIFACT, TEST_GAP, CREATIVE/SEMANTIC_REVIEW, or RELEASE_SAFETY. Separate machine-detectable defects from subjective human-review findings.
3. **Trace root cause before patching.** Inspect the failing log and relevant source, dependency chain, recent commits, and related tests. Group related failures into one repair batch; do not make speculative changes or repeatedly patch symptoms.
4. **Choose the safest repair owner/action.** The workstation automation/engineering role owns deterministic, reversible, in-scope code/config/test repairs. Use the existing draft PR branch. Do not change the base branch, merge, publish, schedule, upload publicly, or disable any gate. Escalate ambiguous, destructive, security-sensitive, cost-incurring, or scope-changing decisions to the creator.
5. **Patch once as a coherent batch.** Fix all confirmed related root causes together. Add or update a regression test for every reproducible defect. Keep changes small, reviewable, and episode-independent where practical; prefer reusable modules and configuration over duplicated one-off fixes.
6. **Run targeted checks first.** Execute the narrow tests for each changed component and relevant dependency checks. Run independent safe tests in parallel when possible. Do not start an expensive full render while prerequisite tests are failing.
7. **Run one integrated verification after targeted checks pass.** Trigger the required end-to-end workflow/render once on the exact latest commit. Confirm the run SHA matches the branch head, inspect all jobs and logs, and retrieve the resulting artifact. Do not treat a queued or running job as a pass.
8. **Verify actual outputs, not just exit codes.** Check artifact existence, non-zero size, SHA-256, media streams/duration/dimensions, QA report, captions and metadata. For visual/audio/semantic requirements, inspect the actual rendered video and listen to the audio; automated checks or contact sheets alone cannot prove full motion, intelligibility, originality, or creative quality.
9. **Bound automatic retries and remediation.** Default to no more than two attempts per task/incident unless a documented component-specific limit is stricter. Never loop indefinitely. A retry must follow a new diagnosis or a verified correction; do not rerun an unchanged failing job repeatedly. When the limit is reached, mark BLOCKED, preserve evidence, and state the exact next action/owner.
10. **Close with evidence and prevent recurrence.** Record root cause, files/commits changed, regression tests, targeted-test results, integrated run IDs and conclusions, artifact IDs/hashes, remaining human checks, and prevention action in the task ledger and PR. Update the Master Plan only when the new capability is implemented and verified.

### Automation and efficiency requirements

- Maintain a single incident/task ledger with statuses DETECTED, TRIAGED, REPAIRING, TARGETED_TESTING, INTEGRATION_VERIFYING, HUMAN_REVIEW, RESOLVED, or BLOCKED.
- Every incident must have an owner, severity, root cause, repair plan, retry count/limit, evidence links, and next action. Do not silently discard failed tasks.
- Batch related fixes; reuse tested components; cache only immutable, content-addressed outputs whose full input/dependency hashes match. Never reuse stale or unverified media as a current episode output.
- Parallelize only independent tests/tasks. Respect dependency order for production and render jobs. Prefer one integrated render after all relevant targeted tests pass.
- Distinguish software/system readiness from episode creative approval. A technical pass does not approve visual storytelling, audio quality, originality, captions, or creator release.
- Preserve fail-closed behavior: any missing evidence, stale artifact, failed required check, unresolved blocking defect, or absent creator approval keeps the episode DRAFT_ONLY / NOT_PUBLISHED.
- Do not claim an incident is fixed until the exact repaired commit has passed its required tests and the resulting outputs have been verified. Report uncertainty and blocked checks explicitly.
- The workstation automation must follow this protocol on every scheduled or manually triggered run; it must not merely report an error and stop when a safe, deterministic repair is available.



## 11. Workstation reliability update — 2027-01-01

The workstation reliability changes are recorded here alongside the detailed production blueprint and technical master plan:

- Removed broad workflow-file path exclusions from the Tests, Episode End-to-End, and Episode 3 Godot workflows so workflow-only changes run CI validation.
- Created the Godot import-cache directory before restore to avoid missing-path behavior on clean runners.
- Removed the apt archive cache from heavy Godot workflows after root-owned directory permission warnings; retained pip cache and Godot import cache.
- Preserved a single repository-wide concurrency slot for expensive Godot renders to avoid runner contention and duplicate heavy renders.
- Required exact-head validation after workflow edits and separate inspection of cache restore/save logs.
- Kept specialist worker statuses honest: PARTIAL/PLANNED until dedicated handlers are implemented and tested.
- Kept human QA and creator approval distinct from automated technical QA. A passing CI run never authorizes release.

**Verification snapshot:** PR #11 exact head `69101f0d5571c3a2b540b5ec3417cdea6524885e`; Tests #1206 PASSED; Episode E2E #998 PASSED; dedicated Episode 3 Godot render #228 was queued behind earlier heavy render work at the time of this update. These are interim results, not workstation acceptance.

**Release boundary:** `DRAFT_ONLY / NOT_PUBLISHED`. No merge, upload, scheduling, publishing, or release without separate creator approval.


## 12. Thumbnail consistency correction — 2027-01-01

The Sky Fortress thumbnail concept generator was corrected to use floating-island, cloud, wind-beacon and wind-key artwork instead of the previous generic lava-course composition. A regression test now checks the theme-specific concept content and prevents lava references from leaking into the Sky Fortress thumbnail. This remains an SVG concept; a final raster export and creator approval are still required. No upload or release is authorized.


## 13. Automated raster thumbnail draft — 2027-01-01

The thumbnail department now produces an editable SVG concept plus a 1280x720 PNG preview using Pillow (already a required dependency). Platform package metadata references the PNG draft, while the SVG remains available for editing. Tests verify that the PNG exists and has the required dimensions. This does not replace creator review or authorize upload; thumbnail composition, text fit, brand consistency and platform crop still require approval.


## 14. Thumbnail verification in CI — 2027-01-01

Both Episode E2E and the dedicated Godot Episode 3 workflow now verify the generated thumbnail PNG exists, is readable, measures exactly 1280x720, and matches the YouTube draft package reference. This closes a gap where thumbnail generation could pass as a task without the final package being checked. The check is technical only; creator review remains required.


## Workstation dependency-install resilience — 2027-01-01

The dedicated Godot render's media-tool installation step became the active CI bottleneck. The workflow now gives dependency installation a 10-minute step ceiling, wraps each apt operation in a hard timeout, retries up to three times, cleans package state between retries, uses noninteractive/no-recommends installation, and verifies ffmpeg plus xvfb before rendering. Exhausted retries fail closed with an actionable CI error rather than occupying the single heavy-render slot indefinitely. The repository-wide Godot concurrency lock is unchanged. This is a preventive workflow correction; it cannot terminate a runner already stuck on an older commit. Re-run only after the existing heavy-render slot is released.

## Workstation render-slot recovery — 2027-01-01
- Keep expensive Godot rendering serialized through the repository-wide `godot-heavy-render` concurrency group.
- Set `cancel-in-progress: true` for that heavy-render group so a newer validated commit supersedes stale queued or stalled render work instead of waiting indefinitely behind it.
- This is latest-only render orchestration, not parallel rendering: one heavy-render slot remains active at a time.
- The Episode 3 workflow's media dependency installation uses a 10-minute step timeout, hard command timeouts, and up to three bounded apt attempts; the render job retains its overall timeout.
- Re-run unit tests and software end-to-end validation after workflow changes. The final Godot MP4, source audio, captions, thumbnail, contact sheet, and fail-closed release manifest still require artifact inspection and creator review.
- All outputs remain `DRAFT_ONLY / NOT_PUBLISHED`; this change does not authorize merge, upload, scheduling, publishing, or release.

## Draft artifact completeness correction — 2027-01-01
- The Episode 3 render workflow now includes `thumbnail/thumbnail_preview.png` in the uploaded draft evidence artifact, alongside the editable SVG concept and thumbnail specification.
- The render-time QA already verifies that the PNG exists, is decodable, and is exactly 1280×720; the artifact upload must preserve that verified file so the creator can inspect it.
- A successful render is not considered a complete downloadable review package unless the MP4, narration/music/SFX, captions, QA evidence, contact sheet, release manifest, and generated PNG thumbnail are all present in the artifact.
- Keep `DRAFT_ONLY / NOT_PUBLISHED`; human playback, thumbnail review, and creator approval remain required. No merge, upload to social platforms, scheduling, publishing, or release is authorized.

## Godot render trigger deduplication — 2027-01-01
- The dedicated Episode 3 Godot render is triggered by pull-request updates and explicit workflow dispatch, not by both branch pushes and pull-request synchronization for the same commit.
- This avoids duplicate same-head runs competing in the single `godot-heavy-render` concurrency group and cancelling one another before a runner starts.
- The repository-wide heavy-render slot remains serialized and latest-commit-only; unit tests and lightweight software E2E checks continue on their normal CI triggers.
- A new dedicated render is required after this orchestration correction to verify the PNG thumbnail is present in the downloaded artifact. Keep all outputs `DRAFT_ONLY / NOT_PUBLISHED` pending human review and creator approval.

## 15. Complete expressive hero and full-body framing — 2027-01-01

The previous half-body/cropped character and unclear face are blocking defects. The renderer now requires large readable eyes with pupils, a projecting nose, eyebrows, a friendly smile, and actual head-to-toe geometry including both articulated arms/hands, both legs and shoes. Portrait framing is widened for full-body story shots. Unit tests and both E2E workflows assert the contract; rendered-frame inspection remains mandatory. Preserve channel identity and keep outputs DRAFT_ONLY / NOT_PUBLISHED.


## 16. Episode 3 render evidence and remaining creator review — 2027-01-01

- Sky Fortress render completed successfully at commit `8e6497e1f8418e4523f63647eb0b4a60aec3620a`; the 11.1 MB draft artifact was downloaded and inspected.
- Verified MP4: 48 seconds, 720x1280 portrait, 30 fps H.264 + AAC; narration, music, SFX, SRT/VTT captions, thumbnail PNG and contact sheet are included. Automated QA reports PASSED for its defined technical scope.
- Human review remains mandatory: full playback/motion, narration and mix, caption readability/sync, hero/world originality, watermark/branding, and platform metadata. Spot-check frames show a readable face in one shot, while other shots use rear angles and some foreground occlusion; assess continuity across the full video before approval.
- Status remains `DRAFT_ONLY / NOT_PUBLISHED`. No public upload, scheduling, merge, or release.


## 17. Sky Fortress portrait camera readability refinement — 2027-01-01

Contact-sheet QA found the hero too small in several wide shots for phone-first readability. The Godot camera was tightened across all five story beats (offsets reduced approximately 18–20%; FOV 60° → 52°) to improve face/body visibility while retaining prop context. Re-render and full visual inspection must verify head-to-shoes framing and absence of obstruction before creator handoff. Keep all output `DRAFT_ONLY / NOT_PUBLISHED`.


### Sky Fortress camera regression-test synchronization — 2027-01-01

- Reconciled the camera regression assertions with the implemented five-shot portrait camera: FOV 52° and the current scene-specific offsets. The previous assertions still expected the superseded 56° FOV and older offsets, which could falsely fail CI after the framing refinement.
- This is a test/documentation synchronization only; it does not certify the new render visually. Re-render and inspect all shots for head-to-shoes visibility, story-prop context, and foreground obstruction.
- Keep the output `DRAFT_ONLY / NOT_PUBLISHED`; creator review remains mandatory.


### Latest camera regression verification and render-slot recovery — 2027-01-01

- Commit `3ac92893aa5dd36e4f37b15cb9bb82e02d257a5f` passed the full Python unit-test workflow and the Episode End-to-End workflow, including production-department execution and creator-review/release-safeguard verification.
- The dedicated Episode 3 Godot render workflow is queued behind an older runner stalled during bounded media/virtual-display dependency installation. The new render remains unverified; do not infer visual success from unit or pipeline tests.
- The next render-triggering PR update supersedes the stale render attempt through the existing single-slot `cancel-in-progress` policy, so the newest source can use the slot without running parallel heavy renders.
- Maintain `DRAFT_ONLY / NOT_PUBLISHED`; no merge, upload to public platforms, schedule, or release without creator approval.


### Godot render queue deadlock correction — 2027-01-01

- Fixed the workflow-level concurrency gate: same-PR revisions now use `cancel-in-progress: true`, allowing the latest PR revision to supersede stale queued or running attempts.
- Retained the job-level repository-wide `godot-heavy-render-${{ github.repository }}` concurrency group with `cancel-in-progress: true`, so expensive Godot renders remain single-slot and newest-revision-wins.
- Root cause: workflow-level `cancel-in-progress: false` prevented newer workflow runs from reaching the job-level replacement gate, leaving the old dependency-install attempt holding the render slot.
- Validate that the stale run is cancelled and the latest commit enters the render job. A new MP4 and visual inspection are still required before calling Episode 3 complete.
- Keep `DRAFT_ONLY / NOT_PUBLISHED`; no merge or public release without creator approval.


### Render dependency preflight fast path — 2027-01-01

- Added runner preflight checks for `ffmpeg`, `xvfb-run`, `fonts-dejavu-core`, and `libgl1-mesa-dri` before invoking apt.
- When the GitHub-hosted runner already contains the required packages, the workflow skips `apt-get update/install` entirely; apt retries remain bounded and run only for missing dependencies.
- This avoids unnecessary package-index/network work on pre-provisioned runners while preserving explicit post-install verification and the single heavy-render slot.
- Validate with the next Episode 3 render. Do not treat dependency preflight or CI success as visual approval; keep `DRAFT_ONLY / NOT_PUBLISHED`.


## 17. Latest workstation verification — 2027-01-01
- Revision `4da27dbf6c11d4b84cb987f981ab9ba3883735a6`: Unit Tests and Episode End-to-End both completed successfully; dedicated Episode 3 render run `53119258701` also completed successfully.
- Verified artifact `18392454366`, episode `E20270101_092811_1109`: 48-second, 720×1280, 30 fps H.264/AAC MP4; file size 9,172,797 bytes. Automated full decode, audio true-peak (-2.6 dBFS), 10 caption cues, caption timing/alignment, package completeness, and release-state checks passed.
- Package includes narration, music/SFX, captions, thumbnail, contact sheet, and platform-specific metadata. Sampled contact sheet shows multiple 3D sky-island sequences and a visible block-style hero.
- **QA follow-up required:** thumbnail title overlays the character's head/face and the thumbnail is a flat graphic rather than a clear expressive hero portrait. Fix composition and add a test. Sampled frames do not replace full video playback or semantic originality review.
- Creator review remains mandatory for motion, face/character consistency, narration pronunciation/mix, music/SFX balance, caption readability/sync, metadata/hashtags, watermark/branding, and final approval.
- All outputs remain `DRAFT_ONLY / NOT_PUBLISHED`; no merge, public upload, scheduling, or release is authorized. Artifact ID `18392454366` expires 2027-01-08.
\n\n## 18. Central worker contract (2027-01-01)\n\nThe workstation now has a versioned central worker contract in `factory/worker_contract.py`. The registry publishes the same contract version and common QA gates for every worker. Preflight checks worker-result envelopes (identity, version, status, outputs, and evidence) before accepting a task graph. Common policy is maintained in the control plane, not copied into every worker. Legacy tasks may migrate incrementally; new worker integrations must use the envelope. This foundation does not overstate planned/partial workers as active. Draft-only and creator-approval safeguards remain unchanged.\n

## Unified control-plane regression, integration, artifact and release gate — 2027-01-01

- **Root cause:** the first shared worker contract was advisory: new manifests still used schema v1, runtime did not emit standard worker-result envelopes, and successful task completion advanced directly to creator review without a central package-level verification report. Thumbnail raster text panel also overlapped the hero head/face.
- **Fix:** new episodes now declare schema v2 and an enforced workstation contract; every task receives a stable worker_id; runtime emits a versioned result envelope with output paths and SHA-256 evidence. Preflight rejects contracted passed tasks without a valid envelope. Legacy schema-v1 workspaces remain compatible.
- **Central artifact gate:** validates required MP4/caption/thumbnail/manifest/package files, QA report and every QA check, episode identity, 1280x720 readable PNG, platform metadata/hashtags/YouTube tags, manual-only destinations, and immutable DRAFT_ONLY / NOT_PUBLISHED plus creator approval. Failure blocks the workspace; pass only moves to AWAITING_CREATOR_REVIEW and never publishes.
- **Thumbnail root cause/fix:** raster title panel previously extended to y=215 and obscured the character head; panel is shortened to y=145, above the hero head. Add/retain a regression assertion and inspect the generated image.
- **Change-impact policy:** changes to contract, manifest, runtime, QA, release, renderer, audio, captions, or thumbnail require regression tests plus the complete end-to-end workflow; render/visual-affecting changes also require a fresh render and artifact inspection. No CI-only claim is visual approval.
- **Regression evidence:** central contract/preflight/runtime/artifact-gate tests and full integration workflow must pass on the same revision. Human playback/listening/visual review remains mandatory; release remains blocked pending creator approval. No merge, upload, schedule, or publish.


### Change-impact analyzer implementation — 2027-01-01

- Added `factory/change_impact.py` as the central path-to-risk map. It classifies worker-contract/preflight, orchestration/runtime, renderer/department, artifact-gate/release, documentation, and workflow changes into affected quality domains and required acceptance checks.
- The Tests workflow prints the change-impact report before running the complete unit/regression suite. Renderer/production changes additionally require full episode integration, a fresh render, and human artifact review; contract/orchestration/gate changes require fail-closed regression and integration coverage.
- Added regression tests for renderer and contract change classifications. Episode End-to-End and Episode 3 workflows now assert that the central artifact gate actually verified the generated package and emitted its report.


### Artifact QA hardening and verification semantics — 2027-01-01

- **Root cause:** the first artifact gate checked file presence, metadata labels and thumbnail dimensions, but did not independently decode the final MP4, inspect source audio for silence, parse both caption formats, or validate brand identity in the thumbnail source. It also used the word `verified` for an automated pass even though creator review was still pending.
- **Fix:** the gate now requires MP4 H.264 720x1280 with video+audio streams, full FFmpeg decode, non-empty/non-silent narration/music/SFX source tracks, valid matching SRT/VTT cue counts and episode identity, readable 1280x720 PNG, ROBLOX CHALLENGE PH / PLAY • JUMP • WIN thumbnail identity, all three platform metadata records and linked artifacts, QA pass evidence, manifest identity, and DRAFT_ONLY / NOT_PUBLISHED safeguards.
- **Verification semantics:** machine checks produce `technical_verified=true` only. The overall `verified` flag remains false until a human has reviewed the complete video, listened to the mix, checked caption synchronization, and visually approved the branding/thumbnail. No automation may infer creator approval.
- **Regression root cause/fix:** the first test fixture commit contained a literal escaped newline in Python source, causing test-module import failure. The fixture was rewritten with actual line continuations and mocked ffprobe/ffmpeg responses; the regression test now proves technical pass still cannot claim final verification.
- **Acceptance:** the full unit suite and both E2E workflows must pass on the same commit; the Episode 3 workflow additionally probes source audio, fully decodes the MP4, checks vertical dimensions/frame count, voice/caption timing, hero identity and review safeguards. Inspect the uploaded contact sheet and artifact package before recording human visual QA. Keep all outputs DRAFT_ONLY / NOT_PUBLISHED.


## Software E2E platform-metadata fixture correction — 2027-01-01

- **Root cause:** the central artifact gate correctly requires complete YouTube, Facebook, and TikTok draft metadata, but the software E2E fixture created a YouTube-only episode. Production tasks completed and the media/QA files were generated, then the fail-closed gate correctly set the episode state to BLOCKED; the workflow incorrectly expected AWAITING_CREATOR_REVIEW and failed at that stale assertion.
- **Fix:** both software E2E and dedicated Episode 3 render fixtures now create all three platform draft records using the CLI's supported multi-value `--platforms youtube facebook tiktok` argument. This aligns test inputs with the production release-package contract; no gate was weakened and no incomplete package can pass.
- **Regression:** the E2E assertions continue to require the central artifact-gate report, technical verification, complete task success, QA pass, human review required, and immutable DRAFT_ONLY / NOT_PUBLISHED state. The dedicated render still performs its own media decode and visual-evidence upload.
- **Release boundary:** a technical pass only advances to creator review; it does not mark the artifact finally verified or authorize merge, upload, scheduling, publishing, or release.


## E2E fail-closed diagnostics capture — 2027-01-01

- **Observed failure:** after all 12 departments completed, the E2E assertion saw episode state `BLOCKED`. Unit tests and the dedicated Episode 3 render passed; the E2E fixture's artifact gate did not.
- **Diagnostic hardening:** the E2E verification step now prints each failed central-gate check and its detail before asserting creator-review readiness. An always-run, seven-day diagnostic artifact preserves the episode manifest, gate report, QA report, release package and command-center log even when the assertion fails.
- **Safety:** this is observability only. The gate remains fail-closed; no checks are bypassed, and diagnostic artifacts are explicitly not releases.
- **Next verification:** use the captured failed-check detail to fix the actual gate input or producer and add a focused regression test before claiming E2E success.


## Worker action-card / content-direction lock — 2027-01-01
- Problem: dependency ordering and generic worker contracts did not ensure every worker received the same explicit creative direction before starting.
- Fix: docs/ROBLOX_CONTENT_MASTER_PLAN.md is the single creative source of truth. Every episode carries a LOCKED master-plan ID and one action card per worker with mission, inputs/output, title lock, invariants and prohibited deviations.
- Execution: preflight checks all cards before any worker runs; runtime rechecks the lock immediately before each worker starts. Passed results record master-plan ID and action-card task ID.
- Change control: story, beat order, hero identity, visual style, platform format and release boundary cannot change silently. Direction changes require impact analysis and creator approval.
- Regression: tests cover missing action cards and unlocked direction. Any mismatch blocks execution; DRAFT_ONLY / NOT_PUBLISHED remains mandatory.


## Regression record — 2027-01-01: canonical title and worker-card synchronization
- CI found that Episode 3 changed the manifest title after card generation, leaving the central lock and all twelve action cards tied to the provisional title. Preflight correctly blocked all workers.
- Fix: the workflow regenerates every action card and the central LOCKED direction record together when applying the canonical Episode 3 title. Runtime unit-test fixtures now include valid locked action cards.
- Regression: tests exercise runtime with multiple workers and the release guard with a valid direction lock. Missing cards/unlocked direction remain blocking errors.


## Worker movement/action protocol — 2027-01-01
- Every action card contains an ordered task-specific planned-step sequence and completion checks, alongside mission, inputs, output, invariants and prohibitions.
- Runtime records the master-plan ID, action-card ID, mission, planned steps and completion checks before invoking each department. START logs include the same identity.
- After the handler returns, output paths are validated and hashed. Only then does the execution record become OUTPUTS_VERIFIED. Failures are recorded as FAILED with diagnostics; start alone never counts as completion.
- Preflight blocks cards with missing/empty step sequences or completion checks. This creates an auditable worker action trail under one creative direction.

## 2027-01-01 workstation QA fix
- Fixed artifact-gate JSON serialization to write a real newline instead of a literal `\\n`, which caused the E2E diagnostic parser to reject an otherwise generated report.
- The gate remains fail-closed; no checks were removed or weakened. Thumbnail branding and the full E2E run must still pass before this upgrade is considered verified.
- Commit: `40497f106ff1801aa84a56155a2511e312e4ef89`.
## 2027-01-01 thumbnail brand-lock fix
- The E2E artifact gate exposed that the non-Sky-Fortress thumbnail SVG omitted the required ROBLOX CHALLENGE PH / PLAY • JUMP • WIN lockup, although the Sky Fortress branch and PNG raster included it.
- Added the canonical brand lockup to the generic SVG branch and a regression test for the non-Sky-Fortress theme.
- The gate remains unchanged and fail-closed; all thumbnail variants must satisfy the same brand contract.
- Implementation commit: `2cffa67d6156106561f56fa7a9b920682e081c0a`; regression test: `f4222b9dc9dcdbc979068373c05ee894affcb7fd`.

## 2027-01-01 timed-caption presentation correction
- Artifact review found the caption background remained visible during timeline gaps even when the caption text was correctly empty. This created repeated blank dark bars in the contact sheet.
- Godot HUD now shows the caption label and backing panel only while a non-empty timed caption is active; both hide between cues and remain available for legacy fallback captions.
- Capture-probe regression now checks both states: panel hidden at a no-caption timestamp and visible at an active cue midpoint.
- No caption timing, narration, creative direction, QA threshold, or release safeguard was weakened. Human playback/audio review remains required; outputs remain DRAFT_ONLY / NOT_PUBLISHED.
- Implementation: `998e78a38ca12b03401eef008986da47f11d8e79`; regression probe: `4797489bfaa299fcefee9ce99539c33f8fe3b2c7`.


## Creator feedback correction — natural hero movement and compact clothing identity (2027-01-01)

- Replaced the hero's long, continuous beat-wide glide with three staggered platforming hop arcs and a visible run stride during route travel.
- Story gestures now occur near the destination (or while riding the moving lift), rather than holding one static gesture while sliding across the course.
- Added subtle torso counter-sway and head response, with frame-rate-independent facing rotation; the lift rider remains planted on the lift.
- Shortened the shirt/chest identity to **RCPH**. The full **ROBLOX CHALLENGE PH** brand remains in the opening HUD and project metadata.
- Added regression coverage for hop arcs, locomotion/action timing and the compact shirt mark in `tests/test_godot_scene_choreography.py`.
- These are source-level corrections; a fresh Godot render and visual playback review are still required before claiming the movement looks natural. Keep all outputs `DRAFT_ONLY / NOT_PUBLISHED` and require creator approval.


## Godot render verification trigger correction (2027-01-01)

- The regular Episode End-to-End workflow intentionally uses the software renderer; its Godot job is manual-dispatch-only and therefore appeared as SKIPPED during a normal push.
- To ensure animation-source changes on the automation branch receive real Godot render verification, the dedicated Episode 3 Sky Fortress draft-render workflow now also runs on pushes to `automation/**`.
- The dedicated render still uses the shared single heavy-render concurrency slot, performs technical/audio/caption/package checks, and uploads only a `DRAFT ONLY - NOT RELEASE` artifact.
- This is a verification-path correction, not permission to publish. Creator review and explicit approval remain mandatory.
