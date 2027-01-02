# ROBLOX CHALLENGE PH — CONTENT MASTER PLAN

Status: GOVERNING DIRECTION / DRAFT ONLY / NOT PUBLISHED
Master plan ID: roblox-challenge-ph-content-masterplan-v1
Scope: ROBLOX CHALLENGE PH only. Single creative source of truth for every worker and production run.

## Channel promise
Original, family-friendly Roblox-inspired 3D adventure/challenge shorts with clear objectives, varied visible actions, expressive original characters and satisfying payoffs. Never misrepresent original animation as recorded Roblox gameplay.

## Locked creative direction
- Story shape: immediate visual hook, clear objective, escalating varied actions, payoff/reveal and concise ending.
- First 1–2 seconds show the actual problem/action; no logo-only intro.
- Original Roblox-inspired blocky 3D characters/worlds; navy, purple, cyan and white palette; vertical 9:16.
- Preserve approved hero identity, full-body readable action and expressive face.
- Clear English narration, synchronized readable captions, original or rights-cleared music/SFX.
- Accurate platform-specific titles, descriptions, hashtags and YouTube tags.
- Never copy another game's characters, maps, UI, dialogue, music, footage or proprietary assets.
- All outputs remain DRAFT_ONLY / NOT_PUBLISHED until creator approval.

## Current selected story direction
THE LAST WIND BEACON: SKY ISLAND RESCUE is the selected researched concept, not proof of completion:
1. Explore the fading sky island and discover a map.
2. Collect three wind keys in distinct locations.
3. Solve a visible symbol-console puzzle.
4. Ride a wind lift to the beacon platform.
5. Restore the beacon, reveal the secret sky garden and friendly cloud sprites, then celebrate.
Every beat must appear in the actual rendered MP4. Unsupported actions/props are blocking gaps, never silently replaced by unrelated scenes or repetitive filler.

## Worker alignment protocol
Before starting, every worker receives a task-specific action card from the episode manifest. It states master-plan ID, mission, required inputs/output, episode title lock, invariants and prohibited deviations. Workers may improve execution quality but cannot silently change story promise, beat order, hero identity, visual style, format, brand or release state. Missing/conflicting direction means BLOCKED / NEEDS_REVIEW, not improvisation.

## Change control
Changes to channel promise, selected story, beat order, hero identity, visual style, platform format or release boundary require impact analysis and creator approval before downstream work. Routine implementation fixes may proceed only when they preserve the locked direction.

## Acceptance
A run starts only after master-plan identity and every worker action card pass preflight. Runtime rechecks the lock immediately before each worker starts. Passed worker results record master-plan ID and action-card task ID. QA compares actual output with the same direction. Technical pass never replaces creator review.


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


Verification run coordination: after the workflow-trigger and documentation synchronization commits, allow the newest branch-head CI attempt to finish before making further commits, so concurrency cancellation does not invalidate the final verification.


## Creator follow-up — fix gait drift and enforce RCPH-only chest mark (2027-01-01)
- Artifact contact-sheet review prompted a source audit. Found two concrete regressions: an older full `ROBLOX CHALLENGE PH` chest patch was still layered after the newer `RCPH` mark, and run counter-sway used per-frame `+=` rotations that could accumulate/drift.
- Removed the legacy full-brand chest patch so the clothing identity remains `RCPH`; the full channel brand remains in HUD/metadata.
- Added a locomotion-specific pose helper with opposing arm/leg swing for walk, run and climb; resets torso/head local rotations before each state and computes sway from phase, not accumulated frame deltas.
- Added source regression assertions for the compact identity, opposing gait, pose reset and non-accumulating sway. Fresh Godot render and human playback review remain required; all outputs stay `DRAFT_ONLY / NOT_PUBLISHED`.


## 2027-01-02 — Episode 4 Run 158 final QA decision

Run 158 passed automated technical checks, but review of the rendered contact sheet, script, captions, voice manifest, thumbnail, and media metadata identified release blockers:

