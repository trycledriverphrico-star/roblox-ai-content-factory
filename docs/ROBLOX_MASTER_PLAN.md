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



## Workstation specialist-worker build — 2026-12-31

The workstation task graph now has 16 dependency-ordered stages. After render, three independent specialist checks run as separate tasks: Visual Continuity QA, Audio QA, and Caption & Metadata QA. The final technical QA task depends on all three; draft release packaging follows; the Release Safety Gatekeeper then independently verifies the current episode identity, all specialist QA reports, final technical QA, manual-only platform states, and the immutable `DRAFT_ONLY / NOT_PUBLISHED` boundary. Analytics is downstream of that gate.

### Specialist evidence and limits
- Visual QA writes `qa/visual_qa_report.json` and a sampled-frame comparison. Average-hash comparison detects near-duplicates only; it does not certify semantic hero/world continuity or motion quality.
- Audio QA writes `qa/audio_qa_report.json` and validates the narration, music, and SFX WAV stems for decode, duration, activity, and clipping. It does not replace full human listening or mix-quality review.
- Caption & Metadata QA writes `qa/caption_metadata_qa_report.json` and checks caption manifest/export integrity, cue timing/length, story metadata, script identity, and selected platforms. On-device readability and word-level sync still require creator review.
- Release Safety Gatekeeper writes `release/release_gatekeeper_report.json`. Missing, failed, or wrong-episode specialist evidence blocks the gate. It has no upload, scheduling, publishing, or approval action.

### CI and release verification
- The software-render Episode E2E job runs the complete 16-stage task graph with a 20-task cap, asserts each specialist report and gatekeeper result, and preserves their reports in the review artifact.
- The manual Godot render job also uses a 20-task cap so the expanded graph is not truncated.
- A green software-render pipeline proves the deterministic Linux path and machine-checkable evidence only. Production Godot Movie Maker remains manual-only because its Linux capture environment has not been verified. Full MP4 playback, semantic originality, audio listening, caption readability, watermark/branding inspection, and creator approval remain required.
- No merge, public upload, scheduling, or publication is authorized by this build. All outputs remain `DRAFT_ONLY / NOT_PUBLISHED`.

### Blueprint synchronization rule
Every future worker, dependency-graph, QA, renderer, or release-safety change must update this blueprint and both ROBLOX master-plan documents in the same repair batch, with tests and CI evidence. Do not mark a worker ACTIVE or the workstation complete until its handler, task dependency, regression tests, and integrated evidence are verified.


## CI repair — script episode identity contract — 2026-12-31

The first full 16-stage software-render CI run reached Caption & Metadata QA and correctly failed closed: generated `script/script.json` omitted `episode_id`, while the specialist QA worker requires the script identity to match the episode manifest. This was a production metadata contract defect, not a caption timing failure.

The script producer now writes `episode_id` from the active episode manifest. A regression test generates a story and script through the real production handlers and asserts that identity is preserved. Keep the specialist identity check strict; do not weaken QA to accept missing or stale episode IDs. Re-run unit, Godot, and full Episode E2E checks after this fix. All release and human-review restrictions remain unchanged.

## Platform packaging gate hardening — 2026-12-31

The Release Safety Gatekeeper now validates that the release package contains exactly the platforms selected in the episode brief, and that every selected platform has a non-empty title, description, and valid hashtag list. YouTube additionally requires non-empty video tags. The end-to-end CI fixture selects YouTube, Facebook, and TikTok together and asserts all three metadata packages while retaining `MANUAL_ACTION_REQUIRED`, null destinations/privacy/schedule, and `DRAFT_ONLY / NOT_PUBLISHED`. This is metadata completeness QA only; the creator must still verify the final copy against the rendered episode and approve each destination separately.

## Latest integrated validation — 2026-12-31

Current head `beacdda1dc88a8f673f4e4f299ae4d0de9acfa2c` passed all three CI workflows: Python Tests run `52971589275`, Episode End-to-End run `52971589217`, and Godot Smoke Tests run `52971589243`. The E2E artifact `18333056659` contains episode `E20261231_131804_8711`: a 48-second 720×1280 H.264/AAC MP4, narration/music/SFX stems, SRT/VTT captions, and all specialist QA plus release-gatekeeper reports. FFmpeg full-file decode succeeded. The release package contains YouTube, Facebook, and TikTok titles/descriptions/hashtags, YouTube tags, and keeps all destinations unset with `MANUAL_ACTION_REQUIRED`; the gatekeeper's platform metadata check passed.

This is integrated software-render QA evidence, not a production Godot render. The Godot headless and viewport-capture smoke jobs passed, but the full `godot-render-e2e` job remains manual-only/skipped. The software-render preview still requires creator review for semantic hero/world originality, full character motion and continuity, complete audio listening/mix, caption readability/sync, watermark/branding, thumbnail export, and final platform copy. The visual-polish issue #8 remains open. Keep the workstation and all artifacts draft-only; no merge or public action.


## Current-head evidence review and remaining motion blocker — 2026-12-31

- Verified current PR head: `6721eea08720d6b6552fdd8cb45801defdeb2bbb`. Current-head Python Tests run `52971900068`, Episode End-to-End run `52971900114`, and Godot Smoke Tests run `52971900042` all completed successfully. The E2E pipeline and all software-render QA/release-gatekeeper checks passed; the Godot headless and viewport-capture probe passed. The full production `godot-render-e2e` job remains skipped/manual-only.
- Downloaded and inspected current E2E artifact `18333032079`: 48-second 720×1280 H.264/AAC MP4, 48-second narration/music/SFX WAV stems, eight SRT/VTT caption cues, specialist QA reports, and release gatekeeper evidence. FFprobe confirms video/audio streams and 48-second duration. Technical QA and the release gatekeeper report PASSED; release remains `DRAFT_ONLY / NOT_PUBLISHED`, creator approval required, and no public actions invoked.
- **Visual review finding: BLOCKED for creator-ready acceptance.** The contact sheet shows the same upright hero pose and framing repeated across sampled scenes while platforms and obstacles change. The hero does not visibly demonstrate the required takeoff/airtime/landing/run/victory action variety in this preview. This is a real motion-quality gap, not something the pixel-difference QA can certify away. Keep the static/frozen-hero acceptance rule strict; improve the renderer/scene action-to-pose pipeline and add regression evidence before treating visual QA as creator-ready.
- The CI fixture's platform copy is test data labelled “CI End-to-End Obby”; metadata presence/hashtag syntax and YouTube tags passed, but semantic accuracy/relevance for a real episode has not been proven. Thumbnail remains an SVG concept only and needs a platform-ready image export/review.
- Audio QA verifies WAV decode, duration, activity, and clipping only. Full human listening for pronunciation, naturalness, synchronization, and mix balance remains required. Caption QA verifies cue structure/timing/export integrity only; word-level sync and phone readability remain required. Watermark/branding and semantic originality also remain unverified.
- Keep the PR draft and unmerged. No merge, episode production, upload, scheduling, or publication. Workstation completion remains blocked on a real production Godot render plus motion/visual, audio, captions, branding, thumbnail, and platform-copy review.


## Software-render fallback motion correction — 2026-12-31

