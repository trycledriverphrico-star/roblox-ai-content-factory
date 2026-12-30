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

## 13. Complete workstation worker organization and responsibilities

The workstation must operate as a coordinated production team, not as a loose collection of scripts. A worker is a bounded software/AI role with a defined input contract, output contract, dependencies, validation rules, retry policy, and evidence trail. A worker must never claim work is complete merely because it ran.

### 13.1 Command Center / Executive Producer
- Own the episode task ledger and dispatch work to the correct specialist workers.
- Convert the approved episode brief into small, independently verifiable tasks.
- Assign each task an owner, inputs, dependencies, expected files/data, acceptance criteria, timeout, retry budget, and evidence location.
- Track queued, ready, running, passed, failed, blocked, awaiting-human-review, and changes-requested states.
- Prevent downstream workers from running when required inputs are missing, stale, invalid, or failed.
- Re-plan only affected downstream tasks after a safe fix; do not unnecessarily rerun successful expensive work.
- Produce a concise workstation report showing completed work, blockers, evidence, and next action.

### 13.2 Research and Trend Intelligence Worker
- Collect dated, source-linked Roblox and short-form audience signals as defined in the demand-intelligence section.
- Separate verified facts, observations, assumptions, and creative proposals.
- Score candidate concepts and flag originality/IP risk.
- Never invent trend evidence, audience metrics, or platform guidance.

### 13.3 Creative Producer / Story Architect
- Turn the selected evidence-backed idea into an original, family-friendly episode brief.
- Define the hook, story problem, escalating beats, activity variety, emotional payoff, runtime, and platform adaptation.
- Check that every promised hook payoff is present in the scene plan.
- Reject repetitive or unsupported concepts before asset production.

### 13.4 Script and Continuity Worker
- Create narration, dialogue, scene descriptions, action cues, timing, caption text, and sound cues from the approved story.
- Maintain continuity of character, props, locations, objective, and cause/effect between scenes.
- Produce a structured scene manifest that downstream workers can parse; avoid ambiguous prose-only directions.
- Check narration length against target runtime and flag timing conflicts early.

### 13.5 Hero Designer / Hero Builder
- Design a genuinely new episode-specific 3D hero, not a recolored prior character.
- Produce a character specification: silhouette, proportions, face/expression, hair/headwear, outfit shape, palette, accessories, materials, rig requirements, and allowed animation states.
- Build or assemble the actual usable character model/scene assets through the configured renderer or asset pipeline.
- Verify the hero is visible, readable at phone size, friendly, consistent across scenes, and distinguishable from approved prior heroes.
- Deliver model/scene files, identity manifest, preview renders, and evidence; if the current toolchain cannot build a required feature, report a blocker rather than substituting a placeholder.

### 13.6 World and Level Builder
- Design and construct a new episode-specific environment, course layout, landmarks, lighting, background, playable route, and scene transitions.
- Ensure locations are spatially distinct and navigable, with clear foreground/midground/background composition.
- Build the actual renderable world, not just a concept image or text description.
- Deliver scene files, world/route manifest, landmark list, collision/navigation evidence, and preview frames.
- Compare against previous approved worlds and flag visual or semantic reuse.

### 13.7 Prop, Puzzle, and Obstacle Builder
- Create the episode's unique collectibles, mechanisms, interactive props, puzzles, gates, lifts, obstacles, and payoff objects.
- Specify interaction states (idle, approached, activated, solved, collected, opened, completed) and visible feedback for each.
- Ensure every story-critical prop is large and clear enough to read in a vertical mobile frame.
- Provide asset files, interaction/state definitions, and evidence that the props appear and respond in the actual render.

### 13.8 Animation Director / Animation Editor
- Convert each scene action into explicit character, prop, camera, and environment animation tracks.
- Define key poses, transitions, timing, easing, motion paths, anticipation, action, and follow-through.
- Ensure actions are visibly different between beats: exploration, pickup, interaction, puzzle solving, riding/climbing/gliding, reveal, and celebration as appropriate.
- Check foot/hand contact, object attachment, lift/vehicle movement, pose continuity, and camera readability.
- Validate animation in rendered frame sequences and motion previews; source code or animation keyframes alone do not prove visible motion.
- Flag static, jittery, clipped, occluded, or physically confusing movement.

### 13.9 Camera and Cinematography Director
- Set portrait-safe framing, camera targets, shot sizes, movement, focus, transitions, and safe areas.
- Keep the hero and story-critical object visible together when the action requires it.
- Avoid camera drift, empty opening frames, overly tight tracking, obstructed props, unreadable scale, and abrupt cuts.
- Verify shots using representative frames and a full-motion review.

### 13.10 Voice and Narration Worker
- Generate or prepare the approved consistent English female narration voice.
- Validate that the actual audio file exists, is decodable, intelligible, correctly ordered, and within the target duration.
- Record voice model/engine, voice identity, generation settings, segment timing, and provenance.
- Do not silently substitute a different voice or leave a text-only/silent render.