- The final narration segment was only 4.008 seconds long and ended at 34.258s, leaving about 5.7 seconds of the 40-second ending without spoken narration.
- The victory gesture blend began fading at 7s into the final scene and reached zero at 9s, creating an overly long held pose before the end.
- The generated thumbnail uses a flat vector illustration while the episode render uses a procedural 3D block-style hero and 3D course; the visual identity mismatch must be corrected before release.
- Automated pixel-difference checks do not establish semantic originality. The procedural hero/world provenance is documented, but a human review of the final full playback remains mandatory.

Corrective action in this revision: extend the final spoken line to “Solved! Safe path found! Did you spot the pattern?” and sustain the victory gesture through 9.8s of the final scene before a short deliberate hold. Re-run the full render, audio decode/level checks, caption readability/timing review, and visual review. The thumbnail mismatch remains a separate release blocker until the thumbnail is derived from or closely matches the actual 3D render.

Release remains DRAFT_ONLY / NOT_PUBLISHED. No merge, upload, scheduling, or publishing is authorized by this QA correction.


### 2027-01-02 — Thumbnail text-fit regression correction
- Run #168 produced a real-frame 16:9 thumbnail, but inspection found its long headline exceeded the text panel and was clipped.
- Updated the thumbnail composer to wrap long headlines and reduce font size within a fixed safe width; added a long-headline regression test.
- The current manually corrected thumbnail is a draft artifact only. The source fix requires its own CI run and a newly generated thumbnail before it can be called pipeline-verified. DRAFT_ONLY / NOT_PUBLISHED.


## 2027-01-02 — Episode 4 post-timeline foot-contact correction
- Source audit found the post-script victory hold reset the hero root to the raw final route point, bypassing the Seven Doors shoe-sole clearance used during the active timeline. This could make the feet sink into the finish platform after the last scene ended.
- The post-timeline victory hold now applies the same episode-scoped foot-clearance helper. Other world themes remain unchanged because their helper value is zero.
- Added a regression assertion for the final hold and the theme-scoped clearance. A fresh full unit run and Godot draft render are required; this source correction is not yet render-verified.
- Preserve DRAFT_ONLY / NOT_PUBLISHED; creator playback review remains required. No merge, upload, scheduling or publication is authorized.


## January 2, 2027 — RCPH channel identity and camera legibility correction
- The hero's clothing mark remains **RCPH only**; it is not replaced by the full channel name.
- Increase the 3D chest mark's physical text size and contrast so it remains legible after portrait-video downscaling.
- Episode 4 camera presets favor the hero's front three-quarter side and keep the face/chest identity visible while preserving the gate action.
- Regression tests assert the logo sizing/contrast setup and the camera framing anchor. A successful source test is not proof of final visual quality: inspect the new full render at phone size before creator approval.
- Status remains `DRAFT_ONLY / NOT_PUBLISHED`; no merge or release is authorized.


## January 2, 2027 — Episode 4 ending-motion hold correction
- Human frame-grid inspection of Run #184 showed the final victory hold settling into an effectively static pose during the ending.
- The alternating arm wave and subtle torso/head follow-through now reduce to a restrained 22% amplitude rather than fading completely, preserving a living final beat without distracting from the end card.
- The regression test now asserts the sustained motion blend. A fresh complete test/render run and full-speed playback review are required before claiming the correction works visually.
- This is a source-level correction only until the new artifact is inspected. Keep `DRAFT_ONLY / NOT_PUBLISHED`; no merge, upload, scheduling, or public release is authorized.


## January 2, 2027 — GDScript syntax regression caught and corrected
- The first CI pass caught a malformed escaped newline in the ending-motion source edit; Godot reported `wave_blend` undeclared because the declaration remained inside a comment.
- Corrected the source to a real newline and preserved the restrained 22% ending-motion blend.
- The full Godot parser/smoke test and new Episode 4 render must pass before this correction can be considered verified. This is a fail-closed quality gate; no release state changes.


## January 2, 2027 — Episode 4 CI trigger routing
- The PR validation branch targets `production/episode4-seven-doors`, but the dedicated Episode 4 workflow previously listened only to PRs targeting `automation/specialist-worker-quality-batch`; therefore the dedicated render gate did not run for this PR.
- Expanded the dedicated workflow PR target filter to include `production/episode4-*`, so Episode 4 source revisions reach the correct render/test gate. This workflow routing change is documented and must be verified by a fresh run.