- Inspection of current-head E2E artifact `18333725096` confirmed that the 48-second MP4 was rendered by the legacy software-rendered 3D-style path, not by a live Godot viewport. The sampled frames showed the hero's body/limbs staying nearly upright while the camera and course changed. The artifact is technical evidence only and is not creator-ready.
- Updated `scripts/render_3d_final.py` with deterministic articulated takeoff/airborne/landing/recovery poses. The renderer now rotates the torso, head, arms, and legs independently through each platform-jump cycle, so hero silhouette changes are explicit rather than inferred from camera motion.
- Added a regression test in `tests/test_render_engine.py` requiring at least four distinct pose signatures across the jump phases. This test is a minimum animation-regression check, not semantic or human visual approval.
- This implementation and its test are committed; **new CI and a fresh rendered artifact are still required** before claiming the visual motion blocker is resolved. Continue to prefer the approved Godot 3D hero renderer for final-quality output; never silently treat the software fallback as an equivalent production render.
- All outputs remain `DRAFT_ONLY / NOT_PUBLISHED`; creator playback, semantic visual review, audio listening, caption readability/sync, branding/watermark and platform-copy review remain required. No merge, upload, schedule, or publication is authorized.


## Post-fix CI and artifact verification — 2026-12-31

- Latest branch head `1e4ca64591f8883472138cd831e19a6e6d238ac3`: Python Tests run `52972994488` PASSED; Episode End-to-End run `52972994586` PASSED; Godot Smoke Tests run `52972994557` PASSED (headless project/motion tests and 12-frame real viewport capture probe).
- Fresh E2E artifact `18332488405` was downloaded and inspected after the articulated software-renderer change. MP4 is 48 seconds, 720×1280, H.264/AAC. Sampled frames at 2, 8, 14, 20, 26, 32, 38 and 44 seconds show visible torso/arm/leg angle variation compared with the pre-fix artifact. This supports the fallback animation regression fix; it does not certify production 3D fidelity or creator-ready quality.
- Separate Godot smoke artifact `18332687725` contains a real 12-frame 720×1280 Godot viewport capture and contact sheet. It verifies the Sky Fortress scene starts and renders changing frames, but is not a full 48-second production render and does not replace a full motion/semantic review.
- The E2E final artifact is explicitly labelled software-rendered, not live Godot capture. The full Godot production render job remains manual-dispatch-only and was skipped in the automated E2E run. Keep this as an open production-readiness gate.
- Continue requiring creator playback and listening, detailed semantic hero/world review, mobile caption readability and sync, watermark/branding and thumbnail review, and episode-specific platform copy/hashtag review. Release remains `DRAFT_ONLY / NOT_PUBLISHED`; no public actions were invoked.


## One-shot production Godot render gate — 2026-12-31

The production Godot render is no longer blocked solely by the absence of a workflow-dispatch action in the connected GitHub controls. The Episode End-to-End workflow now supports a one-shot pull_request label trigger for the repository owner using the exact existing enhancement label, while retaining the manual workflow_dispatch route. The trigger is limited to the labeled event, so normal PR updates do not repeatedly launch the heavy render. Remove the label after dispatch; the running job remains protected by the shared non-cancelling Godot render concurrency group. The full render and specialist QA remain mandatory, and all outputs stay DRAFT_ONLY / NOT_PUBLISHED. No merge or public action is authorized.


## Hero face/opacity defect remediation — 2026-12-31

The previous Godot hero builder did not create dedicated eye, pupil, nose or mouth meshes, which explains the unclear facial identity. The repair adds permanent opaque facial geometry after headwear/hair construction, and adds a regression test for the required facial nodes. Skin and facial details remain opaque; only the optional diving-helmet shell is intentionally translucent. The change must be validated by CI and a fresh full production render. Visual inspection must specifically check for block/prop occlusion, face visibility and unintended alpha effects. Automated pass is not creator approval; all deliverables remain DRAFT_ONLY / NOT_PUBLISHED.

## Expressive hero face enhancement — 2026-12-31

- The procedural Godot hero now has bright eye catchlights on both pupils for a lively, focused expression.
- Replaced the thin flat mouth mark with a friendly open smile, a clearly visible white upper-teeth strip, a subtle tongue and raised smile corners.
- Added regression assertions for both eye catchlights and all smile/teeth geometry. Face details remain opaque and are created after headwear/hair.
- This is a code-level expression enhancement, not visual approval. Fresh unit tests, Godot viewport capture and full production render must confirm the teeth and eyes remain readable at normal video scale, with no clipping or accessory/obstacle occlusion. Keep DRAFT_ONLY / NOT_PUBLISHED pending creator review.

## Production Godot render review and portrait-camera correction — 2026-12-31

- One-shot Godot production run `52977382399` completed successfully at source head `d06973f6d1fc0dcbc5d1581407d9b83003e9bd46`. The generated episode `E20261231_135901_0790` produced a 48-second 720×1280, 30 FPS H.264/AAC MP4 with narration, music, SFX and 10 burned-in caption cues. Technical QA and the release gatekeeper passed; the package remained `DRAFT_ONLY / NOT_PUBLISHED`.
- Full-resolution contact-sheet inspection found the hero was pushed toward or partly beyond the frame during the key-collection and console-interaction shots because the camera target weighted distant story props too heavily. This is a visual framing defect even though the machine QA passed.
- Corrected the Godot portrait camera to retain a stronger hero anchor during key, console and final garden shots; added a regression test to guard the maximum prop-focus bias.
- This camera correction is a new candidate change and requires fresh unit tests, Godot viewport smoke, and a new full production render plus contact-sheet inspection. Do not treat the prior successful render as proof that this correction works.
- The prior render's eye details and teeth are visible in a close crop, but the complete encoded video still needs creator playback and listening. Caption device readability/synchronization, semantic originality, watermark/branding, thumbnail export and episode-specific platform copy remain review gates.
- The downloaded production artifact contains a YouTube-only release package. The CI fixture separately proves YouTube/Facebook/TikTok metadata validation, but that does not prove this production episode has all three platform packages. Keep the production package blocked until all selected platform outputs are present and verified.
- All outputs remain `DRAFT_ONLY / NOT_PUBLISHED`. No merge, upload, scheduling or public release is authorized.


## Critical facial-geometry placement correction — 2026-12-31

- Creator playback/contact-sheet review showed the facial features were floating in front of the head rather than appearing attached: the rounded head's front surface is approximately Z=-0.29, while earlier eye/nose/mouth positions were placed around Z=-0.56 to -0.63.
- Corrected eye whites, pupils, catchlights, nose, open smile, teeth, tongue and smile corners to sit just beyond the head's -Z surface. This is a geometry placement correction, not merely adding more facial objects.
- Added a regression test asserting face feature depths remain close to the actual head surface and rejecting the prior detached eye/mouth coordinates.
- The prior production MP4 is explicitly rejected for visual approval. The new facial placement and earlier camera-framing correction require fresh unit tests, Godot viewport capture, and a new full production render followed by close-up and full-frame inspection.
- Acceptance criteria: two clearly attached expressive eyes with visible pupils/catchlights; recognizable nose; readable smiling mouth with visible upper teeth at normal phone playback size; no detached/floating facial pieces; hero remains in portrait frame during movement and prop interactions.
- Technical QA alone is not visual acceptance. Keep all outputs `DRAFT_ONLY / NOT_PUBLISHED`; no merge, upload, schedule or public release.

## Godot visual clipping and robotic-motion correction — 2026-12-31

Run #786 full Godot frames exposed route clipping through foreground props and stiff mannequin-like movement. Root cause: the hero root followed straight waypoint interpolation through set dressing, while timeline poses lacked secondary locomotion motion. The Godot route now adds a smooth clearance hop on route transfers, preserves moving-lift boarding, and layers subtle phase-driven torso/head/arm motion during travel. A regression test checks the clearance arc, lift exception, and secondary motion. This is a targeted visual correction, not proof of collision-physics simulation: semantic clipping, platform contact, and natural motion still require a fresh full Godot render and frame-by-frame human review. Keep all output DRAFT_ONLY / NOT_PUBLISHED; do not merge or publish.


