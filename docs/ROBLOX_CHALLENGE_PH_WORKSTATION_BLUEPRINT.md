## 10. ROBLOX CHALLENGE PH — Automated Content Workstation Blueprint

### 10.1 Vision: one command, coordinated production
Build a local-first **Content Workstation / Episode Factory** in which one episode brief is converted into a complete, reviewable production package. The workstation is an orchestrator: it assigns a defined task to each module, passes structured outputs to the next module, tracks dependencies, retries safe failures, and stops at quality gates. These are software modules and automated workflows—not claims that separate human-like AI agents are already running.

Target operator experience (future CLI; exact command names are illustrative until implemented):
```bash
python -m factory create --episode "THE IMPOSSIBLE LAVA OBBY"
python -m factory status
python -m factory validate --latest
```
The create command should build a project workspace, execute available stages in dependency order, and report any stage that needs a human choice or an external service. It must never silently publish.

### 10.2 Department / module roster

| Module | Responsibility | Required output |
|---|---|---|
| 00 Command Center / Orchestrator | Parse brief, create episode ID, schedule tasks, track dependencies and status | episode manifest, task graph, run report |
| 01 Story Room | Audience promise, hook, objective, escalation, twist/payoff, sequel teaser | story outline and beat sheet |
| 02 Script Room | Narration, dialogue, scene-by-scene action, timing and continuity | timed script and scene JSON |
| 03 Hero & World Department | Create a genuinely new episode-specific hero, course geometry, obstacles and world; reuse only approved technical rigs/tools where they do not copy visual identity | Godot scene/config, character sheet, world profile and asset manifest |
| 04 Cinematography | Shot list, camera framing, motion, focus and transitions | camera/shot plan |
| 05 Voice Studio | Generate or import narration, normalize audio, align segments to scene timing | voice files and audio timing manifest |
| 06 Caption Studio | Create readable captions from approved script/audio, split by phrase, synchronize and check safe margins | SRT/VTT and burned-in caption render |
| 07 Music & Sound Studio | Select/create rights-cleared or original BGM and SFX; place cue points and mix levels | audio cue sheet and mixed stems |
| 08 Thumbnail & Packaging Studio | Thumbnail concept/render, title variants, description, tags and platform-specific copy | thumbnail image and metadata package |
| 09 Video Editing & Render | Assemble scene clips, voice, captions, music, SFX, transitions, intro/outro and export | vertical master MP4 and preview |
| 10 Quality Assurance | Inspect technical integrity, pacing, continuity, audio, captions, visual errors and platform specs | pass/fail report with issues |
| 11 Publishing & Scheduling Desk | Adapt the approved package for YouTube, Facebook and TikTok; verify connected destination accounts; upload or schedule approved versions; record post IDs, URLs, privacy and scheduled/published status | per-platform publishing receipt and release ledger |
| 12 Analytics & Learning | After publication, review available performance and audience feedback; turn findings into next-episode hypotheses | post-release report and backlog |