## January 2, 2027 — Episode 4 Run #185 fresh-render verification
- The dedicated Episode 4 workflow was confirmed to trigger on PR #18's `production/episode4-seven-doors` base and completed successfully for head commit `d7e03242246f0de09d12bdd5faa634c8d3e379a3` (run #185; run ID `53276144438`).
- All 17 workflow steps passed, including the full unit/regression suite, Godot 4.8 production render, source narration/music/SFX non-silence checks, full MP4 decode, 720x1280/30 FPS/40-second stream verification, thumbnail extraction from the actual render, package QA, and draft artifact upload.
- Artifact: `EPISODE 4 SEVEN DOORS - DRAFT ONLY - NOT RELEASE`; artifact ID `18456797599`. The 40-second MP4 is 7,461,561 bytes with H.264 video and AAC audio. Caption QA reports 8 cues aligned to measured voice segments; AAC true peak is -3.7 dBFS.
- Contact-sheet inspection confirms the RCPH hero, seven-door environment, scene variation, and readable story beats. Pixel-distance QA found no near-duplicate sampled frames against the approved Episode 1/2 reference hashes (minimum observed Hamming distance 12; threshold 6).
- **Semantic originality is not certified by pixel hashes.** Full-speed playback, motion quality, narration/music/SFX listening, caption legibility, watermark/branding, thumbnail, and platform metadata still require creator/human review. Automated QA is technical only.
- Keep the release gate fail-closed: `DRAFT_ONLY / NOT_PUBLISHED`, creator approval required, no upload, scheduling, merge, or public release authorized.


## January 2, 2027 — Episode 4 victory motion visibility pass
- Review of Run #185's ending-strip frames showed the alternating victory gesture remained too restrained to read clearly at phone size. This is a visual legibility finding, not a CI failure.
- Increased the alternating shoulder wave to 0.44 radians, elbow follow-through to 0.22, torso bounce to 0.10, head follow-through to 0.10, and retained a 0.38 minimum motion blend through the final hold. The goal is readable, fluid celebration without excessive motion.
- Updated regression assertions. Run #186 was already rendering the preceding revision; a fresh full render on this correction is required. Do not treat Run #186 as verification of this newer change.
- Keep creator review and semantic originality review mandatory; release remains DRAFT_ONLY / NOT_PUBLISHED. No merge, upload, scheduling, or publication authorized.

- Symmetry pass: left and right elbow follow-through are both asserted at 0.22 radians to avoid an unintended side-to-side mismatch.


## 2027-01-02 Episode 4 visible victory-wave correction
- Run #185 frame review showed the final celebration still read nearly static at phone size. Source review identified the rig-axis mismatch: arm pivots extend along local -Y, so the prior X-axis-only oscillation mostly moved the block arms through depth.
- Episode 4 now uses a restrained alternating Z-axis shoulder wave for a camera-facing raised-arm silhouette, with reduced X-axis swing, symmetric elbow response, and a small torso counter-sway. This is a targeted animation correction, not a claim of visual acceptance.
- Regression coverage checks both shoulder Z-axis wave directions and the revised symmetric motion. Fresh render, full-speed playback and human review remain mandatory before approval. DRAFT_ONLY / NOT_PUBLISHED; no merge or release authorized.

 
### 2027-01-02 — Worker registry truthfulness and specialist access correction
- Corrected worker status resolution so any role with a registered dedicated specialist handler is reported `ACTIVE`; the roadmap's initial `PLANNED` label can no longer mask an implemented handler. Roles served only by shared department handlers remain `PARTIAL`; unimplemented roles remain `PLANNED`.
- Added a regression test covering all 29 role IDs and requiring the `ACTIVE` set to match the actual specialist handler registry exactly. This prevents inflated staffing claims and stale status labels.
- Exposed the Episode Hero Identity Designer and Rendered Video Reuse Auditor through the same manual specialist-run CLI as the other dedicated specialists.
- This is a registry/control-plane correction, not completion of all 29 workers. The remaining shared/partial roles still need dedicated execution contracts, independently verifiable outputs, failure recovery and integration evidence. No episode is authorized to proceed to release based on registry status alone.
- PR remains OPEN / DRAFT / UNMERGED; all assets remain DRAFT_ONLY / NOT_PUBLISHED.

 
### 2027-01-02 — Role-specific contracts for the full 29-role workforce
- Added a versioned role contract catalogue for every registered worker role. Each contract records accountable department, explicit input and output artifacts, upstream dependencies, and acceptance criteria; all share required result/evidence fields, common quality gates and the DRAFT_ONLY/no-publication boundary.
- Added tests that require exact coverage of all 29 registry roles, reject unknown roles, and ensure a passed worker result cannot omit output/evidence.
- Contract definition is deliberately separate from implementation status. This does not promote PARTIAL or PLANNED roles to ACTIVE; a role only becomes ACTIVE after its dedicated handler actually executes and emits verifiable evidence. Integration, fault-recovery and multi-episode creative acceptance testing remain outstanding.
- PR #18 stays OPEN / DRAFT / UNMERGED. No upload, schedule, merge or public release is authorized.