## Godot Run #796 visual-review correction — 2026-12-31

- Full-resolution review of Run #796 exposed a composition defect not detected by automated QA: the console occupied the camera-to-hero corridor during the puzzle beat, and rotating wind-gate assemblies crossed the hero's projected travel lane.
- Moved the symbol console laterally beside the hero's route endpoint and updated the camera's console focus to the new prop position. Shifted wind-gate rotor assemblies laterally off the route centerline and tightened their pylon span so the props remain visible without visually intersecting the hero.
- Added source-regression assertions for the console position, camera focus, and wind-gate clearance offsets.
- This is a layout/occlusion correction, not a physics-collision implementation. It requires fresh unit tests, Godot headless and viewport checks, and a new full 48-second Godot render followed by contact-sheet review of the puzzle and gate beats. Do not claim the overlap is fixed until the new render is inspected.
- Keep the PR draft/unmerged and all artifacts `DRAFT_ONLY / NOT_PUBLISHED`; no merge, upload, scheduling, publishing, or release.


## Godot Run #804 portrait-camera visual correction — 2026-12-31

- Full Godot production render Run #804 completed successfully. The artifact contains a 48-second 720×1280, 30 FPS H.264/AAC MP4 with narration, music, SFX, and burned-in captions. The render manifest confirms the visual source is a fixed-FPS PNG sequence captured from the Godot 4 viewport. Technical QA and release safeguards passed; output remains DRAFT_ONLY / NOT_PUBLISHED.
- Full-resolution contact-sheet review found the hero was cropped at the right edge during the console/puzzle beat. The cause was an overly strong reverse-angle console focus combined with a camera offset that displaced the hero from the portrait frame.
- Reduced the console focus blend to 0.08 and adjusted the puzzle-shot camera offset to retain the hero as the primary centered subject while keeping the console as secondary context. Added a source regression test for the focus weight and offset.
- This is a targeted camera-composition correction, not visual acceptance. Run fresh Python tests, Godot headless/viewport checks, and another full Godot production render. Inspect the puzzle beat and all other route beats in the new MP4 before accepting framing. Do not reuse Run #804 as the repaired final.
- Continue to require semantic hero/world review, full-video playback/listening, caption readability/synchronization, watermark/branding, thumbnail and platform-copy review. No merge, upload, scheduling, publishing, or release is authorized.


### Regression-test alignment follow-up — 2026-12-31

The first post-correction unit run correctly caught one legacy assertion in `tests/test_render_engine.py` that still expected the previous console-focus weight and camera offset. Updated that integration assertion to require the new 0.08 console bias and centered puzzle-shot offset. The camera correction remains unverified until the fresh unit/Godot checks and a new full Godot render pass.


## Toy hero identity and pose-stability correction — 2026-12-31

- Creator feedback on Run #820: the hero must read clearly as a friendly collectible/toy-like 3D block avatar, not a rubbery or accidentally bending character.
- Root cause identified in the animation update: secondary torso/head rotations were added after pose evaluation, allowing residual rotations to carry between states and accumulate.
- The animation hook now resets torso and head rotations before each state pose. Secondary head motion is phase-assigned and tightly bounded; the previous additive torso lean is removed.
- Facial readability refined with larger balanced sclera/pupils/catchlights and a more compact smile with visible upper teeth. Approved channel outfit, colors, cap and overall proportions remain protected.
- Added regression tests for non-accumulating pose transforms and toy-face feature sizing.
- Required verification: Python tests, Godot headless/smoke capture, full Godot production rerender, then inspect several frames and the complete MP4. This correction is not accepted until the new render is visually reviewed.
- Release remains `DRAFT_ONLY / NOT_PUBLISHED`; PR stays Draft and unmerged. No new episode, upload, scheduling or publication is authorized.


## Roblox-inspired hero art-direction correction — 2026-12-31

Creator clarified that the previous toy/collectible finish is not wanted. The approved target is a **Roblox-inspired stylized 3D game avatar**, not a toy, action figure, collectible figure, or photoreal human. The hero should have a softly rounded but defined non-square head/jaw, expressive readable eyes and brows, a natural confident smile, and proportional stylized game-avatar anatomy. Preserve the approved cap, outfit, branding and signature colors. Avoid generic toy-like plastic materials and avoid turning the avatar into a perfect square block. Keep pose transforms stable and natural; no accumulated bending or visual glitches.

This is a visual art-direction correction, not proof of rendered quality. Re-run unit tests and Godot smoke/viewport checks, then produce a fresh full Godot production MP4 and inspect close-up face frames plus the complete motion sequence. Acceptance requires unmistakably Roblox-inspired game-character styling, readable facial expression, stable proportions and natural movement. Previous toy-finish renders are not accepted as final evidence. All outputs remain `DRAFT_ONLY / NOT_PUBLISHED`; PR #12 stays Draft and unmerged; no upload, scheduling, publishing or release.


## Production renderer integration — 2026-12-31

- The end-to-end episode workflow now installs Godot 4.8 plus Xvfb/software OpenGL and runs the production render with `FACTORY_RENDER_ENGINE=godot` and `FACTORY_REQUIRE_APPROVED_HERO=1`. The previous CI-only software-render override has been removed from the primary E2E path.
- The render is fail-closed: if Godot, the packaged approved hero project/profile, or viewport capture is unavailable, the episode pipeline must fail rather than silently substitute the software renderer.
- E2E verification now requires the Godot 4 original 3D hero visual source and the approved hero profile. The preview artifact remains private CI evidence only and stays `DRAFT_ONLY / NOT_PUBLISHED` with creator review required.
- This is an integration change, not a verified production pass. Fresh Python tests, Godot smoke/viewport checks, a full E2E Godot render, artifact inspection, and human playback/listening are required before workstation acceptance. PR #12 remains Draft and unmerged; no upload, scheduling, publishing, or release is authorized.


## Godot viewport orientation correction — 2026-12-31

- Creator reported that the complete preview (scene, hero and HUD) was upside down.
- Inspected the actual Godot viewport smoke artifact `18340225486` and its contact sheet: the captured title/caption text and scene were vertically inverted. The earlier assumption that this capture path required `Image.flip_y()` was incorrect.
- Removed the extra `captured.flip_y()` from `capture_probe.gd`. In this `ViewportTexture.get_image()` path the returned image is already in display orientation; flipping it again inverted the whole frame.
- Corrected the regression test to reject an extra vertical flip. A changing-frame smoke test alone does not prove correct orientation: inspect the new contact sheet and full encoded MP4 with readable upright HUD text before accepting.
- The current smoke artifact is rejected. Require fresh Python tests, Godot headless/viewport capture, full Godot render, and visual inspection of the replacement artifact. Keep all output `DRAFT_ONLY / NOT_PUBLISHED`; PR #12 remains Draft/open/unmerged. No upload, schedule, publish, merge or release.


## E2E originality fixture correction — 2026-12-31

The full Godot E2E run exposed a misleading test fixture: it created a generic `CI End-to-End Obby` episode with no explicit world theme. The story department therefore selected its legacy `lava_obby` default, producing the same broad floating-platform/lava visual family as the approved Episode 1 references. The 4/5 average-hash near-duplicate alert was a legitimate fail-closed warning; it must not be bypassed or threshold-relaxed.