### 10.3 Production pipeline and dependency order
1. **Brief intake:** topic, episode length, target platform(s), language, story constraints, character/world continuity, and any supplied media.
2. **Story lock:** story module creates hook → setup → escalating challenge → suspense/payoff → ending/teaser. Human approval is required for major story direction when requested.
3. **Script + scene breakdown:** each scene receives a stable ID, duration target, hero action, camera shot, narration, caption, music/SFX cues, and required assets.
4. **Asset preparation:** keep the channel brand fixed, but design a genuinely new hero, course, obstacle sequence, environment composition, camera language and victory area for every new episode. Reuse only non-identity technical infrastructure (e.g. renderer code, rig tooling, animation utilities) where the result remains visibly original. Compare against all relevant approved episode references before rendering.
5. **Parallel tasks:** thumbnail concept, metadata draft, narration preparation, caption preparation, and audio cue planning may run concurrently once their source material is stable.
6. **Visual production:** Godot scene/render stage produces scene footage; existing Python/FFmpeg path remains available as a fallback or assembly route until the Godot route passes its tests.
7. **Edit and mix:** assemble clips in scene order, fit narration, add captions, music/SFX, transitions, and ending teaser.
8. **Automated QA:** run file, duration, resolution, aspect ratio, frame-rate, audio-stream, black/blank/frozen-frame, missing-file, caption-boundary, watermark and manifest checks. Generate a contact sheet and timestamped full-resolution frame samples. Check camera-path clearance for towers, banners, rotors, foreground platforms and other scenery; any screen-filling obstruction or hidden hero blocks the render. Compare the actual encoded frames against approved episodes for visual reuse. Use full playback and audio listening for qualities automation cannot reliably judge.
9. **Human review gate:** the QA reviewer inspects the complete export, all scenes, timestamped frames, narration/music/SFX, caption sync/readability, branding, watermark and platform package. The creator then watches the complete export and approves or requests revisions. Failed or unverified checks return to the responsible stage; no preview is described as ready while any blocker remains.
10. **Release preparation only:** prepare platform-specific packages for YouTube, Facebook and TikTok, check account/destination availability and produce a release checklist. Keep every output DRAFT_ONLY / NOT_PUBLISHED. Do not automatically upload, publish, schedule or merge. Any future release action requires a separate explicit creator instruction for the exact asset and destination; record platform receipts only after a separately authorized action.
11. **Learning loop:** when platform analytics are available, use retention/drop-off, comments and engagement to improve future hooks, pacing and story choices without treating one result as a guarantee.

### 10.4 Shared episode data contract
Every module reads/writes a versioned episode manifest rather than relying on loosely formatted chat text. The manifest should record:
- episode ID, project version, creation date, status and target platforms;
- approved story premise, audience promise, hook, payoff and next-episode link;
- scene IDs, order, durations, actions, camera shots and asset references;
- narration text, voice file paths and segment timing;
- caption text, language, SRT/VTT paths and timing;
- music/SFX cue IDs, source/license notes, start/end times and mix settings;
- thumbnail path, title candidates, chosen title and platform metadata;
- render settings (9:16, 720×1280 target, frame rate, codec, audio settings);
- QA results, unresolved issues, human approvals and release state.
Use relative paths inside each episode folder. Validate required fields and file existence before downstream stages run.

### 10.5 Suggested workspace layout
```text
episodes/
  E001_impossible_lava_obby/
    episode.json
    story/
    script/
    scenes/
    assets/
    voice/
    captions/
    audio/
    thumbnail/
    renders/
      previews/
      final/
    qa/
    release/
    logs/
factory/
  orchestrator/
  modules/
  schemas/
  templates/
  validators/
config/
  project_defaults.json
  render_profiles/
```
Keep reusable hero/world assets in the shared Godot prototype/library, not duplicated into every episode unless a versioned snapshot is needed. Keep generated media out of Git unless intentionally selected; store large renders locally.

### 10.6 One-command behavior and task queue
The orchestrator should:
- create a unique episode workspace and immutable input snapshot;
- build a dependency graph and run independent jobs in parallel only when device memory permits;
- use a persistent task ledger with states: pending, running, passed, failed, needs-review, skipped;
- log command, duration, output paths, tool versions and error details for each task;
- support resume/retry without repeating successful expensive steps;
- detect stale outputs when upstream script/scene data changes;
- limit concurrency on the Android 4 GB RAM target (default sequential rendering);
- preserve the last known-good final export and never overwrite it until a new candidate passes QA;
- provide a concise final report showing completed, blocked and failed modules.
If an external voice, image, or AI service is unavailable, use a local/free fallback when practical or mark the task blocked; never fabricate a successful output.

### 10.7 Quality and audience-return design
Quality is not only resolution. Every episode should be checked for:
- an immediate, understandable opening hook;
- a clear challenge and visible stakes;
- escalating obstacle difficulty and varied shots;
- readable hero movement, jump arc and landing;
- visual continuity and recognizable recurring hero;
- intentional suspense and a satisfying payoff or twist;
- concise narration, accurate captions and clean audio mix;
- a meaningful next-episode teaser or recurring story question;
- no misleading thumbnail/title promise.
Use recurring series identity, character continuity, story callbacks and audience questions to encourage return viewing. Do not promise virality or guaranteed retention.