### 2027-01-02 — Integration regression: fail-closed hero identity fixture
- CI exposed that the command-center integration fixture does not create all episode-specific hero identity artifacts. The production gate correctly blocked that incomplete hero package; the prior test incorrectly expected it to pass.
- Updated the test to assert the expected `BLOCKED_HERO_IDENTITY` failure for that deliberately incomplete fixture while still requiring all unrelated specialist outputs to verify. This preserves the fail-closed originality control rather than weakening it to make CI green.
- Fresh end-to-end render acceptance remains required after the unit suite passes. Human semantic review is still required for hero/world/story originality and motion quality.


## 2027-01-02 — Episode 4 phone-first cinematography pass
- The encoded 40-second contact sheet showed a consistently small hero and insufficient shot differentiation despite seven scene IDs. The camera used near-identical distant compositions, weakening facial readability and the action beats.
- Added seven explicit shot intentions with closer framing, scene-specific angle changes, a controlled camera arc, and a tighter victory push-in. The RCPH chest mark and hero face remain on the front-facing camera side.
- Regression tests now guard the shot plan and FOV progression. Passing source tests do not prove the rendered shots work: rerender Episode 4 and inspect all scene transitions and full playback before acceptance. No semantic originality or international-quality claim is made from this change alone.
- Release remains DRAFT_ONLY / NOT_PUBLISHED; creator approval remains required.


## 2027-01-02 — Episode 4 finish landmark camera-clearance fix
- The latest encoded contact sheet exposed a white finish-arch lintel crossing the hero in the final shots. Moved the finish arch behind the final hero position along the route axis and added regression assertions for all three arch members.
- The correction requires a new rendered contact sheet and complete playback inspection before visual acceptance. Technical QA and pixel-distinct comparison do not prove semantic originality or subjective quality. Release remains DRAFT_ONLY / NOT_PUBLISHED.


## 2027-01-02 — Hero identity gate false-negative correction
- Root cause found for intermittent hero specialist failures: geometry variant 0 was incorrectly rejected by Python truthiness despite being a valid deterministic design value. The gate now validates key presence and non-null value, while still requiring a non-empty archetype.
- Added a regression test with geometry variant 0. Full CI and fresh render are required to verify the correction. This does not waive human semantic originality review or change the DRAFT_ONLY / NOT_PUBLISHED boundary.


## 2027-01-02 — Episode 4 front-facing camera correction
- Latest contact-sheet review showed the hero's +X traversal rotation put the face/chest away from several camera positions. Repositioned the action cameras to the front-left side of the hero's -X facing direction; retained the finish arch clearance correction.
- Added shot-position regression assertions. Rerender and visual review remain mandatory; no claim of semantic originality or international-ready quality is made. Release remains DRAFT_ONLY / NOT_PUBLISHED.