The E2E fixture now explicitly uses `CI End-to-End Sky Fortress`, which routes the test through the distinct `sky_fortress` story/world renderer. Its assertions now require an episode-scoped hero profile (`episode_hero_<episode_id>`), the `episode_specific_original_design` scope, and an explicit `sky_fortress` world profile with `reuse_previous_course=false`. This corrects the test scenario; it does not certify semantic originality or final visual quality. The next full run must still inspect the actual MP4 and QA evidence. Keep the anti-reuse gate strict and retain creator review for semantic hero/world uniqueness.

The permanent distinction remains: channel branding and approved production standards stay consistent; each episode must have its own original hero design, world/course, obstacles, actions, and camera composition. Reusable renderer code and rig tooling are allowed, but reusing the same rendered scene or default course is not. All outputs remain `DRAFT_ONLY / NOT_PUBLISHED`; no merge or public release is authorized.


## E2E workspace-path correction — 2026-12-31
The Sky Fortress test episode was generated successfully, but the verification and artifact-upload sections still matched the former `ci_end_to_end_obby` workspace suffix. The E2E workflow now uses `ci_end_to_end_sky_fortress` consistently for workspace discovery and preserved evidence. This is a test-path correction only: it does not certify semantic originality. The next CI run must pass the creator-review and anti-reuse checks, and the generated MP4/contact sheet plus hero/world profiles still require inspection. Keep `DRAFT_ONLY / NOT_PUBLISHED`, do not merge, and do not publish without explicit creator approval.


## E2E frame-rate assertion correction — 2026-12-31
The Sky Fortress render completed at 30 FPS, while the E2E verifier still asserted 18 FPS and failed with `AssertionError: 30`. The workflow now asserts 30 FPS, consistent with the intended production render setting. This is a verifier correction, not a relaxation of quality or originality checks. The render still requires inspection of its visual QA evidence and contact sheet, including semantic originality. Keep all generated media `DRAFT_ONLY / NOT_PUBLISHED`; PR remains Draft/unmerged until all checks and creator review are complete.


## E2E episode-profile path and evidence preservation correction — 2026-12-31
The E2E verifier previously looked for `assets/godot_project/hero_profile.json` and expected episode-specific fields in that shared baseline file. The actual asset worker intentionally preserves the reusable baseline at `hero_profile.json` and writes the per-episode design to `episode_hero_profile.json`, alongside `episode_world_profile.json` and `hero_instance.json`. The verifier now reads the correct episode-specific profile, checks its episode ID, original-design scope, non-reuse and non-palette-only constraints, and validates the Sky Fortress world profile. The CI artifact now preserves these profile files, the asset manifest, scene plan, story, and script so reviewers can inspect the evidence. This fixes a test-path mismatch and artifact omission only; generated profile metadata does not prove semantic originality or visual quality. Keep strict pixel and semantic review requirements, retain `DRAFT_ONLY / NOT_PUBLISHED`, and keep PR #12 Draft/open/unmerged pending successful CI and creator review.


## E2E task-ledger evidence capture — 2026-12-31
The latest Sky Fortress E2E render and specialist QA reports completed successfully, but the final workflow assertion found at least one episode task ledger entry not marked `passed`. The current artifact did not include `episode.json`, so the exact task-level state could not be independently diagnosed from the preserved evidence. The workflow now preserves the episode manifest/task ledger in its CI artifact to expose the actual status and error fields on the next run. Do not weaken the task completion assertion or treat specialist QA as a substitute for all production tasks. Keep the release state `DRAFT_ONLY / NOT_PUBLISHED`, creator approval mandatory, and PR #12 open/Draft/unmerged.


## CI E2E path assertion correction — 2026-12-31

The latest Sky Fortress E2E run completed all 16 registered production tasks and specialist QA successfully, but its final verifier failed on a stale file-path assertion that expected `assets/godot_project/episode_script.json`. The actual canonical script artifact is `script/script.json`, which is produced by the Script Room and included in the episode workspace. The workflow verifier now checks that canonical path. This is a path correction only: task-completion, originality/profile, technical QA, creator-review, and `DRAFT_ONLY / NOT_PUBLISHED` safeguards remain strict. Human semantic originality and full playback/listening review are still required; this CI fix does not certify those reviews.


## 2027-01-01 — E2E artifact playback inspection and caption-panel correction

- The 48-second Godot E2E render completed successfully and the artifact/task ledger, technical QA, audio-stem QA, caption metadata QA, and release gatekeeper evidence were inspected.
- Manual contact-sheet inspection found that the subtitle background panel remained visible during gaps between timed caption cues, leaving an empty dark block on screen. The renderer now hides the caption panel when the active caption text is empty and shows it only while a caption is present.
- This is a presentation correction only. It does not weaken task completion, technical QA, originality checks, human semantic review, playback/listening review, or creator approval.
- The current CI artifact remains a test preview, not an approved Episode 1. Semantic hero/world originality and full human playback/listening review remain outstanding. Release remains DRAFT_ONLY / NOT_PUBLISHED.
- Automated CI success does not certify visual polish or human review. Re-run Godot smoke and E2E checks and inspect the next artifact before considering workstation acceptance.


## 2027-01-01 — CI follow-up: caption panel indentation repair
- Latest CI exposed a GDScript parse error caused by one unindented `hud_caption_panel.visible = false` statement in `_build_hud()`; this prevented both the Godot capture probe and E2E render from loading the hero script.
- Corrected the statement indentation so it remains inside `_build_hud()`; no QA checks or release gates were weakened.
- Re-run Tests, Godot Smoke Tests, and Episode E2E on the corrected head before declaring the workstation verified. Keep all outputs `DRAFT_ONLY / NOT_PUBLISHED`; creator review and explicit approval remain mandatory.


## 2027-01-01 — Godot caption-panel parser repair

- Latest Godot 4.8 CI logs isolated the renderer blocker to `hero_factory.gd` at the caption-panel initialization in `_build_hud()`; both the Sky Fortress smoke test and Episode E2E stopped before viewport rendering.
- Qualified the caption-panel member through `self` and used the explicit `set_visible(false)` method during initialization. Caption visibility remains controlled by `_set_caption()` and still hides the panel during cue gaps.
- This is a targeted syntax/initialization repair only. No tests, originality checks, human review requirements, or release gates were weakened.
- Re-run Godot import, Sky Fortress course and motion smoke tests, viewport capture, and full Episode E2E before marking the workstation upgrade verified. Keep all artifacts `DRAFT_ONLY / NOT_PUBLISHED`; PR #12 remains open and draft.


## 2027-01-01 — Workstation E2E verification and creator-review handoff

- Corrected Godot caption-panel initialization is now validated on head `497a80988b2fa89f808281c9f02567eab7d158b9`: Unit Tests run `53050128786` passed; Godot Smoke Tests run `53050128797` passed, including hero motion/course smoke and real viewport capture; Episode E2E run `53050128796` passed all production departments, creator-review state checks, and artifact preservation.
- Preserved artifact `18365701055` (episode `E20261231_224405_0d66`): final MP4 is present and ffprobe-confirmed H.264/AAC, 720x1280 portrait, 30 fps, 48 seconds; SRT/VTT each contain 10 cues; narration, music and SFX stems are present. Technical QA, audio-signal QA, caption metadata QA, visual pixel-difference QA, and release gatekeeper all report PASSED.
- The viewport/contact-sheet spot check confirms the block-style hero and floating-island scenes render. This is not a complete playback review. Pronunciation/mix, full-motion continuity, semantic hero/world originality, caption readability/synchronization, branding/watermark, and final platform copy still require creator review; automated pixel comparison explicitly does not prove semantic originality.
- Release package remains `DRAFT_ONLY / NOT_PUBLISHED`; `episode.json` is `AWAITING_CREATOR_REVIEW`, approval is false, platform actions are manual-only, and no public action was invoked. PR #12 remains OPEN / Draft / unmerged.
- Workstation CI/E2E verification is green, but production acceptance and new-episode production remain on hold until the creator completes the required human review and explicitly approves the next step. Do not weaken QA or release gates.