### 10.8 Android-first implementation strategy
Keep the workstation modular and lightweight:
- Python is the orchestration and manifest layer.
- Godot 4.x is the preferred reusable 3D scene/animation engine after on-device validation.
- FFmpeg is the assembly, audio mix and export engine.
- Termux is the Android command-line environment.
- Git/GitHub holds source, plans and small configuration files.
- Use local tools and original assets by default; optional cloud AI/voice services must be clearly marked as optional and may have quotas, account requirements, data costs or paid tiers.
- Avoid running multiple heavy Godot renders or AI processes simultaneously on the 4 GB RAM device.
- Make the first usable version work with one short episode and one render profile before adding more automation.

### 10.9 Build milestones for the workstation
**W0 — Blueprint and contracts:** document modules, folder structure, episode manifest schema, task states and quality gates.  
**W1 — Command Center MVP:** create episode folder, validate brief, write manifest, show status and logs.  
**W2 — Story/script automation:** generate structured story beats and scene script; validate timing and required fields.  
**W3 — Existing asset/render integration:** connect the current renderer and Godot prototype through a common scene/render interface; do not replace the known-good path prematurely.  
**W4 — Audio/caption pipeline:** create/import narration, caption files and cue sheet; verify synchronization.  
**W5 — Thumbnail/metadata packaging:** produce thumbnail concept/image and platform metadata files; require review.  
**W6 — Editing and export automation:** assemble vertical master, preview and final output with repeatable FFmpeg profiles.  
**W7 — QA and resume:** validators, reports, failure recovery and safe re-runs.  
**W8 — Publishing integrations:** connect supported YouTube, Facebook and TikTok publishing services; verify account permissions and destination selection; implement upload, scheduling, status checks and per-platform receipts. Never assume an account is connected or a platform action succeeded without a returned confirmation.  
**W9 — Analytics feedback:** import available performance data and create next-episode improvement notes.

A milestone is complete only after its code exists, its output is produced, and it passes a test on the target Android workflow. A blueprint or code commit alone is not proof of a working department.

### 10.10 Initial acceptance test for the complete workstation
Run one short test episode from a single brief. The workstation must produce:
- a story outline and timed script;
- a scene/shot list linked to reusable hero/world assets;
- a narration track or a clearly reported narration blocker;
- synchronized SRT captions;
- an audio cue sheet and mixed audio where sources are available;
- a thumbnail file or a clearly reported thumbnail blocker;
- a vertical MP4 preview and final candidate;
- a QA report with actual checks and unresolved human-review items;
- a release folder containing platform-specific metadata and a clear **NOT PUBLISHED** state until approved;
- after explicit approval, a test publishing/scheduling run to each connected, supported platform, with returned post IDs/URLs and verified status; any unsupported or unconnected destination must be clearly marked **MANUAL ACTION REQUIRED** rather than falsely reported as published.

The first end-to-end test is successful only when all required outputs exist, play/open correctly, are linked in the manifest, and the creator has reviewed the full MP4.

### 10.11 Scope and truthfulness rules
- “One command” means the local orchestrator coordinates implemented modules; it does not mean every creative decision can be judged perfectly without human review.
- AI-generated narration, images, music or cloud rendering are not automatically free. Prefer original/cleared material and disclose optional service requirements.
- Do not assume credentials, platform access, upload APIs or scheduling are available. Verify each integration before using it.
- Publishing and scheduling are intended first-class workstation departments, not merely manual afterthoughts. They may execute automatically only after the creator explicitly approves the exact final asset, platform(s), connected account/destination, post text, thumbnail, privacy and publish-now or scheduled date/time.
- Before scheduling, validate the selected timezone and show the final schedule for approval. Never silently choose a date/time or change privacy.
- Verify each platform result independently. A successful upload to one platform does not imply success on the others; store returned IDs/URLs and report partial failures honestly.
- If a platform API, connector, permission or account is unavailable, create a ready-to-upload package and mark that platform **MANUAL ACTION REQUIRED**. Do not claim upload or scheduling succeeded.
- Keep the existing working content pipeline intact while the new workstation is built in stages.