### 13.11 Music and Sound Design Worker
- Add original or properly licensed music, ambience, and action-specific sound effects.
- Align sound effects to visible actions and transitions.
- Check loudness, clipping, silence, masking, balance, and ending fade.
- Keep source/provenance and license evidence for every non-original audio asset.
- Signal-level checks are necessary but do not replace listening review.

### 13.12 Caption and Localization Worker
- Generate captions from the final approved narration/script and measured audio timing.
- Deliver SRT, VTT, and machine-readable cue manifest where supported.
- Check cue bounds, reading speed, line length, spelling, contrast, safe areas, and synchronization.
- Do not claim word-level sync unless it has been measured and verified.

### 13.13 Video Editor / Compositor
- Assemble the actual rendered scenes, narration, music, SFX, captions, transitions, and channel branding into the final vertical MP4.
- Enforce 9:16 output, target resolution/frame rate, consistent visual treatment, and platform-safe margins.
- Verify the encoded file with media probing and decode/playback checks.
- Ensure no placeholder cards, unintended black frames, missing scenes, watermark, or silent narration track remains.
- Produce a new artifact hash and build manifest for every changed render.

### 13.14 Thumbnail and Platform Packaging Worker
- Create a finished thumbnail asset, not merely a design brief or SVG concept, when the target platform requires a raster image.
- Prepare platform-specific title, description, hashtags, cover/thumbnail, captions, and comment prompt for YouTube Shorts, Facebook Reels, and TikTok.
- Ensure all copy truthfully describes the actual rendered episode and respects each platform's format and current rules.
- Keep metadata drafts separate; never connect these tasks to an automatic publish action.

### 13.15 QA Auditor / Review Producer
- Independently audit outputs from all production workers against the approved brief and acceptance criteria.
- Check file integrity, scene count/order, hero/world identity, prop presence, animation/motion, camera framing, audio, captions, branding, platform package, and provenance.
- Inspect the actual rendered MP4 at opening, every beat, transitions, and ending; sample frames are evidence but do not replace full playback.
- Listen to the complete audio mix; report machine checks separately from human listening requirements.
- Compare multiple frames and semantic features against approved prior episodes; pixel hashes alone cannot establish originality.
- Issue a structured pass/fail report with exact evidence, timestamps/frame references, failed criteria, severity, and recommended owner for remediation.
- QA must be independent of the worker whose output it audits. No self-certification for critical creative gates.

### 13.16 Godot / Render Engineer
- Own scene assembly, renderer integration, materials, lighting, rig compatibility, camera binding, animation playback, and final render configuration.
- Run parser/import preflight and a short smoke render before a full episode render.
- Confirm all expected scene identifiers and activity cues map to the intended renderer scenes.
- Preserve render logs, engine version, configuration, output metadata, and artifact hash.

### 13.17 Preflight Validator
- Run before expensive rendering: Python syntax/tests, GDScript parse checks, asset existence/import checks, scene/beat mapping checks, missing dependency checks, and output-path validation.
- Fail early with a precise diagnostic and responsible file/worker.
- Validate that each required beat has at least one renderable action, prop, camera instruction, and evidence probe.
- Block full render when parser or structural checks fail.

### 13.18 Safe Code Patcher / Repair Worker
- Diagnose failures from actual logs and reproduce them with the smallest relevant test.
- Apply narrow, structured patches that preserve file boundaries and newline/indentation; do not concatenate independently fetched source chunks.
- Fetch the complete current file before whole-file replacement and verify the expected branch/head/blob SHA to avoid stale writes.
- Add a regression test for every repaired deterministic defect.
- Run targeted tests, parser/preflight, then the affected workflow.
- Never make broad creative or architectural changes without escalation. Do not modify the protected base branch when work belongs on an existing draft feature branch.
- Keep a patch log: root cause, changed files, test evidence, commit, and rerun result.

### 13.19 Release Gatekeeper and Artifact Librarian
- Verify exact artifact identity, hash, review evidence, approval record, and destination before any release-related action.
- Default to DRAFT_ONLY / NOT_PUBLISHED and block all public actions without separate explicit creator authorization for the exact artifact and destination.
- Maintain immutable links/records for draft previews, QA reports, metadata, captions, and review decisions.
- A new render invalidates approval of a previous render unless the creator explicitly reviews and approves the new exact artifact.

## 14. Worker task contracts and handoff rules

Every task must use a structured contract containing:
- task_id, episode_id, worker_role, task_goal, priority, status, attempt_count, max_attempts;
- input references and input hashes;
- dependency task_ids and dependency states;
- required output paths/types and output hashes;
- acceptance criteria written as testable statements;
- validation command/check and result;
- logs, timestamps, tool/engine versions, and evidence references;
- blocker reason, severity, remediation owner, and next allowed action.

Handoff rules:
1. A worker starts only when all required dependencies are PASSED and inputs are current.
2. A worker returns its outputs plus a machine-readable completion report.
3. The orchestrator validates output existence, nonzero size, schema, hash, and task-specific acceptance criteria; file existence alone is insufficient.
4. A failed task blocks its dependents and records the exact reason.
5. Only deterministic, low-risk failures may enter the bounded repair loop.
6. Subjective creative choices, semantic originality, licensing ambiguity, and approval decisions require human escalation.
7. Any upstream change invalidates dependent outputs whose inputs changed; unaffected tasks remain reusable.
8. The final review bundle must identify which checks are machine verified and which still require human review.