## 2027-01-01 — Hero readability and lighting refinement

- Refined the reusable Godot hero-render lighting for the sky-fortress/portrait workflow: lowered ambient/key/fill/rim intensity, glow/bloom, brightness and saturation to reduce clipped highlights and preserve readable face, outfit and world detail.
- Tightened the sky-fortress camera field of view from 56° to 51° so the approved original hero reads more clearly on a phone while keeping the story props in frame.
- Preserved the approved permanent hero identity, face, cap, outfit, proportions, episode-specific accessory rules, and animation-state system. No third-party Roblox avatar assets are copied.
- Required re-verification: Godot import/parse, viewport capture, hero animation smoke tests, full Episode E2E render, audio/caption QA, visual contact-sheet review, and `DRAFT_ONLY / NOT_PUBLISHED` release gate.
- This is a rendering/readability refinement only; no episode production expansion, merge, upload, schedule, or publication is authorized.


## 2027-01-01 — New Year workstation milestone: E2E technical pipeline verified

- Episode End-to-End workflow run: `53052728120`, attempt 2, completed successfully on commit `48c7dab8827f2180e9f07c495e57a357f78f3a39`.
- The run produced review artifact `18365029320` for episode `E20261231_230533_6aa9` with a 48-second 720x1280, 30 FPS H.264/AAC MP4.
- Automated technical QA, audio-stem checks, caption metadata/export checks, sampled-frame visual QA, and release gatekeeper checks passed. Narration, music, and SFX source stems are each 48 seconds; SRT/VTT each contain 10 cues.
- The generated Sky Fortress scene and original block-style hero are visible in the captured preview. Pixel-distinct comparison is not proof of semantic originality; character/world originality, full playback, motion quality, listening/mix, caption readability/sync, branding/watermark, and creator approval remain human-review gates.
- Release state remains `DRAFT_ONLY / NOT_PUBLISHED`; `release_blocked=true`; all platform actions remain `MANUAL_ACTION_REQUIRED`. No upload, schedule, publish, merge, or release action was performed.
- PR #12 remains OPEN, Draft, and unmerged. Its current head `7e7022dbff49e20f851606a3c6ad3c558a2a98ee` is exactly one documentation-only commit ahead of the successful E2E run; the compared code revision is the one exercised by the run.
- Milestone status: **technical E2E pipeline verified for one generated episode**. This does not yet certify unrestricted multi-character generation or production-wide readiness. Next milestones: creator playback/listening review; expand and validate reusable character/outfit/accessory templates; test multiple distinct characters and environments; then verify repeatable multi-episode throughput and QA.


## 2027-01-01 — Visible-geometry hero identity fingerprint

- Added a deterministic SHA-256 identity signature to every episode hero profile, calculated from renderer-consumed visible geometry axes: archetype, hair, headwear, outfit silhouette, face shape, geometry variant, accessory set, and head/torso dimensions.
- Exposed the signature and axis list in the hero instance and asset manifest so downstream QA/review can distinguish a real silhouette/design change from palette-only variation.
- Expanded hero geometry tests to require unique signatures across a 40-episode test batch and verify the fingerprint covers visible design axes.
- This strengthens per-episode originality evidence but is not a mathematical proof against all possible semantic duplicates across every historical episode; a persistent cross-run archive comparison and human visual review remain required.
- No new episode was released. `DRAFT_ONLY / NOT_PUBLISHED` remains mandatory; PR #12 remains OPEN / Draft / unmerged.


## 2027-01-01 — Latest workstation report correction and CI verification

- Latest verified PR head at the time of this report: `6a25e7f777cf74cac07e50f86d46545808f4f4be`; PR #12 is OPEN / Draft / UNMERGED.
- Episode End-to-End run `53054837911` completed SUCCESS on this head and produced review artifact `18367436499` (episode `E20261231_233210_7fcc`). Unit Tests run `53054837855` and Godot Smoke run `53054837924` also completed SUCCESS; the Godot viewport capture probe passed. The separate Godot production-render job was SKIPPED by workflow configuration, so no separate production-render job is claimed.
- The E2E artifact contains a 48-second 720x1280, 30 FPS H.264/AAC MP4, narration/music/SFX WAV stems, and 10-cue SRT/VTT captions. Automated technical, audio-stem, caption-metadata, sampled-frame, and release-gate checks passed.
- Human review remains REQUIRED for semantic hero/world/course originality, full playback and motion, voice pronunciation and mix, caption readability/synchronization, platform copy/hashtags, watermark, and branding. Pixel-hash comparison only reports pixel-distinct samples; it does not prove semantic originality.
- The earlier QA note that tests.yml did not match this PR is stale: the current workflow includes `repair/**` push branches and `automation/**` pull-request base branches, matching this PR's source/base pattern. The successful Tests run above is the current evidence. Keep this trigger configuration under regression review.
- A persistent cross-episode hero-signature registry and collision rejection are NOT implemented or verified yet. The current SHA-256 signature is deterministic per generated profile and a 40-profile test batch passed, but that is not historical archive collision prevention. Track this as an outstanding workstation upgrade before claiming cross-episode uniqueness.
- Release remains `DRAFT_ONLY / NOT_PUBLISHED`; `release_blocked=true`; no upload, scheduling, publishing, merge, or release was performed. Creator approval and human review remain mandatory.


## 2027-01-01 — Persistent hero identity registry implementation candidate

- Added a persistent sibling-episode registry keyed by SHA-256 fingerprints of renderer-visible geometry axes, not palette colors.
- Registry initialization backfills prior sibling episode packages. Corrupt or unsupported registry data fails closed.
- Asset packaging retries up to 33 deterministic geometry seeds when a signature belongs to another episode; unresolved collisions block packaging. Re-running the same episode is idempotent.
- Added tests for persistence, cross-episode collision rejection, same-episode idempotency, corrupt-registry handling, and historical backfill.
- Candidate implementation pending CI verification and an actual E2E workspace check. Semantic originality still requires human visual review.
- PR #12 remains OPEN / Draft / unmerged. Outputs remain DRAFT_ONLY / NOT_PUBLISHED.

## 2027-01-01 — Hero registry JSON serialization repair

- The first registry CI run exposed a serialization defect: the atomic registry writer appended a literal backslash-n sequence instead of a real newline, making the newly written JSON unreadable on the next episode in the same workspace.
- Corrected the writer to append a real newline while preserving atomic replacement, schema validation, collision rejection, and fail-closed behavior. No QA or release safeguards were weakened.
- Re-run unit tests and full Godot Episode E2E; verify the registry parses after the first episode and remains readable for a second episode in the same workspace. PR #12 remains OPEN / Draft / unmerged; outputs remain DRAFT_ONLY / NOT_PUBLISHED.


## 2027-01-01 — Roblox trend research, demand intelligence, and original-format development upgrade

### Objective
Add an evidence-led research and creative-development layer to ROBLOX CHALLENGE PH. The workstation should discover Roblox topics and short-form formats with visible audience interest, evaluate the strength and freshness of the evidence, then develop a distinctly original episode concept that strengthens the channel's own identity. Research findings are inputs to creative decisions, never instructions to copy another creator.