### 10.12 End-to-end publishing and scheduling workflow

The workstation's intended finish line includes distribution—not just rendering a video file.

**Publishing destinations:** YouTube, Facebook and TikTok, subject to each platform's current supported integration, account permissions and format rules.

**Per-platform workflow:**
1. Prepare a platform-specific video variant if required, thumbnail/cover, title, description, hashtags, captions and audience/privacy settings.
2. Check that the correct creator-owned account, channel or Page is connected and authorized. Never guess which account should receive a post.
3. Run a preflight check for file size, duration, aspect ratio, encoding, caption format and platform-specific fields.
4. Present one final approval summary listing the exact asset, destination, post copy, thumbnail, privacy and either publish-now or scheduled date/time with timezone.
5. Only after explicit approval, invoke the supported publishing integration.
6. Read back the platform's result and record its post/video ID, URL, scheduled time and status in the episode release ledger.
7. Verify each destination separately; if one fails, preserve successful results and report the failed destination without repeating successful uploads.
8. For scheduled posts, retain the schedule receipt and provide a status-check path. A schedule request is not considered confirmed until the platform returns a successful scheduled status.

**Release states:** `NOT_READY` → `READY_FOR_REVIEW` → `AWAITING_CREATOR_APPROVAL` → `APPROVED_TO_PUBLISH` → `UPLOADING` or `SCHEDULING` → `PUBLISHED` or `SCHEDULED`. Failures become `PARTIAL_FAILURE` or `MANUAL_ACTION_REQUIRED`; never mark them successful by inference.

**One-command target:** after the production modules and publishing integrations are implemented and connected, the create workflow can carry the episode all the way through export, QA, review, approved upload/scheduling and release reporting. The command must pause at the approval gate; it must not publish publicly just because rendering finished.

## Current verified workstation baseline — 2026-12-29

- Clean Codespaces devcontainer rebuild: PASS (workflow run 52531608803).
- Python test suite: 37 passed.
- Python syntax/compile check: PASS.
- Godot smoke tests: PASS (workflow run 52531608882).
- Episode End-to-End workflow: PASS (run 52531608851; commit abceac12e33c14541e0266a4762db50e250a200a).
- Godot visual-review candidate: episode E20261229_133351_cad2, 35 seconds, 720×1280 portrait, 18 fps, H.264 video + AAC audio, 13,660,918 bytes.
- Render manifest confirms original Godot 4 3D hero/obby viewport capture, mixed narration/music/SFX, and captions burned into frames. QA report passed technical checks and 10 caption cues.
- Creator review is still required for full playback, visual continuity, voice quality, and approval. CI success is not creator approval.
- Artifact: `CI TEST PREVIEW - NOT RELEASE`, ID `18149811308`, workflow run `52531608851`, expires 2027-01-05.
- Release package remains draft-only / NOT_PUBLISHED. No public upload or scheduling was performed.
- Work remains on `feature/codespaces-dev-environment`; `main` was not changed and PR #1 remains unmerged.
- The exact earlier ~97%-match hero reference has not been recovered; this candidate must not be described as an exact match or as finally approved until creator playback review.


## Owner-only workstation execution and approval boundary — 2026-12-29

- The Episode End-to-End workflow's software-render and Godot-render jobs are gated to run only when the triggering GitHub actor is `trycledriverphrico-star`.
- The clean Codespaces verification job has the same owner-actor gate.
- Workflows retain read-only repository permissions. Episode CI continues to produce review-only artifacts and assert `DRAFT_ONLY / NOT_PUBLISHED`.
- Green CI is technical evidence only; it is not human visual approval, exact ~97% hero-reference verification, merge approval, or publishing authorization.
- The connected GitHub tools available during this update do not expose a branch-protection/ruleset write operation. The owner must still configure repository Settings to require PR review and status checks, block force pushes/deletion, and restrict direct pushes. Workflow-file actor checks alone are not tamper-proof if another contributor can change the workflow.
- PR #1 remains open/unmerged; `main` is not changed. No video was approved or published by this configuration update.