## 15. Command Center task graph and production stages

The default task graph should be configurable per episode, but normally follow this order:

1. Research intelligence → concept selection.
2. Creative producer → story brief and beat map.
3. Script/continuity → timed script and scene manifest.
4. Hero designer/builder + world/level builder + prop/puzzle builder (parallel after approved brief).
5. Animation director/editor + camera director (after models, world, and props are available).
6. Voice/narration + music/SFX + caption preparation (parallel where dependencies permit; final caption timing must use measured voice).
7. Render engineer → preflight → scene assembly and test render.
8. Video editor/compositor → final MP4 and platform variants.
9. Thumbnail/metadata worker → platform-specific review package.
10. QA auditor → independent technical, visual, audio, caption, identity, and package audit.
11. Safe repair worker → bounded remediation and rerun of affected tasks.
12. Creator review → changes requested or approval for the exact artifact.
13. Release gatekeeper → remains blocked unless a separate explicit release authorization is recorded.
14. Analytics worker → only after an approved and verified release, using real platform data.

The Command Center must display each specialist as a distinct worker lane, show queued/running/blocked/passed states, and make dependencies and blockers visible. If the current implementation is not yet capable of a specialist role, mark it PLANNED or NOT_IMPLEMENTED; do not pretend a worker exists because its name appears in documentation.

## 16. Worker quality scorecards and production acceptance

Each worker must have:
- clear role instructions and a versioned task template;
- input/output schemas and examples;
- deterministic validation where possible;
- unit/integration tests for its contract;
- observable logs and evidence;
- explicit failure modes and bounded retry rules;
- a named downstream consumer;
- a clear distinction between automated pass and human approval.

Episode-level acceptance requires all of the following:
- A genuinely new hero model and readable silhouette.
- A distinct world/course with original landmarks and props.
- Every required story beat visibly rendered with clear cause/effect.
- Distinct, readable character animation and camera direction.
- Complete narration, original/licensed music, and synchronized SFX.
- Accurate, readable, synchronized captions.
- Finished 9:16 MP4, platform-ready thumbnail assets, and platform-specific metadata.
- Full technical validation and independent QA evidence.
- Actual full video playback and full audio listening by a human reviewer.
- Creator approval of the exact artifact before any release action.

## 17. Implementation roadmap for the expanded workstation

Implement in small, testable increments, prioritizing correctness and faster feedback over adding empty worker labels.

### Phase A — Reliability foundation
1. Structured task contracts and dependency-aware dispatch in Command Center.
2. Preflight Validator for Python, GDScript, assets, scene mapping, and short smoke render.
3. Safe Code Patcher with full-file/structured edits, newline preservation, stale-SHA protection, regression tests, and bounded reruns.
4. Separate automated QA status from the human-review/release hold.
5. Accurate worker registry: implemented, partial, planned, blocked, with real capability evidence.

### Phase B — Creative production workers
6. Hero Designer/Builder with 3D silhouette and identity acceptance checks.
7. World/Level Builder and Prop/Puzzle/Obstacle Builder with scene manifests.
8. Animation Director/Editor with action tracks, motion previews, and occlusion checks.
9. Camera Director with portrait framing and story-object visibility tests.
10. Render Engineer with parser/import preflight and low-cost preview render.

### Phase C — Finishing and independent QA
11. Voice, Music/SFX, and Caption workers with timing and provenance evidence.
12. Video Editor/Compositor for final MP4 assembly and platform-safe outputs.
13. Thumbnail and platform-specific packaging worker.
14. Independent QA Auditor that inspects actual media and produces timestamped findings.
15. Review-bundle packaging with verified artifact hashes and creator checklist.

### Phase D — Controlled operations and improvement
16. Bounded repair/retry loop that re-runs only affected work.
17. One-command episode production with live task ledger and clear blocker reporting.
18. Creator review and exact-artifact approval gate.
19. Post-release analytics feedback using verified platform metrics only.

No phase is considered implemented until its code, tests, workflow integration, and actual output evidence exist. Documentation of a proposed worker is not proof that the worker has been built or connected.

## 18. Resource efficiency and tool-selection policy

- Prefer existing local/open-source tools and reusable assets when they meet quality requirements.
- Avoid spending paid credits on repeated full renders when preflight, unit tests, parser checks, or low-resolution previews can catch the defect first.
- Cache valid intermediate outputs by content hash; invalidate only when inputs change.
- Use one shared episode manifest as the source of truth for story, hero, world, animation, camera, narration, captions, audio, render, and metadata.
- Keep optional integrations behind replaceable adapters so a free/local tool can be substituted without redesigning the whole workstation.
- Never assume a named external service, AI model, editor, or worker is installed, free, connected, or authorized. Verify availability and cost before use.
- If a required capability is unavailable, report the limitation and offer a feasible implementation path; do not fabricate completed assets or claim the workstation can do work it cannot yet do.
- Optimize for fewer manual steps, faster early error detection, and verified quality—not merely more parallel workers or more automation calls.