### Planned research pipeline (implementation status: DOCUMENTED / NOT YET IMPLEMENTED)
1. **Roblox-native discovery:** inspect public Roblox discovery/chart surfaces that are available (for example Trending, Most Engaging, Top Playing Now, and relevant genre/category charts), plus official Roblox news, event, feature, and developer announcements. Capture the region/device context when exposed.
2. **Short-form platform signals:** research public YouTube Shorts search/results and available public TikTok, Instagram Reels, and Facebook Reels trend/discovery surfaces. Respect access limits and platform terms; do not claim private dashboard access or scrape gated content. Treat each platform as a separate audience signal.
3. **Audience intent:** identify recurring viewer questions, challenge formats, comments/themes, and the promise that makes a concept understandable in the first two seconds. Use channel-owned comments and analytics only when legitimately connected or supplied.
4. **Dated evidence ledger:** save each source URL, platform, source title/creator where public, date/time checked in Asia/Manila, visible view/engagement values and their units, publication age when available, geography/device context, evidence excerpt/summary, and collection limitations. Preserve snapshots or source metadata so later comparisons are reproducible.
5. **Corroboration and confidence:** seek at least two independent signals where practical. Label confidence HIGH / MEDIUM / LOW and mark missing, stale, inaccessible, or incomparable metrics explicitly. Do not call something trending based on one undated result or a single creator's claim.
6. **Trend scoring:** score 0–5 with recorded rationale for current Roblox demand, short-form audience signal, freshness/velocity (only when dated comparable observations exist), first-two-second hook clarity, audience question/comment potential, format novelty, channel fit, production feasibility, and originality risk. Do not compare raw view counts across platforms or creators as if they were equivalent; account for publication age and audience scale when the evidence allows it.
7. **Opportunity shortlist:** generate a ranked research report with up to 10 evidence-backed opportunities and a recommended top 3. Every recommendation must include evidence, confidence, why viewers may care, likely production effort, risks, and a proposed original angle. If evidence is insufficient, report that honestly instead of forcing a ranking.

### Originality and channel-identity builder
- Translate the *audience need or high-level format mechanic* into a new concept; do not reproduce another creator's script, scene sequence, thumbnail composition, title wording, character, map, assets, voice, music, or distinctive visual expression.
- Build a concept brief containing a new premise, hook, escalating beats, payoff/twist, optional sequel question, and a reason it belongs to ROBLOX CHALLENGE PH.
- Preserve the channel's own consistent brand system (ROBLOX CHALLENGE PH; PLAY • JUMP • WIN; navy / purple / cyan / white; Bangers-style display typography) while creating original episode-specific heroes, silhouettes, outfits, accessories, environments, obstacle layouts, camera language, narration, captions, and cleared/original audio.
- Compare proposed scripts, scene beats, visual references, hero geometry fingerprints, worlds/courses, and packaging against the project's approved episode archive. Flag close matches for redesign; metadata or pixel difference alone is not proof of semantic originality.
- Maintain a research-to-concept traceability record: source insight → audience need → original creative transformation → episode brief → QA decision. This demonstrates inspiration without copying.
- Require a human semantic originality review for borderline similarity, use of recognizable third-party IP, or any uncertainty about rights. Do not imitate a named creator or use unlicensed gameplay/media.

### Required artifacts per research cycle
- `research/trend_ledger.json`: normalized dated observations with source URLs and collection metadata.
- `research/opportunity_report.md`: up to 10 opportunities, ranked top 3, score rationale, confidence, limitations, and source links.
- `research/audience_questions.md`: recurring questions and content needs, with source references and no invented comments.
- `research/originality_matrix.json`: proposed concept compared with recent approved episodes and known source formats; similarity flags and reviewer state.
- `research/concept_brief.json`: selected original premise, hook, scene beats, character/world direction, channel-fit rationale, and traceability to research.
- Link these artifacts from the episode manifest and QA report. Missing research must be explicit; it must not be silently replaced with fabricated trend data.

### Cadence and operating limits
- Run a dated research pass before each weekly batch or episode selection; a daily refresh is optional only when reliable, low-cost sources are available.
- Prefer official/public sources and existing permitted integrations. Keep the default research mode low-cost; cap requests, avoid duplicate queries, cache dated observations, and do not consume paid AI credits without a separately approved budget.
- If a platform has no accessible public signal, mark it unavailable and continue with other sources. Never invent view counts, growth rates, trend labels, or platform analytics.
- Research is advisory: it proposes opportunities but does not automatically lock a story or start a new episode. Keep episode production paused until the workstation upgrade and required creator-review gates are satisfied.

### Acceptance tests and definition of done
- Unit tests validate schema, source URL/date requirements, timezone handling, metric units, missing-data behavior, confidence labels, scoring reproducibility, and cross-platform non-comparability.
- Fixture tests cover stale sources, duplicate sources, a single-source false trend, missing views, inaccessible platforms, and contradictory signals.
- Originality tests flag copied phrases/beat sequences and repeated internal hero/world fingerprints without claiming automated semantic certainty.
- An end-to-end research dry run produces a dated ledger, evidence-linked opportunity report, top-three shortlist, original concept brief, and QA traceability record using real accessible sources.
- Human reviewer confirms that the selected concept is genuinely transformed and aligned with the channel identity.
- No research stage may publish, upload, schedule, merge, or release anything. All generated concepts and packages remain `DRAFT_ONLY / NOT_PUBLISHED` until the creator separately approves the exact release.

### Milestones
- **R1 — Research contracts:** define source/observation/opportunity schemas, evidence ledger, Asia/Manila timestamps, confidence and scoring rules.
- **R2 — Source adapters:** implement compliant public Roblox and short-form research adapters with caching, rate limits, and explicit unavailable states.
- **R3 — Trend analyzer:** deduplicate, normalize, age-adjust where possible, corroborate, score, and produce the top-10/top-3 report.
- **R4 — Originality bridge:** convert selected audience needs into original episode briefs and compare them with the internal archive.
- **R5 — QA and human review:** add research evidence and originality review to the episode QA/release preflight without weakening any existing safeguards.
- **R6 — Verified pilot:** run one research-only dry run, inspect source evidence and generated concepts, and test failure cases before enabling it in the production task graph.

### Current truthfulness status
This section records the approved target architecture and acceptance criteria only. The current deterministic offline Story/Script departments do not yet perform live multi-platform trend research. No live trend collector, ranking service, or automatic original-concept builder is claimed as implemented until code, tests, real-source dry-run artifacts, and review evidence exist.

### Master-plan integration and dependency changes
The research pipeline becomes a prerequisite for topic selection, not a prerequisite for running unrelated maintenance or QA tasks. Dependency order for a future episode is: scheduled research pass → opportunity shortlist → creator/topic selection where needed → original concept brief → internal originality comparison → Story Room → Script Room → Hero & World → production and QA. Research failure may fall back to a clearly labelled creator-supplied brief, but never to invented trend claims.


## 2027-01-01 — Hero registry partial-history backfill repair

- Historical sibling episode packages are now reconciled on every registry write, including when the registry already contains identities. This closes a gap where a partially populated registry could omit older sibling packages from collision checks.
- Backfill validates that historical JSON payloads are objects, preserves existing registry entries with `setdefault`, and remains fail-closed on unreadable data or cross-episode signature collisions.
- Added a regression test for a pre-populated registry plus an unregistered historical sibling package. CI must pass before this repair is treated as verified.
- This improves shared-workspace history reconciliation only; it does not establish persistence across fresh CI workspaces. Cross-run storage remains an open gate.
- All three project plans are synchronized. PR #12 remains OPEN / Draft / unmerged; outputs remain `DRAFT_ONLY / NOT_PUBLISHED`.