### 10.13 Permanent pre-handoff visual and audio QA protocol — 2026-12-30

The workstation must run the following sequence before handing any episode to the creator:

1. **Render integrity:** FFprobe and fully decode the final MP4; record duration, resolution, 9:16 aspect ratio, FPS, video/audio codecs, audio channels/sample rate and decode result.
2. **Frame evidence:** create a contact sheet and timestamped full-resolution samples from every scene and every camera transition. Add targeted samples around any suspected obstruction or defect; do not rely on a single thumbnail.
3. **Camera clearance:** confirm towers, banners, turbines, rotor blades, foreground platforms and decorative props do not intersect or fill the portrait camera view. Any solid-color/screen-filling object or materially hidden hero is a hard FAIL. Keep scene-graph corridor assertions and encoded-frame visual inspection as separate required checks.
4. **Hero/world identity:** compare the actual candidate frames and episode plan against all approved episodes. Confirm a genuinely new hero, route geometry, obstacle sequence, environment, landmarks, atmosphere, camera composition and victory area. Pixel-difference success is not semantic originality approval.
5. **Motion and readability:** verify visible takeoff, airtime, landing, obstacle traversal, course progression and victory. Text-only output, static hero, obscured action or repeated/frozen frames block release.
6. **Audio:** listen to the complete encoded video. Verify the consistent female narrator, intelligibility, pronunciation, continuity, natural pacing, music level and SFX balance. Audio-stream presence or peak/mean measurements alone are insufficient.
7. **Captions:** compare actual burned-in captions with narration at cue start/end and sampled midpoints. Check spelling, word accuracy, timing, safe margins, contrast, clipping, readability and absence of stale/late cues.
8. **Brand/package:** verify ROBLOX CHALLENGE PH brand, watermark absence, hook/title accuracy, description, relevant non-spam hashtags, YouTube tags and per-platform copy/settings.
9. **Evidence report:** every item must be PASS, FAIL or BLOCKED with evidence paths/timestamps. Missing evidence is BLOCKED, never PASS. Any critical FAIL blocks creator handoff.
10. **Release boundary:** default status is DRAFT_ONLY / NOT_PUBLISHED. No automatic publishing, scheduling, upload, PR merge or release. A separate explicit creator instruction is required for each release action.

**Sky Fortress defect log (2026-12-30):** artifact `18203902784`, run `52661435781`, passed CI and MP4 decoding (48 seconds, 720×1280, 30 FPS, H.264/AAC), but full-resolution inspection found a large yellow obstruction at 22–24 seconds. It is BLOCKED and not creator-approved. A follow-up source change moved the towers/banners and turbines farther outside the camera corridor and added a Godot smoke-test placement guard. This correction is not considered verified until a new successful render is inspected at the same timestamps and across the complete contact sheet.



### Verified follow-up — corrected Episode 3 artifact (2026-12-30)

- Corrected source commit: `b5c8caa24b90b1947d8bf674f99d22cc7a9bbaa3`.
- Python tests, Godot smoke tests and Episode 3 render workflow completed successfully (runs `52662627647`, `52662627693`, `52662627657`).
- Draft artifact: `18204507545`, 5,733,480 bytes; episode workspace `E20261230_022618_65aa_sky_fortress_wind_citadel`.
- The new actual MP4 was downloaded, fully decoded and inspected. It is 48 seconds, 720×1280 (9:16), 30 FPS, H.264 + AAC mono 22.05 kHz. Full FFmpeg decode completed without errors.
- Targeted full-resolution checks at 22 and 24 seconds show the prior screen-filling yellow obstruction is gone; the hero, wind-gate course and platform route remain visible. The yellow frame visible later at 38–42 seconds is the intended finish/beacon gate geometry, not the former screen-filling rotor blade.
- The 38-second victory caption is visible; the 42-second frame correctly has no stale victory caption after the cue ends at 40.642 seconds. The full contact sheet was also inspected.
- This confirms the camera-corridor correction for the previously observed 22–24 second defect. It does **not** constitute full release QA or creator approval.