## 2027-01-02 — Episode 4 Seven Doors environment-depth pass
- Contact-sheet review found a mostly empty navy void around the gate route. Added layered environment art: seven pairs of rune-lit hall pillars, four large rear arches, a nine-tower skyline, and fourteen subtle floating lanterns. Landmarks are kept outside the route corridor and near-camera action foreground.
- Regression tests guard the presence and placement of these assets. A fresh render/contact sheet, performance check, and full human playback review are still required before acceptance. The visual-quality target remains aspirational until reviewed; no semantic originality or international-ready claim is made.
- PR stays OPEN / DRAFT / UNMERGED; all outputs remain DRAFT_ONLY / NOT_PUBLISHED.


## 2027-01-02 — Godot environment-pass parser fix
- The first render attempt after adding the gate-hall environment failed because Godot 4.8 could not infer pillar_z from a Variant loop value. Changed it to an explicit float declaration and aligned the regression assertion. The unit suite passed but the engine render correctly blocked acceptance; rerun full CI/render before treating this as fixed.
- No release state changes; all assets remain DRAFT_ONLY / NOT_PUBLISHED.


## January 2, 2027 — Episode 4 continuous camera-parallax pass
- Added a bounded, eased per-shot orbit and subtle vertical parallax to the Seven Doors camera path. The motion is deliberately small so the hero's face and RCPH chest mark remain readable while compositions feel less tripod-static.
- Added a regression test for the orbit, vertical drift and smoothed hero tracking. This is source-level evidence only; a fresh Godot render and full-speed playback must confirm there is no camera jitter, obstruction or loss of identity framing.
- Keep pixel-level duplicate screening and semantic originality review separate; neither camera motion nor a passed test certifies story/world originality. Release remains DRAFT_ONLY / NOT_PUBLISHED and creator approval remains mandatory.


## January 2, 2027 — Episode 4 cinematic shot-contrast pass
- Reworked the Seven Doors seven-shot coverage to create stronger lens/scale contrast: wide puzzle establishment, tighter clue insert, low jump angle, reverse-side gate tracking, over-shoulder checkpoint, wide safe-route reveal, and close victory push-in.
- Added source regression assertions for the wide/close/reveal focal lengths and over-shoulder focus bias. The hero remains the focal subject and the RCPH chest mark must remain legible.
- This is a source-level camera improvement only. The new CI render must be inspected for framing, motion smoothness, visual obstruction and shot-to-shot continuity before acceptance. It does not establish semantic originality or international-ready quality.
- All outputs remain DRAFT_ONLY / NOT_PUBLISHED; PR remains OPEN / DRAFT / UNMERGED. No merge or public release is authorized.


## January 2, 2027 — Role-contract result enforcement
- Strengthened the worker control plane so a `passed` result must include every output declared by that role's contract; arbitrary non-empty files no longer satisfy a specialist's acceptance envelope.
- Successful results are rejected if they attempt to leave `DRAFT_ONLY` or mark content as published. Unknown worker IDs are rejected rather than accepted as generic workers.
- Added regression coverage for missing role outputs, publication-boundary violations and unknown roles. This is contract enforcement, not proof that all 29 worker handlers are implemented; dedicated execution, artifact production and independent QA remain required per role.
- All project plans stay aligned: no auto-publishing, no merge, and no release without separate explicit creator approval.


## January 2, 2027 — Worker contract integration compatibility correction
- The first enforcement CI run correctly exposed a migration boundary: legacy department task IDs (story/script/assets/camera/voice/captions/audio/thumbnail) are orchestration stages, not yet dedicated specialist worker IDs. They must not be misclassified as unknown roles while their dedicated handlers are being implemented.
- Added an explicit, bounded legacy task-ID allowlist; all other unknown worker IDs remain rejected. Dedicated specialist roles continue to require their role-declared outputs and the DRAFT_ONLY/unpublished boundary.
- Updated the hero preflight fixture to supply the two artifacts its declared contract actually requires. Re-run the full suite and production render before considering this correction verified.
- This preserves truthful PARTIAL/PLANNED implementation status and does not claim all 29 worker handlers are complete.