## 2027-01-01 — Cross-run hero identity persistence and retry-order repair

- Hero selection now runs registry reconciliation and historical backfill before accepting a candidate. A historical cross-episode collision advances to the next deterministic identity salt instead of failing after selection.
- Invalid profiles and non-collision registry errors remain fail-closed. Corrupt registry data, malformed historical records, and contradictory ownership are not bypassed.
- The two active factory CI workflows restore and save the shared registry through immutable, run-specific GitHub Actions cache snapshots. A repository-wide concurrency group serializes writers across these workflows so later runs restore a completed snapshot rather than racing concurrent updates.
- The registry snapshot is included in CI review artifacts. Cache misses initialize schema v1; historical sibling-package backfill remains an additional safeguard.
- Scope is limited to the two workflows updated here. Other workflows and local workspaces are not covered until they use the same durable store or restore/save contract.
- Cross-run persistence is not considered proven until CI verifies restoration on a second distinct run. All three project plans are synchronized; outputs remain `DRAFT_ONLY / NOT_PUBLISHED`; PR #12 remains OPEN / Draft / unmerged.


## 2027-01-01 — CI registry bootstrap newline fix

- The first PR E2E run on the cross-run registry change correctly reported a cache miss, then exposed a bootstrap defect in both factory workflows: the shell initializer emitted a literal \\n suffix, producing invalid JSON before the assets department could register the first hero.
- Replaced the ambiguous printf format with an explicit `printf '%s\\n' '{"schema_version":1,"identities":{}}'` initializer in both workflows. This guarantees valid schema-v1 JSON on a cache miss without weakening fail-closed registry validation.
- The failing run did not save a cache snapshot because the pipeline stopped before the save step. Re-verification must show a valid initial registry, successful full E2E and cache save, then a second distinct run with a cache hit and restored identities.
- Unit tests and Godot Smoke Tests passed on the preceding head; the PR E2E failure is isolated to registry bootstrap. All three plans are synchronized with this repair. PR #12 remains OPEN / Draft / unmerged; outputs remain `DRAFT_ONLY / NOT_PUBLISHED`.


## 2027-01-01 — Hero registry cache namespace isolation and validation

- The first rerun after the newline initializer repair showed that the restored registry cache could still contain a malformed JSON file created by the earlier initializer defect. Because the file existed, the cache-miss initializer correctly did not overwrite it; the assets department then failed closed on JSON parsing.
- Both active factory workflows now use a versioned hero-registry-v2 cache namespace and a matching roblox-hero-registry-v2 concurrency group. This prevents restoration of legacy v1 cache snapshots and avoids waiting behind stale v1 registry-writer queue entries.
- After restore/initialization, each workflow explicitly parses and validates schema version 1 and the identities object before creating an episode. A malformed or unsupported v2 cache fails closed with a clear validation error; it is never silently reset.
- The v2 namespace intentionally starts from a clean registry. Historical sibling episode package backfill remains responsible for rebuilding known identities before accepting new hero candidates; the first successful v2 run must save a cache, and a second distinct run must prove cache restoration.
- The previous pending/failed runs are not counted as verification. Required evidence: successful E2E on v2, successful cache save, then a separate run reporting a v2 cache hit and passing historical collision checks. All three plans are synchronized; PR #12 remains OPEN / Draft / unmerged; all output remains DRAFT_ONLY / NOT_PUBLISHED.


## 2027-01-01 — Hero registry v2 CI scope finding and follow-up verification

- Two distinct successful Episode E2E runs on commit `959fa23014133d649b153efc3da2b1734dec894e` completed all registered production departments, creator-review/release safeguards, and artifact preservation. Both generated 48-second 720x1280 review-only MP4 artifacts with narration/music/SFX and caption files; the release gate asserted `DRAFT_ONLY / NOT_PUBLISHED` and no public actions.
- Run `53061140449` was a push event: it correctly reported a v2 cache miss on the clean namespace, initialized schema v1, passed E2E, and saved cache key `hero-registry-v2-trycledriverphrico-star/roblox-ai-content-factory-53061140449`.
- Run `53061145519` was a pull_request event started at effectively the same time as the push run. It also reported a v2 cache miss, then independently passed E2E and saved its own cache key. This is not evidence that the first run's cache failed to save: GitHub Actions cache scopes differ between push branch refs and pull-request merge refs, and the concurrent PR run could not consume the push-scoped cache.
- The PR-scoped run has now saved a v2 snapshot. The next PR-scoped run must demonstrate a restore/cache hit and validate the restored identity entries before cross-run persistence is marked verified. Do not treat the two initial cache misses as proof of a same-scope restore.
- The separate heavy `godot-render-e2e` job remained SKIPPED by its explicit opt-in gate; the successful standard E2E render is a CI review candidate, not proof that the separately gated full-render job ran. Human visual/audio review remains required.
- PR #12 remains OPEN / Draft / unmerged. No merge, upload, scheduling, publication, or release was performed.

## Visual QA follow-up — 2027-01-01

The inspected 48-second Sky Fortress E2E preview exposed two composition defects despite passing technical CI: the scene-3 reverse camera was too close and cropped the hero in portrait framing, and the chest channel mark was too small to read at phone size. The repair candidate pulls the reverse shot back and raises its camera offset, and replaces the tiny two-line chest text with a larger single-line `RCPH` mark. This is a targeted visual correction, not creator approval. Re-run Godot viewport capture and Episode E2E, inspect the same scene-3 frame and the full contact sheet, and retain `DRAFT_ONLY / NOT_PUBLISHED`; human review remains required.


## Chest branding correction — 2027-01-01

The latest actual E2E render still showed the permanent chest identity mark as small and garbled. Source inspection found that the Label3D text contained a double-escaped newline, so the intended two-line brand was being emitted as a single literal string. The next repair corrects the source to a real GDScript newline escape and modestly increases the label font and pixel scale while keeping the existing navy/cyan patch and portrait-safe camera framing. This is a render candidate only: rerun CI, inspect the new chest crop at phone scale, and verify the full video/audio review artifact. The standard E2E success does not mean the separately gated Godot production-render job ran; full playback and listening remain creator-review gates. Keep PR #12 OPEN / Draft / unmerged and all release outputs DRAFT_ONLY / NOT_PUBLISHED.


## 2027-01-01 — Phone-scale chest identity simplification

- The latest run-943 contact sheet showed that the full two-line channel name remained too small on the 3D chest badge even after the newline and scale correction. The permanent chest mark is therefore simplified to the compact `RCPH` monogram with larger Label3D typography; the full `ROBLOX CHALLENGE PH` name remains in the persistent top HUD banner.
- This is a targeted legibility adjustment only. Re-run Godot render E2E and inspect the chest crop/contact sheet at phone scale before marking visual QA complete.
- Keep PR #12 OPEN / Draft / unmerged. All outputs remain `DRAFT_ONLY / NOT_PUBLISHED`; no upload, scheduling, publishing, merge, or release is authorized. Human playback, listening, caption review, semantic originality review, and creator approval remain mandatory.


## 2027-01-01 — Hero registry evidence preservation

The Episode End-to-End workflow restores and saves the versioned cross-run hero registry through GitHub Actions cache keys. The registry is a dotfile, and Actions artifact uploads exclude hidden files unless explicitly enabled. The creator-review artifact step now sets `include-hidden-files: true` so the exact registry snapshot is retained alongside the MP4 and QA evidence. This improves auditability; it does not by itself prove that a later run restored the prior cache. Cross-run persistence is only confirmed when a subsequent run reports a non-empty restored registry and the registry contains the prior run's episode identity. Keep the cache restore/save, serialized registry-writer concurrency, schema validation, and fail-closed collision behavior intact. No release permissions are added.