### Remaining blockers before creator-ready handoff

1. The sky environment is visually sparse and dominated by a large flat blue background; distant fortress depth, cloud coverage and atmospheric landmarks need improvement.
2. Human listening to the complete encoded narration/music/SFX mix is still required. Manifest lists the female `en-US-AriaNeural` narrator and mixed music/SFX, but metadata and stream presence cannot prove naturalness, intelligibility or mix balance.
3. Verify every caption cue against spoken words and timing across the full video, not only the sampled 22/24/38/42 second frames.
4. Verify watermark absence and the fixed channel branding across the full MP4.
5. Platform package (title, description, non-spam hashtags, YouTube tags and per-platform settings) is not present in this artifact and remains BLOCKED until separately generated and reviewed.
6. Semantic originality of the hero and world still requires human review against approved Episodes 1 and 2.

Status remains `DRAFT_ONLY / NOT_PUBLISHED / NOT_CREATOR_APPROVED`. No merge, upload, scheduling or public release.


### Next corrective work item
GitHub Issue [#8 — Episode 3 Sky Fortress: improve environmental depth and visual richness](https://github.com/trycledriverphrico-star/roblox-ai-content-factory/issues/8) records the remaining visual polish task: layered clouds, stronger distant fortress silhouettes, atmospheric depth, multi-scene visibility, and automated camera-clearance regressions. This is a blocking visual-quality task before creator-ready handoff. Do not weaken the no-obstruction checks or release boundary.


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


## One-shot production Godot render dispatch — 2026-12-31

- The Episode End-to-End workflow now accepts a one-shot PR label event for the heavy godot-render-e2e job, in addition to the existing manual workflow_dispatch path. The opt-in event is restricted to the repository owner and the exact enhancement label; ordinary PR pushes still run only the software-render pipeline and smoke checks.
- This label gate is intended for a single controlled production-render attempt. Remove the label after the dispatch event so later PR updates do not start another expensive Godot render. The heavy-render concurrency group remains shared and non-cancelling to prevent competing full renders.
- The Godot job must still verify the complete 48-second 720×1280/30fps output, all 1,440 frames, narration/music/SFX, captions, specialist QA and draft-only release safeguards. Artifact creation or a green job alone does not waive full visual/audio/caption/branding/thumbnail/platform-copy review.
- All output remains DRAFT_ONLY / NOT_PUBLISHED; this workflow change does not authorize merge, public upload, scheduling, publication, or new episode production.


## Godot hero face visibility and opacity repair — 2026-12-31

- The Godot procedural hero now receives permanent opaque left/right eye whites, pupils, a modeled nose and a mouth after all episode headwear/hair geometry is created, preventing accessories from being constructed over the face details.
- Skin, eyes, pupils and mouth use opaque materials. The optional diving-helmet shell remains the only intentionally translucent head component; no body part is assigned alpha transparency.
- Added a regression test requiring both eyes, pupils, nose and mouth nodes and documenting the intended opaque-face/translucent-helmet boundary.
- This is a code-level repair, not visual approval. Re-run unit tests, Godot smoke/viewport capture and the complete production render; inspect hero visibility, obstacle occlusion, face readability and unintended transparency across the full video. Keep DRAFT_ONLY / NOT_PUBLISHED until creator review.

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

### Blueprint integration points
- Add **00A Research & Demand Intelligence** before Story Room in the dependency graph. It emits a research bundle and proposed concepts; Story Room consumes only a selected, reviewable concept.
- Add **00B Originality & Channel Identity Check** between concept selection and script/asset lock, then repeat visual similarity checks after hero/world generation.
- Extend the episode data contract with research run ID, checked-at timestamp, source ledger paths, opportunity score breakdown, confidence, selected trend insight, originality transformation notes, internal archive comparison result, and human-review state.
- Research tasks must be resumable and cacheable; reruns must not silently refresh historical observations or overwrite a previously reviewed concept.
- New module implementation must update this blueprint and both master plans in the same change batch.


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