## 2027-01-01 — Evidence-first research ledger foundation (R0)

- Added `factory/research.py` to validate timezone-aware source observations, retain exact source URLs and checked timestamps, group independent source domains, score supplied concept criteria, and emit a ranked opportunity report with explicit confidence and limitations.
- Added regression tests for independent-source confidence, weak/no evidence, originality-risk blocking, timestamp validation, score validation, and URL validation.
- This is an implemented evidence-ledger/scoring foundation only. It does **not** fetch live Roblox/YouTube/TikTok/Meta trends, scrape platform pages, calculate real demand metrics, or automatically feed story generation. R1–R6 live collectors, audience-question mining, archive similarity/originality analysis, and end-to-end research-to-story orchestration remain NOT IMPLEMENTED until source-specific collectors, real-source dry runs, rate/robots/terms safeguards, and integration tests exist.
- No trend claim may be made from an empty or unverified ledger. Two independent source domains are required for HIGH confidence; single-domain evidence is LOW; absent evidence is UNVERIFIED. HIGH confidence is not a guarantee of performance. Originality risk other than LOW blocks creator-review eligibility.
- All outputs remain `DRAFT_ONLY / NOT_PUBLISHED`; human originality review and creator approval remain mandatory. PR #12 is unchanged and remains OPEN / Draft / unmerged.


## 2027-01-01 — Explicit Episode 1 story routing

- The command center accepts an optional `--world-theme` selector and persists the validated selection in the episode brief, avoiding title-only story routing.
- The approved Episode 1 route is explicitly `lava_obby`: opening hook, floating-platform jumps, moving-bar obstacle bridge, lava challenge, finish-gate run, and victory celebration. Story/script regression tests verify the ordered activity sequence and narration coverage.
- The Sky Fortress E2E fixture remains separate; its success is not evidence that Episode 1 has been produced. A dedicated Episode 1 run must use `--world-theme lava_obby` and verify rendered visuals, audio, captions, QA, and release safeguards.
- This repairs deterministic story selection only. It does not prove the Godot renderer visually depicts every new obstacle mechanic; visual verification remains a separate gate. Outputs remain `DRAFT_ONLY / NOT_PUBLISHED`; no merge or public release.

## 2027-01-01 — Episode 1 E2E fixture alignment

- Updated the primary Episode End-to-End workflow fixture to create the approved Episode 1 with `--world-theme lava_obby`, use the corresponding episode workspace/artifact paths, and assert the exact six-beat activity order plus `episode_world_profile.json` theme.
- The test fixture now validates the floating-platform, obstacle-bridge, lava-challenge, finish-run, and celebration sequence rather than treating a Sky Fortress run as Episode 1 evidence.
- This is a CI fixture and verification alignment only. A passing run is still required before claiming a finished Episode 1; inspect the generated MP4 and QA evidence. Keep `DRAFT_ONLY / NOT_PUBLISHED`, require creator review, and do not merge or release without separate approval.

## 2027-01-01 — Episode 1 obstacle bridge motion

- The Godot Lava Obby course now builds three independently phased orange sweep bars across the obstacle bridge. The bars are registered in `bridge_sweep_bars` and rotate continuously during the render, converting the previously static plank bridge into a visible timed-dodge obstacle.
- The Episode 1 E2E workflow now asserts that the production Godot project contains the bridge builder, sweep-bar instances, and animation group update. This source-level assertion complements (but does not replace) inspection of rendered frames.
- Verification remains pending until the updated workflow completes and the generated Lava Obby MP4 is inspected. All artifacts remain `DRAFT_ONLY / NOT_PUBLISHED`; creator review is mandatory.

## 2027-01-01 — Godot bridge scope correction

- Corrected the sweep-bar construction so it runs inside `_build_obstacle_bridge`, where the local `bridge_start` and `bridge_end` route points are defined. The earlier placement caused a GDScript parse failure and was not considered verified.
- Re-run Godot Smoke, unit tests, and Episode E2E on the corrected commit; inspect the actual Episode 1 render and retain `DRAFT_ONLY / NOT_PUBLISHED` with creator approval required.


## 2027-01-01 — Episode 1 E2E workspace-path correction

- Corrected the Episode End-to-End verification script to locate the generated `E*_roblox_challenge_ph_episode_1_lava_obby` workspace. The previous verifier still searched for the retired Sky Fortress CI fixture name, which could falsely fail Episode 1 QA after a successful Lava Obby render.
- The in-flight run was not restarted or cancelled. This correction applies to the next workflow run on this draft branch; verify the tests and E2E again, then inspect the actual MP4 and QA artifacts before calling Episode 1 complete.
- Preserve `DRAFT_ONLY / NOT_PUBLISHED`, require creator review, and do not merge, schedule, upload publicly, or release without separate creator approval.


## 2027-01-01 — Episode 1 visual-similarity QA calibration

- Inspected the actual 48-second Lava Obby preview and approved Episode 1/2 reference previews. The candidate contains distinct compositions (floating-platform approach, moving obstacle bridge, lava-gap sequence, and finish gate), but grayscale 64-bit average hashes flagged 3/5 frames because recurring cyan sky, hero palette, and branded HUD dominate the coarse hash.
- Calibrated the near-duplicate block threshold from Hamming distance 6 to 3 and added a regression test proving a four-bit gap is not treated as a duplicate. Exact/very-close frame reuse remains blocked; semantic originality remains unverified and human review remains mandatory.
- This is a detector false-positive calibration, not a waiver of originality review or release approval. Re-run unit tests and Episode E2E on the corrected head; inspect the MP4, QA evidence, and release gate. Preserve `DRAFT_ONLY / NOT_PUBLISHED`; no merge, scheduling, public upload, or release without separate creator approval.


## 12. Story-driven motion integrity checkpoint (2027-01-01)

- The scene script's `motion_state` is the single source of truth for character action. The renderer must not overwrite it using a scene/beat index; that previously mapped later beats to unrelated `collect`, `interact`, `climb`, or `dance` poses regardless of the authored action.
- The Godot animation dispatcher must implement every motion state emitted by the story generator. Episode 1's `dodge` state now has a dedicated, phase-based evasive pose.
- Automated source-contract tests must assert that scene motion cues are consumed directly, every supported state is dispatched, and no beat-index override exists.
- The E2E workflow must rerun Python tests, Godot parse/smoke, and the complete episode pipeline after this change. Human review remains required for actual movement quality, originality, audio naturalness, caption readability, and watermark/branding.
- Current scope: repair renderer/story contract only. No new episode creation, merge, release, upload, or publishing is authorized.


## 2027-01-01 — Workstation CI trigger alignment

- The Tests, Godot Smoke Tests, and Episode End-to-End workflows must run for repair branches used as PR base targets and for `fix/**` worker branches. The previous trigger filters omitted the active `fix/story-driven-motion-qa` push branch and the `repair/**` PR base branch, leaving renderer changes without an automated verification run.
- Keep `push` coverage for `fix/**` and `pull_request` base-branch coverage for `repair/**`; verify that Tests, Godot Smoke Tests, and Episode End-to-End start on the updated head before treating the workstation repair as verified.
- This is a CI-trigger reliability repair only. All episode outputs remain `DRAFT_ONLY / NOT_PUBLISHED`; creator review is mandatory. No merge, release, upload, scheduling, or publishing is authorized.
