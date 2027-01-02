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


### 10.10 Reliability upgrade — 2027-01-01
- Workflow files must trigger their own CI validation. Do not use a broad `.github/workflows/**` path-ignore rule on the Tests, Episode End-to-End, or dedicated Godot render workflows, because workflow-only changes could otherwise bypass validation.
- The Godot import-cache directory is explicitly created before cache restore so cold runners have a valid path. Keep pip caching; do not cache root-owned apt archive paths unless a later implementation proves reliable write permissions and a measurable benefit.
- Keep all expensive Godot production renders behind one repository-wide concurrency group. Do not launch duplicate heavy renders for the same branch/revision; allow an existing render to finish and then validate the newest exact PR head.
- Treat cache restore/save as its own evidence. A successful job is not proof of a cache hit; inspect logs and report cache state separately.
- On every workflow edit, verify that the workflow itself triggers on the exact changed commit. The current PR #11 revision is `69101f0d5571c3a2b540b5ec3417cdea6524885e`; Tests #1206 passed and Episode E2E #998 passed, while dedicated Godot render #228 was queued behind earlier heavy render work at the time of this update.
- Keep the worker registry honest: roles remain PARTIAL or PLANNED until dedicated handlers and evidence exist. Documentation or a shared department handler alone does not make a specialist ACTIVE.
- Human review remains mandatory for visual originality, full motion/story continuity, full audio listening and mix, caption sync/readability, branding/watermark, thumbnail quality and platform metadata. Machine checks may pass while the creator-review gate remains open.
- All output remains `DRAFT_ONLY / NOT_PUBLISHED`. No merge, public upload, scheduling, publishing, or release is authorized by CI success.


### 10.11 Thumbnail concept correctness — 2027-01-01
- Corrected the Sky Fortress thumbnail SVG so the art depicts the actual floating-island setting, wind beacon, cloud elements, and wind keys instead of reusing the generic lava-course composition.
- Added a regression test requiring the Sky Fortress thumbnail concept to include episode-matched wind/island content and exclude lava references.
- The SVG remains a concept draft, not a final raster export or approved platform thumbnail. Full review and platform-ready export remain outstanding.
- The change does not alter publishing behavior: all outputs remain DRAFT_ONLY / NOT_PUBLISHED.


### 10.12 Raster thumbnail draft generation — 2027-01-01
- The thumbnail department now generates both the editable SVG concept and a 1280x720 PNG preview using the project's required Pillow dependency.
- Platform draft metadata points to the PNG preview; the SVG remains the editable source.
- Added regression assertions that the PNG exists and has exact 1280x720 dimensions.
- The PNG is still an automated draft. Creator review of text fit, visual composition, brand consistency and platform crop is required before use.


### 10.13 Thumbnail acceptance check in CI — 2027-01-01
- Both the software-render Episode E2E and dedicated Godot Episode 3 workflows now verify that `thumbnail/thumbnail_preview.png` exists, is a valid image, is exactly 1280x720, and is the thumbnail referenced by the YouTube draft package.
- This verifies file generation and metadata consistency only; human visual approval remains required.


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

### 10.17 Complete expressive hero and full-body framing — 2027-01-01

- Treat the half-body/cropped-character defect as blocking. Require large phone-readable eyes with pupils, a distinct projecting nose, expressive eyebrows, and a clear friendly smile. Require actual 3D geometry for head, torso, both articulated arms/hands, both legs, and shoes. Widen portrait camera framing for full-body shots. Asset validation, unit tests, and both E2E workflows enforce the geometry contract; inspect new rendered frames and full playback before creator handoff. Preserve approved channel identity and remain DRAFT_ONLY / NOT_PUBLISHED.


### 10.18 Episode 3 render artifact verification — 2027-01-01

- Latest-only Sky Fortress render run completed successfully at commit `8e6497e1f8418e4523f63647eb0b4a60aec3620a`; artifact: `EPISODE 3 SKY FORTRESS - DRAFT ONLY - NOT RELEASE` (11,135,099 bytes).
- Downloaded artifact inspected: MP4 is 48.00 seconds, 720x1280, 30 fps H.264 with AAC audio (8,158,776 bytes); voice narration, music bed, jump/reveal SFX, SRT/VTT captions, 1280x720 thumbnail PNG, contact sheet and release package are present.
- Automated QA passed file/identity/stream/duration/dimension/audio-peak/caption timing checks. It explicitly does not certify semantic originality, full motion, voice/music/SFX quality, caption readability, watermark, or creator approval.
- Initial visual spot-check: face features are visibly readable in a close/medium hero shot; several other shots show the hero from behind or with foreground key/gate overlap. This is a review note, not a failure of the technical render. Full-video playback and creator review remain blocking before handoff/release.
- Keep the package `DRAFT_ONLY / NOT_PUBLISHED`; no merge, upload, or scheduling is authorized by this verification.


### 10.19 Sky Fortress portrait hero framing refinement — 2027-01-01

- Contact-sheet review showed the hero was too small in several wide shots for phone-first facial readability, despite the full-body geometry being present. Tightened all five Sky Fortress shot offsets by approximately 18–20% and reduced camera FOV from 60° to 52° while preserving story-prop focus and portrait-safe head-to-shoes framing.
- Re-render and inspect the complete contact sheet/video before accepting the change. Confirm no head/shoe crops, prop obstruction, or loss of story context. Automated tests passing alone do not certify visual quality.
- Remain `DRAFT_ONLY / NOT_PUBLISHED`; no creator approval or public release implied.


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


### 10.19 Latest end-to-end render evidence — 2027-01-01
- Source revision: `4da27dbf6c11d4b84cb987f981ab9ba3883735a6`; dedicated workflow run `53119258701` completed successfully.
- Artifact: `EPISODE 3 SKY FORTRESS - DRAFT ONLY - NOT RELEASE` (artifact ID `18392454366`, 12,154,389 bytes). Episode ID: `E20270101_092811_1109`.
- Render inspection: H.264/AAC MP4, 720×1280, 30 fps, 48 seconds, 9,172,797 bytes. Automated full decode, audio stream, audio true-peak (-2.6 dBFS), caption timing/alignment, required package files, and fail-closed release checks passed.
- Package includes five scene narration segments, English SRT/VTT (10 cues), music bed, synthesized reveal SFX, thumbnail PNG/SVG, platform metadata for YouTube/Facebook/TikTok, and a multi-scene contact sheet.
- Contact-sheet inspection confirms multiple distinct 3D sky-island scenes, hero presence, wind-key stations, beacon console, lift, and garden reveal. This is a sampled visual check only, not full-motion approval.
- **Open visual issue:** generated 1280×720 thumbnail is a flat graphic and its large title overlaps/obscures the hero's head/face; it does not yet satisfy the expressive-face thumbnail presentation goal. Improve thumbnail composition and add a regression test before considering visual packaging complete.
- **Still blocked:** full MP4 playback/motion review, semantic originality review, narration/music/SFX listening, word-level caption readability/sync, watermark/branding review, and creator approval. Technical QA is not creator approval.
- Release remains `DRAFT_ONLY / NOT_PUBLISHED`; no upload, scheduling, merge, or release was performed. Artifact expires 2027-01-08; preserve/retrieve evidence before expiry.
\n\n## 10.20 Central worker contract and control-plane governance — 2027-01-01\n\n- Added `factory/worker_contract.py` as the single source of truth for worker result envelopes, contract version, common quality gates, and draft-only release state.\n- Worker registry entries inherit the shared contract and quality-gate list; routine global policy changes are made centrally rather than duplicated across each worker. Specialist implementations remain responsible only for their task-specific work and evidence.\n- Preflight validates any supplied worker result envelope before a task graph is accepted, including contract version, worker identity, status, output paths, and evidence references. Passed results require both outputs and evidence.\n- Regression tests cover shared contract consistency, valid/invalid worker envelopes, and preservation of the release boundary. Existing legacy tasks without a worker-result envelope remain compatible during migration; new worker integrations must emit the standard envelope.\n- This is a control-plane foundation, not a claim that every listed specialist is fully implemented. Worker statuses remain honest. All artifacts remain `DRAFT_ONLY / NOT_PUBLISHED`; no merge, upload, scheduling, or release is authorized.\n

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


## Creator follow-up — fix gait drift and enforce RCPH-only chest mark (2027-01-01)
- Artifact contact-sheet review prompted a source audit. Found two concrete regressions: an older full `ROBLOX CHALLENGE PH` chest patch was still layered after the newer `RCPH` mark, and run counter-sway used per-frame `+=` rotations that could accumulate/drift.
- Removed the legacy full-brand chest patch so the clothing identity remains `RCPH`; the full channel brand remains in HUD/metadata.
- Added a locomotion-specific pose helper with opposing arm/leg swing for walk, run and climb; resets torso/head local rotations before each state and computes sway from phase, not accumulated frame deltas.
- Added source regression assertions for the compact identity, opposing gait, pose reset and non-accumulating sway. Fresh Godot render and human playback review remain required; all outputs stay `DRAFT_ONLY / NOT_PUBLISHED`.



### 10.12 Dedicated specialist worker implementation — 2027-01-01

Five dedicated, deterministic specialist handlers are now implemented in `factory/specialist_workers.py` and exposed through the Command Center:

| Specialist | Executable responsibility | Evidence / boundary |
|---|---|---|
| Executive Producer | Creates a single-episode execution plan and quality bar from the locked manifest | `specialist_reports/executive_production_plan.json` |
| Research Analyst | Audits source records supplied in the manifest and flags missing/unverified evidence | `specialist_reports/research_audit.json`; no fabricated live trend claims |
| Code Preflight | Validates task graph, worker contracts, dependencies and release guard | `specialist_reports/code_preflight.json` |
| Safe Patcher | Produces an allowlist-checked patch proposal for review | `specialist_reports/safe_patch_proposal.json`; never mutates source code |
| Audio QA | Checks local PCM WAV duration, sample rate, channels, peak and RMS | `specialist_reports/audio_qa.json`; compressed audio and subjective listening remain human-review items |

Run one specialist against the latest episode or an explicit workspace:

```bash
python -m factory specialist-run --worker executive_producer
python -m factory specialist-run --worker research_analyst
python -m factory specialist-run --worker code_preflight
python -m factory specialist-run --worker safe_patcher
python -m factory specialist-run --worker audio_qa
python -m factory workers
```

Each invocation records output paths, byte sizes and SHA-256 evidence in the episode manifest. Specialist runs preserve `NOT_PUBLISHED`, `approved=false`, and the creator-approval requirement. They do not publish, schedule, modify project source, or invent research/audio evidence.

The five specialists are independently callable and registered, and are now automatically invoked by the production runtime as prerequisites become available: Research Analyst after Story, Executive Producer and Code Preflight after Script, Audio QA after Render, and Safe Patcher after technical QA. Their reports and SHA-256 evidence are recorded in `episode.json`; release packaging is blocked unless all five have verified outputs. The Episode E2E workflow now verifies runtime-triggered execution rather than manually invoking the workers. Research remains source-audit-only and requires supplied dated sources or a separately verified research connector for trend-backed claims. Audio QA requires actual audio files; full listening, pronunciation, mix quality, visual acting quality and word-level caption synchronization still require playback review. Do not describe the complete 26-role roster as fully autonomous: shared production roles remain PARTIAL until dedicated handlers and evidence are separated.


### Camera QA correction — 2027-01-01
The Episode 3 Sky Fortress near-miss camera profile was adjusted to a wider and higher offset after the Godot smoke test caught insufficient pullback above the wind-gate pylons. The correction is subject to rerun of the Godot smoke test and a fresh rendered contact-sheet/full-playback review; it is not considered visually accepted until those checks complete.
\n\n### Automatic specialist runtime integration — 2027-01-01\n- The production task runner now invokes each specialist once its declared upstream evidence exists, records the report path, size and SHA-256, and preserves the creator-review/release boundary.\n- Release packaging requires verified outputs from all five specialists. A missing or failed specialist report blocks package preparation.\n- Research source acquisition is not yet automated: without independently verified dated references, the Research Analyst explicitly reports `RESEARCH_BLOCKED_NO_SOURCES`; it never invents sources or trends.\n- The existing technical QA department checks MP4 streams, decoded audio peak, caption timing and narration alignment. Human review remains mandatory for natural animation, visual continuity, full playback, pronunciation, subjective mix quality and caption readability.\n- All public actions remain unavailable; outputs stay `DRAFT_ONLY / NOT_PUBLISHED` pending separate creator approval.\n

### 10.12 Verified research and originality screening — 2027-01-01
- Research Analyst now retrieves the official Roblox Developer Forum Updates RSS feed at `https://devforum.roblox.com/c/updates/45.rss` with a bounded timeout and response size.
- Only HTTPS items hosted on the exact `devforum.roblox.com` domain, with valid publication dates within the prior 365 days, are accepted. Each accepted item records its title, URL, publisher, publication timestamp, excerpt, source type and SHA-256 digest. Invalid, undated, stale, future-dated or off-domain items are discarded.
- This feed is evidence for official Roblox platform updates, not evidence of popularity, view trends or guaranteed audience demand. The system explicitly makes no trend claims from it.
- A checked-in reference set records the approved Episode 1 lava-obstacle concept and Episode 2 underwater-temple concept. The Research Analyst compares the candidate premise, theme and activity sequence against those references and flags likely repeats before release packaging.
- A flagged repeat-story result blocks release-package preparation. A distinct metadata result is only a preliminary screen: human review must still compare actual hero design, world/course geometry, camera language, scene choreography, audio and third-party similarities. No system can guarantee global uniqueness from metadata alone.
- The reference set may be expanded only with creator-approved episodes. Unapproved drafts must never become baselines.
- If the official feed is unavailable, the research report records the failure and avoids unsupported factual/trend claims. Creative production may continue only with a clearly marked research limitation.

### 10.10 Trend-led story selection and channel identity (2027)
Use Roblox's official annual Replay as a directional signal, not a guarantee of views. The 2026 Replay highlighted Brookhaven RP, Steal An Egg, 99 Nights in the Forest, Blox Fruits and Adopt Me! among the most-played experiences; action, shooter and RPG playtime grew quickly, while horror searches also rose. Roblox's 2027 outlook points to avatar self-expression/emotes, family play, music and soccer as areas to watch. Translate these audience interests into original, age-appropriate animated stories—do not copy game maps, characters, titles, assets or exact mechanics.

Priority editorial lanes: (1) mystery/survival adventure with non-graphic suspense; (2) role-play and family/friendship stories; (3) action/obby challenge with a clear rule and twist; (4) avatar/emote-led comedy or character moments; (5) seasonal sports/music-inspired stories using original or properly cleared audio and no unlicensed likenesses. Choose one lane per episode and validate it against current platform signals before scripting.

Channel identity gate: every frame must preserve the ROBLOX CHALLENGE PH header/brand palette and the recurring original hero must visibly carry the compact RCPH chest mark. Episode-specific gear may layer over the shirt, but may not obscure the mark. QA must inspect front-facing hero close-ups and the complete contact sheet at phone size; missing/hidden/unreadable RCPH is a branding failure and blocks the draft.

Trend validation: Research Analyst records dated official Roblox trend evidence and separately labels third-party creator-performance evidence. Do not infer million-view potential from search interest, game popularity or hashtags. Record source/date/region where available, distinguish official platform data from creator outliers, and select a testable hypothesis. After publishing only with creator approval, compare retention, viewed-vs-swiped, comments and shares to the channel's own baseline.


### 10.8 Implemented trend evidence input
The Research Analyst reads `data/roblox_2027_trend_watchlist.json`, a dated baseline from Roblox's 2026 Replay published 2026-12-15. It records role-play, safe mystery/survival, action/RPG, avatar/emote expression, family co-play, and sports/music signals with the creative use and evidence limits for each. The report labels these as dated platform signals—not live rankings, episode-specific demand, or view guarantees. Refresh evidence before each new episode; keep source provenance and creator analytics separate.

### 10.9 Stable render-runner dependency strategy
The Episode 3 draft-render workflow is pinned to Ubuntu 24.04 and installs only the required FFmpeg, Xvfb, DejaVu fonts and Mesa packages with noninteractive apt, bounded network retries and an 18-minute dependency-step ceiling. A subsequent preflight verifies the actual tools and packages before production. The first Ubuntu 24.04 preflight confirmed FFmpeg is not preinstalled on that image, so the workflow must install it rather than assume it exists. This removes the 10-minute cap that caused the Ubuntu 26.04 attempt to time out, while retaining fail-fast media validation. The render remains draft-only, and a successful runner setup is not proof of a finished or human-approved episode.


### Episode 3 visual refinement — January 1, 2027
The opening route-map prop is moved farther to the hero's side and the opening camera focus follows it, preserving a clean view of the RCPH chest identity. The run cycle adds alternating elbow flex and subtle shoulder follow-through to reduce the rigid straight-arm appearance. These are source-level refinements; a fresh render and frame-by-frame visual review are still required before claiming visual acceptance. Release remains DRAFT_ONLY / NOT_PUBLISHED.

### Episode 3 camera-safe framing refinement — January 2, 2027
The Sky Fortress camera now uses wider 60-degree coverage, keeps the hero as the dominant focus during console interaction and lift travel, and reduces prop-biased framing that previously allowed foreground geometry or the top HUD to obscure the character. Scene-specific offsets add breathing room while preserving the story props. A source assertion guards the key framing values. This is a corrective source change, not visual acceptance: a fresh rendered artifact and full-frame human review are still required. Release remains DRAFT_ONLY / NOT_PUBLISHED.

### Episode 3 visual polish pass — January 2, 2027
Human review of the fresh Sky Fortress contact sheet found the hero readable but undersized in several portrait shots and the sky/highlights overly bright. The camera was brought modestly closer with a 54-degree vertical field of view while retaining scene-specific headroom; Sky Fortress ambient/brightness and glow were reduced to recover contrast. Regression assertions cover the camera and lighting settings. A fresh render and human frame/audio review are still required; this source adjustment is not visual acceptance. All outputs remain DRAFT_ONLY / NOT_PUBLISHED.


### Episode 3 visual refinement pass — January 2, 2027
The RCPH chest mark is enlarged and moved slightly forward to improve contrast and reduce clothing-layer occlusion at portrait-video scale. Platform travel now uses coordinated anticipation, airborne and landing poses with a soft jump arc rather than a continuous run pose during visible airtime. The secret garden gate and beacon glow now ramp over a 2.8-second reveal instead of opening instantly. Regression tests assert the logo dimensions, motion-state sequence and reveal easing. This is a source-level refinement only: a fresh Episode 3 render, phone-size logo inspection, full motion playback and human visual/audio review are still required before acceptance. DRAFT_ONLY / NOT_PUBLISHED.


### Episode 3 composition and originality QA refinement — January 2, 2027
A frame-by-frame review of the actual 48-second render found two concrete composition defects: the console beat used a reverse camera that hid the hero's RCPH chest identity, and the garden reveal allowed bright foreground gate pillars to compete with/obscure the hero. The camera now stays on a front three-quarter axis for the console and gives the hero priority in the reveal, with the gate retained as contextual scenery. Regression checks guard both camera choices. This improves brand readability and shot hierarchy but does not establish global semantic originality; human review of character/world similarity and full audio playback remains a release gate. A fresh render and playback are required before acceptance. All outputs remain DRAFT_ONLY / NOT_PUBLISHED.

### Episode 3 portrait caption-composition refinement — January 2, 2027
Review of the actual 9:16 contact sheet found the opaque lower caption block occupied too much of the action area. The HUD now uses a shorter, more translucent navy subtitle panel with the same centered text alignment and a 22 px type size, preserving additional view of the hero and course while retaining a 32 px bottom margin. Regression assertions guard panel placement, dimensions, opacity, and type size. This is a composition refinement, not proof of final readability: phone-size caption review and full playback remain required. Originality and creator approval remain separate release gates. DRAFT_ONLY / NOT_PUBLISHED.


### Hero gait and jump secondary-motion refinement — January 2, 2027
A motion-code review found the walk cycle used mostly a primary limb swing and the jump pose held a relatively uniform shape through its phases. The walk now adds restrained torso counter-rotation, head stabilization, elbow flex, knee lift and phase-offset follow-through. The jump now transitions through anticipation, reach and tuck instead of holding one static airborne silhouette. Source-level regression tests guard these motion cues. This is a procedural animation improvement, not proof of natural motion in the rendered episode; a fresh render and full-speed playback review remain mandatory. DRAFT_ONLY / NOT_PUBLISHED.

## Episode 4 — 7 Doors, 1 Safe Path! (2027-01-02)
- Added a trend-informed but original symbol-pattern guessing obby concept for the RCPH hero.
- Creative hypothesis uses dated third-party snapshots for the “Guess the…” format and broad Obby & Platformer category; sources are not official Roblox rankings, channel-specific evidence, or view guarantees.
- The scene plan includes seven doors, visible clue reading, natural jump/turn/landing beats, harmless cartoon reset effects, English narration, synchronized captions, original audio, and a clear finish payoff.
- The complete creative brief is `docs/EPISODE_04_7_DOORS_SAFE_PATH_CREATIVE_BRIEF.md`.
- Preserve RCPH-only chest identity, natural fluid motion, vertical framing, no watermark, original assets and semantic originality review.
- This is a brief only. No Episode 4 render, upload, schedule, publish, merge or release approval is claimed. Keep DRAFT_ONLY / NOT_PUBLISHED.


## Episode 4 renderer — 2027-01-02
- Added a separate `seven_doors` world profile and Godot course builder; the Episode 4 production path does not silently reuse lava, underwater or Sky Fortress course geometry.
- Added the original seven-gate circle/star pattern route, decoy diamonds, checkpoint marker and cyan finish arch, with six route transitions driven by the existing articulated hero timeline.
- The Episode 4 story/script departments generate five timed beats and English narration for the 40-second concept; asset packaging, thumbnail generation and world-profile validation recognize the new theme.
- Added `tests/test_episode4_seven_doors.py` and a dedicated draft-render workflow that runs the complete unit suite before production.
- This is implementation and CI verification work, not proof of natural motion or final audience quality. Full playback and human review remain required. DRAFT_ONLY / NOT_PUBLISHED.


### Episode 4 hero-readability correction — January 2, 2027
Review of the actual Episode 4 contact sheet found the hero silhouette and dark clothing underexposed against the navy course. The seven_doors lighting profile now raises ambient/key/fill illumination, adds portrait-distance fill reach, increases scene brightness and slightly reduces contrast without changing the established navy/purple/cyan palette or other episode themes. Regression assertions guard the Episode 4-only values. This is a targeted source correction: rerender and inspect new frames plus full-speed playback before claiming visual acceptance. Keep DRAFT_ONLY / NOT_PUBLISHED; human originality, motion, audio, caption and watermark review remain release gates.


### Episode 4 lighting regression compatibility — January 2, 2027
The first rerun after the seven_doors readability correction correctly stopped before rendering because a pre-existing cross-episode test still expected the generic lighting expression and did not account for the new Episode 4-only branch. Updated that assertion to preserve the Sky Fortress and legacy expectations while explicitly recognizing the seven_doors brightness profile. No release gate was relaxed. Rerun the complete suite and draft render; DRAFT_ONLY / NOT_PUBLISHED.


### Episode 4 camera-side softbox pass — January 2, 2027
The earlier ambient/key/fill increase did not fully resolve the underexposed hero seen in the contact sheet. Added a Seven Doors-only camera-side neutral-cyan softbox with dedicated regression assertions, scoped so other episode lighting remains unchanged. Fresh render and visual review are mandatory; DRAFT_ONLY / NOT_PUBLISHED.


Episode 4 visual QA refinement (2027-01-02): Contact-sheet review identified underexposed hero shadows. The Seven Doors renderer now uses a more neutral ambient fill, slightly higher ambient energy, reduced contrast, a softer key-light balance, and a stronger camera-side softbox. These changes are Episode 4-scoped; regression checks cover the lighting constants. This is a targeted render correction, not proof of final visual quality: rerender and human review remain required. DRAFT_ONLY / NOT_PUBLISHED.


### Episode 4 release-metadata correction
The release builder now selects platform titles, descriptions, hashtags and YouTube tags from the actual story world theme. Seven Doors metadata is episode-specific and no longer inherits the older Sky Island/Wind Key copy. Regression coverage must assert that all three Seven Doors destinations contain Seven Doors wording and exclude Sky Island/Wind Key references. The package remains DRAFT_ONLY / NOT_PUBLISHED pending human playback and creator approval.


Episode 4 HUD identity guard: the `seven_doors` theme suppresses the legacy Sky Fortress `WIND KEYS` counter; the Episode 4 regression suite asserts that this unrelated UI remains hidden. Episode 4 remains DRAFT_ONLY / NOT_PUBLISHED pending full visual and audio QA.


Episode 4 visual QA follow-up: the hero key light is parented to the moving hero, rather than fixed at the course origin, to preserve face, hands, and RCPH chest-mark exposure across all waypoints. A regression assertion verifies the attachment. This is a targeted render correction; full visual and audio creator review remains required and release stays DRAFT_ONLY / NOT_PUBLISHED.


Episode 4 thumbnail QA improvement: the Seven Doors raster and editable SVG thumbnail now include the original foreground RCPH pathfinder with a readable chest mark, rather than showing only the seven gates. A dedicated regression test verifies the character-branded thumbnail output. Creator review is still required; release remains DRAFT_ONLY / NOT_PUBLISHED.

### Episode 4 thumbnail regression-test correction
The first CI run after adding the RCPH-branded thumbnail check exposed a test-fixture lifetime error: the temporary workspace was deleted before the PNG existence/size assertions ran. The thumbnail generator itself completed its SVG/PNG writes; the test now validates both files while the temporary workspace is still alive. No QA gate was weakened. Rerun the complete suite and Episode 4 render before treating the thumbnail change as verified. DRAFT_ONLY / NOT_PUBLISHED.


### Episode 4 portrait composition correction — January 2, 2027
Human review of the generated 9:16 contact sheet found gate frames and panels overlapping the RCPH hero in several shots. The Seven Doors course now places gate frames farther behind the route and uses a dedicated portrait follow-camera with more breathing room and stable hero-first framing. Regression assertions guard gate depth and the Episode 4 camera branch. This is a corrective source change only: a fresh render and frame-by-frame review must confirm clear head-to-shoes visibility, readable RCPH identity and unobstructed action. DRAFT_ONLY / NOT_PUBLISHED.


### Episode 4 front three-quarter camera refinement — January 2, 2027
Frame review showed the prior oblique camera sat too far behind the hero's dominant +X route direction, so the RCPH chest mark was hidden in back-facing shots. The dedicated Seven Doors portrait camera now shifts to a front three-quarter axis (8.4, 3.25, -3.8) while retaining the same focus, field of view, smoothing, and gate depth. The Episode 4 regression test pins this composition. This is a targeted camera-angle correction; a fresh CI render and visual frame inspection must still confirm identity legibility and unobstructed action. DRAFT_ONLY / NOT_PUBLISHED.


### Episode 4 gate-occlusion camera correction — January 2, 2027
Actual contact-sheet review of the latest render showed several gate uprights crossing the hero and reducing readable RCPH chest time. The Seven Doors camera now uses a higher, wider front-side three-quarter position (6.2, 4.2, -7.0) and a 56-degree field of view to reduce foreground gate overlap while retaining a useful view of the hero's face and chest. The change is scoped to Episode 4 and guarded by a regression assertion. A fresh render and sampled-frame review are mandatory; do not infer visual acceptance from the source change. DRAFT_ONLY / NOT_PUBLISHED.

### Episode 4 seven-beat story/script alignment — January 2, 2027
A review found the creative brief described seven visual beats while the script generator emitted five scenes. The generator now produces seven individually timed scenes across the same 40-second runtime, with unique activity types, corresponding English narration, and explicit motion intents for inspection, jump, turn, recovery, run and victory. Regression coverage now asserts seven beats, seven distinct activities, the jump arc, checkpoint recovery, scene ordering and the final runtime boundary. This correction does not prove rendered motion quality; fresh CI render and visual/audio QA remain mandatory. All outputs remain DRAFT_ONLY / NOT_PUBLISHED.

### 2027-01-02 QA hardening — silent SFX regression
- Episode 4 review exposed a false-positive in the render gate: the generated SFX WAV existed and had a valid audio stream, but contained only zero-valued samples.
- Root cause: the SFX generator filtered for obsolete generic beat labels, while current episode scripts use semantic IDs such as `first_crossing`, `gate_shuffle`, and `victory_reveal`.
- The generator now maps all seven Episode 4 beat IDs to distinct original chime frequencies and refuses to write an SFX track when no recognized beats are found.
- Audio QA now treats zero-RMS WAVs as FAILED, and the render workflow enforces a measured mean level above -60 dB for every required source track.
- A regression test verifies all seven cue timestamps and non-silent SFX samples. Technical render success still does not replace listening or creator approval.


### 2027-01-02 — Episode 4 platform-contact correction
- Review of the rendered frame sequence showed the hero's shoes visually intersecting/hovering relative to the platform top during route travel.
- Root cause: the articulated leg and shoe geometry extends approximately 0.36 scene units below the hero rig origin, while the route placed that origin directly at platform-top height.
- Added an Episode 4-only 0.40-unit foot-clearance offset at initialization and during route movement; other episode themes are unchanged.
- Added regression assertions for the scoped offset and its application. A fresh Godot render and sampled-frame/full-speed review must confirm grounded contact; this source fix is not visual sign-off. DRAFT_ONLY / NOT_PUBLISHED.


### Episode 4 finish-platform boundary correction — January 2, 2027
- Frame review and route-source inspection exposed a second concrete defect: the victory beat moved the hero 4.6 m beyond the final platform, so the character visibly ran past the block instead of finishing on it.
- Replaced the overshoot destination with a 0.55 m finish landing offset, inside the final platform footprint; added a regression assertion to prevent the old off-platform offset returning.
- Combined with the scoped shoe-clearance correction, this targets both vertical platform intersection and horizontal end-of-course overshoot. Fresh render/frame review is still required to verify all landings and full-speed motion. DRAFT_ONLY / NOT_PUBLISHED.


## Episode 4 seven-scene choreography correction — 2027-01-02

Creator playback review of Run #116 identified a real timeline defect: the seven-scene script was being mapped onto only five route beats. As a result, the hero reached the final station too early and repeated a near-static finish pose while the checkpoint and final-sequence narration were still playing. The Episode 4 renderer now maps all seven scenes independently across the seven route stations (opening hold, pattern scan, first crossing, gate shuffle, checkpoint recovery, final sequence, victory), preserves the final landing inside the final platform, and uses Episode 4's own turn/recovery actions instead of legacy wind-key/climb gestures. A regression test now asserts the seven-scene route map and action mapping. The fresh render must be reviewed for scene-to-scene movement, final pose, audio, captions, and release state before scheduling. DRAFT_ONLY / NOT_PUBLISHED remains mandatory; no schedule or publication is triggered by this code change.


## 2027-01-02 — Episode 4 victory polish
- The Seven Doors final scene now holds a dedicated victory gesture throughout the full reveal, rather than only switching pose near the end.
- The final 10-second shot uses a restrained camera push-in and lateral arc to give the solved pattern and finish arch a stronger cinematic payoff.
- Release remains DRAFT_ONLY / NOT_PUBLISHED until full playback, narration, captions, branding, and destination metadata pass human review.


### Episode 4 CI assertion reliability — January 2, 2027
The Episode 4 victory-animation regression assertion now matches the nested GDScript statements independent of indentation, avoiding a false-negative literal-escape check. No render or release gate is bypassed; full tests and fresh artifact inspection remain required. DRAFT_ONLY / NOT_PUBLISHED.


### Episode 4 victory choreography refinement — January 2, 2027
The Run #127 contact-sheet review showed the final victory pose remained visually too similar across the last seconds. The Episode 4 victory animation now alternates the hero's raised-arm wave, adds a restrained rhythmic bounce and side-to-side weight shift, and synchronizes facial expression pulses. Regression assertions cover the distinct left/right wave phases and secondary body motion. This is a source-level correction; the next fresh render must confirm the movement reads naturally at full speed and remains within frame. Keep DRAFT_ONLY / NOT_PUBLISHED until the complete video, audio, captions, branding, originality and creator-review gates pass.

### 10.10 Episode 4 visual-direction upgrade — 2027-01-02
- Review of the rendered contact sheet found repeated camera composition across several beats despite a technically valid 9:16 render.
- The Seven Doors scene now uses beat-specific portrait camera language: wide hook, closer symbol inspection, lower jump angle, side-reactive gate shuffle, checkpoint recovery, wider final run, and a distinct victory framing.
- Gate panels now move laterally during the misdirection beat, and the safe-path inlays pulse as the route is solved. These are episode-specific world actions, not merely text claims.
- Regression tests require the new camera offsets and environmental choreography. Full-speed render, framing, motion, and phone-size readability remain release gates; a passing source test is not a substitute for inspecting the rendered result.
- Continue to keep the episode DRAFT_ONLY / NOT_PUBLISHED. No PR merge, upload, schedule, or publication is authorized by this visual upgrade.


### Episode 4 final-performance correction — 2027-01-02
The final six-second beat is now authored as one continuous finish performance: a landing settle, alternating celebratory arm waves, and a deliberate open-arm final hold. The hero no longer repeats the generic three-hop locomotion arc while the victory narration is playing. The ending receives the scene's normalized 0–1 progress rather than a short looping phase. Regression assertions cover the staged timing and the victory-specific hop suppression. This is a source-level improvement only; rerender and inspect the full-speed final six seconds for natural timing, framing and audio/caption sync. Keep DRAFT_ONLY / NOT_PUBLISHED.


## 2027-01-02 — Episode 4 ending motion verification

Run #141 passed technical checks, but visual inspection of the rendered contact sheet found that the final reveal held an almost unchanged hero pose for too long. The Episode 4 victory beat now layers a bounded alternating arm wave, elbow response, soft torso bounce, and head counter-motion across the first seven seconds of the ten-second reveal, then resolves into the existing open-arm finale. Regression tests assert the runtime motion layer. Re-render and inspect the final ten seconds before release; keep DRAFT_ONLY / NOT_PUBLISHED until human playback, audio balance, captions, and originality review pass.


## 2027-01-02 — Episode 4 audio continuity refinement
- Run #145 completed technical QA and produced the first verified MP4 artifact after the victory-motion fix.
- Post-render decoded-audio inspection identified a weak music bed during narration gaps and the final victory outro. The music bed is raised from 0.16 to 0.28 before loudness normalization; narration and SFX remain separate source tracks in the mix. The FFmpeg filter graph keeps comments outside the filter string to preserve valid parser syntax.
- Added a regression assertion for the continuous-bed mix level. Re-render and re-check the complete 40-second AAC mix before considering human playback review complete.
- This is a draft-only quality correction. Semantic originality, full playback/listening, caption readability, thumbnail and creator approval remain required; no publishing or merge is authorized.


## 2027-01-02 — Episode 4 audio-filter syntax regression correction
- The first corrected-audio workflow attempt exposed a duplicate, incomplete `filter_graph = (` assignment left above the valid filter graph. Python compilation failed before rendering; no new video was produced by that attempt.
- Removed the duplicate assignment and kept the explanatory comment outside the FFmpeg filter string. The intended mix remains voice 1.0, music 0.28, SFX 0.42, followed by loudness normalization and limiting.
- Re-run the complete unit suite and full draft render on the corrected commit. Do not treat the earlier failed attempt as evidence of render quality; inspect the new artifact and verify audio continuity across the full outro.
- Release remains DRAFT_ONLY / NOT_PUBLISHED; human playback/listening, caption readability, semantic originality, branding and creator approval remain required.


## 2027-01-02 — Episode 4 Run 154 audio-tail review and correction

Run 154 completed the render and all automated technical checks: 40-second 720x1280 H.264/AAC output, 30 FPS, seven caption cues aligned to measured neural narration segments, decodable audio, and fail-closed DRAFT_ONLY / NOT_PUBLISHED release packaging. Artifact review found a remaining audible-continuity defect: the narration ends at approximately 34 seconds and the music bed, although 40 seconds long, was too quiet in the final six-second victory outro (measured final-five-second output mean approximately -34 dBFS). The contact sheet also confirms scene variation, but it does not establish semantic originality or full motion quality.

Correction committed after Run 154: use a 0.75 music source level with FFmpeg sidechain compression keyed from a split narration signal (threshold 0.025, ratio 8, attack 20 ms, release 600 ms), preserving narration clarity while allowing the original music bed to lift during narration gaps and the victory outro. The regression test now asserts the sidechain graph and split key. This correction requires a fresh render and a new final-five-second loudness check plus full human listening before approval. Do not reuse Run 154 as the final audio-approved deliverable. Human checks remain required for voice quality, music/SFX balance, visual originality, motion, captions, thumbnail, and branding. Release remains DRAFT_ONLY / NOT_PUBLISHED; no merge or publishing is authorized.


## 2027-01-02 — Episode 4 Run 158 final QA decision

Run 158 passed automated technical checks, but review of the rendered contact sheet, script, captions, voice manifest, thumbnail, and media metadata identified release blockers:

- The final narration segment was only 4.008 seconds long and ended at 34.258s, leaving about 5.7 seconds of the 40-second ending without spoken narration.
- The victory gesture blend began fading at 7s into the final scene and reached zero at 9s, creating an overly long held pose before the end.
- The generated thumbnail uses a flat vector illustration while the episode render uses a procedural 3D block-style hero and 3D course; the visual identity mismatch must be corrected before release.
- Automated pixel-difference checks do not establish semantic originality. The procedural hero/world provenance is documented, but a human review of the final full playback remains mandatory.

Corrective action in this revision: extend the final spoken line to “Solved! Safe path found! Did you spot the pattern?” and sustain the victory gesture through 9.8s of the final scene before a short deliberate hold. Re-run the full render, audio decode/level checks, caption readability/timing review, and visual review. The thumbnail mismatch remains a separate release blocker until the thumbnail is derived from or closely matches the actual 3D render.

Release remains DRAFT_ONLY / NOT_PUBLISHED. No merge, upload, scheduling, or publishing is authorized by this QA correction.


### 2027-01-02 — Render-matched thumbnail pipeline
- The pre-render SVG/PNG remains an editable concept only. After the final MP4 is rendered, the workflow now extracts a frame from that exact video and composes the platform 16:9 thumbnail around the real frame.
- The generated draft records its source video and frame timestamp, and the CI gate verifies 1280×720 dimensions plus the frame-source metadata.
- This removes the mismatch between flat concept art and the actual 3D episode render. It does not prove semantic originality, guarantee click-through performance, or replace creator review of crop, text and branding. DRAFT_ONLY / NOT_PUBLISHED.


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


### 2027-01-02 Episode 4 animation-axis QA correction
- The articulated arm pivots extend downward along local -Y. The previous celebration relied primarily on X-axis oscillation, which swings arms through depth and can look static from the portrait camera.
- The correction adds alternating Z-axis shoulder motion for a visible raised-arm wave, reduces depth-axis swing, and retains symmetric elbow response plus subtle torso counter-sway.
- Acceptance remains blocked until a fresh render on the latest source is inspected at phone size and at full speed. Keep DRAFT_ONLY / NOT_PUBLISHED; do not merge or release.


## 2027-01-02 — LOCKED PRODUCTION BASELINE / CHANGE CONTROL

This baseline is immutable during ordinary episode production and routine workstation updates. It is the single source of truth for all workers and render jobs.

### Locked channel and output standard
- Channel identity: ROBLOX CHALLENGE PH; hero clothing mark: RCPH only.
- Visual identity: approved navy / purple / cyan / white palette, Bangers-style title treatment, a newly created, visibly distinct hero character for every episode, while keeping the RCPH chest mark on the clothing and the channel-wide palette/title/animation standards fixed.
- Delivery: vertical 9:16, 720x1280 minimum target, 30 FPS target, clean export with no unwanted watermark.
- Motion: readable, fluid, intentional character animation; visible action in every story beat; no robotic looping or static victory hold.
- Sound: intelligible English narration, balanced background music and purposeful SFX; no silent or missing audio tracks.
- Accessibility and packaging: synchronized readable captions/subtitles, episode-matched thumbnail, platform-specific descriptions/hashtags and YouTube tags.
- Safety/release: family-friendly, original animation; outputs remain DRAFT_ONLY / NOT_PUBLISHED until separate creator approval. No merge, upload, scheduling, or publication without that approval.

### Allowed episode-to-episode variation
Every episode MUST create a visibly new hero character (distinct face/design/silhouette and episode character sheet) and a new video. Never recycle a prior episode hero or finished video. The RCPH chest mark on the clothing and the channel-wide palette, title treatment, motion quality, sound mix, caption system, export format and thumbnail standard remain fixed. Reusable technical rigs/tools are allowed only if the rendered hero identity remains visibly distinct.

### Update/change-control rules
1. Routine code, dependency, worker, prompt, or workstation updates MUST preserve this baseline by default.
2. Every change must be scoped: episode-only changes cannot alter global standards or shared assets.
3. Changes to any locked item are BLOCKED unless a written change request states the reason, affected components, before/after behavior, migration impact, and rollback plan.
4. A proposed baseline change requires explicit creator approval before implementation; tests passing alone do not authorize it.
5. Every shared-component change must run regression checks against the locked reference assets and prior approved outputs. Any unexpected visual/audio/caption/export regression blocks the change.
6. Every production run must load and record the baseline/version identifier. If missing or incompatible, fail closed rather than silently using defaults.
7. QA must verify the rendered MP4 and its audio/captions/thumbnail, not only source tests. Failed or unreviewed outputs remain DRAFT_ONLY and cannot advance to release.

### Stability definition
The workstation is considered baseline-controlled only when workers demonstrably load the same baseline and regression checks prevent unauthorized drift. Consistent quality is not declared proven until multiple fresh episode renders pass the same technical and human-review gates. This contract does not claim that current output quality has already passed those gates.


### Mandatory Production Baseline Guard — implementation
Every contracted episode manifest carries a versioned, SHA-256-verified production baseline. Preflight rejects a missing baseline, unsupported version, integrity mismatch or changed locked field before the first production worker starts. The runtime then executes the Production Baseline Guard, writes an evidence report and records the verified result in the manifest. This is an active runtime gate, not a role-only registry entry. It locks RCPH chest mark, approved palette/style, vertical format/export targets, motion, English narration/audio, captions, truthful thumbnail, watermark rule and NOT_PUBLISHED approval gate. Episode premise, setting, obstacles, props, choreography and dialogue remain free to be original within those fixed standards. The baseline hash does not claim to detect visual similarity; actual rendered-frame comparison and human review remain required.


### Originality gate enforcement — implementation
The runtime now treats a confirmed duplicate-story finding from the Research Analyst as a hard blocker: the Story task is failed and downstream Script/asset/render tasks do not start until the story is revised. Lack of verified trend sources is reported honestly but is not itself treated as proof that a fictional story is invalid. This gate complements, rather than replaces, creative human review.


### Episode-specific hero and video-reuse controls — 2027-01-02
- Locked baseline v2 explicitly requires a new hero identity for each episode, fixed/readable RCPH clothing mark, and no reuse of prior episode videos.
- Worker registry includes `episode_hero_identity_designer` and `video_reuse_auditor` as PLANNED, not ACTIVE. The current Hero Builder is still PARTIAL. These roles must not be represented as operational until dedicated handlers, runtime gates, evidence artifacts and tests are implemented.
- Exact SHA-256 video matching can block byte-identical reuse; re-encoded/cropped/edited copies require decoded-frame perceptual similarity checks plus human review. Hero uniqueness likewise needs character-sheet/model/texture comparisons and visual review.
- Release remains DRAFT_ONLY / NOT_PUBLISHED until separate creator approval.


### Episode-by-episode identity and originality contract — 2027-01-02

- Every episode MUST introduce a newly designed hero with a distinct face, silhouette, outfit details and episode identity. The hero must remain consistent across that episode's shots, but must not be reused across episodes.
- The clothing chest mark remains exactly `RCPH`; channel palette, title treatment and quality baseline remain fixed.
- Shared rig tooling, renderer code and generic animation mechanics may be reused only as technical infrastructure. Do not reuse prior episode hero models, finished videos, or repackage/re-encode an old video as a new upload.
- Story metadata similarity and exact-file hashes are limited signals. They do not prove visual/semantic originality. Frame-level comparison and human review of full playback remain mandatory.
- Dedicated `episode_hero_identity_designer` and `video_reuse_auditor` remain PLANNED until actual generation/comparison, runtime blocking gates, evidence artifacts and tests are implemented. Do not mark them ACTIVE based on registry entries alone.
- All work remains DRAFT_ONLY / NOT_PUBLISHED; creator approval is required before any release.


### 2027-01-02 — Workstation QA correction and render-profile verification
- The final-media artifact gate verifies H.264 MP4, 720×1280, yuv420p and exact 30/1 FPS in both FFprobe frame-rate fields, plus audio streams, complete decode and non-silent narration/music/SFX source files.
- A five-frame perceptual comparator exists and fails closed without at least five approved reference frames. A clean pixel comparison is only a screening result; semantic originality and episode-specific hero identity still require human review. Do not describe the video-reuse role as fully operational until this comparator is integrated into the central release gate and tested end to end.
- CI run `53281813181` exposed one stale unit-test expectation: it omitted the registered `production_baseline_guard`. The assertion was updated in commit `854227654c57ffd8753976174b54ea1b1567cafa`; rerun CI before claiming the suite passes.
- Maintain one shared workstation baseline; future episodes inherit it automatically. Only episode-specific story, hero, environment and choreography may vary. All outputs remain DRAFT_ONLY / NOT_PUBLISHED.

## 2027-01-02 — Integrated originality evidence gates (draft)

- Added a dedicated Episode Hero Identity specialist. It requires episode-scoped hero profile, instance, world profile and asset manifest evidence; checks episode/profile binding, face/hair/outfit and design fields, RCPH branding evidence, and explicit no-prior-render-reuse flags.
- Added a Rendered Video Reuse Auditor. It requires the sampled frame-comparison report and blocks when it is absent or does not return the expected pixel-distinct review state.
- Both specialists are wired into runtime prerequisites and release-package evidence requirements. Missing or failed evidence blocks the pipeline/release package.
- These are metadata and sampled-pixel gates, not proof of semantic originality. Full prior-episode visual comparison and human review of hero, story, world, choreography, camera and full playback remain mandatory.
- Outputs remain DRAFT_ONLY / NOT_PUBLISHED. No upload, scheduling, merge or publication is authorized.

## 2027-01-02 — Video reuse evidence path correction

The QA department writes the sampled rendered-frame comparison to `qa/visual_identity_comparison.json`. The video reuse auditor must consume that exact QA artifact path; it must not look under `specialist_reports/`. This correction preserves the fail-closed behavior: missing or failed comparison evidence still blocks release, and a pixel-distinct result still requires semantic human review. All outputs remain `DRAFT_ONLY` / `NOT_PUBLISHED` until creator approval.

 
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


### Episode 4 portrait cinematography correction — 2027-01-02
- Reviewed the actual encoded 40-second contact sheet: the hero and RCPH mark were visible, but the seven shots stayed too distant and visually similar for phone-first storytelling.
- Replaced the Episode 4 camera preset with seven purpose-led portrait shots: wide puzzle establish, close clue inspection, low jump action, opposite front-side gate misdirection, checkpoint tracking, route reveal, and a hero-dominant victory push-in.
- Tightened field of view and camera distance, added a restrained within-shot lateral arc, and preserved the front-facing chest identity. This is an implemented source correction, not visual acceptance; a fresh render, contact-sheet review, full playback, and motion inspection remain mandatory.
- Blueprint and Master Plans remain synchronized. All output stays DRAFT_ONLY / NOT_PUBLISHED.


### Episode 4 finish-arch occlusion correction — 2027-01-02
- Full contact-sheet review of the new camera pass showed a remaining defect: the finish arch crossed the hero's upper body in the last shots. The finish landmark is repositioned behind the hero along the route axis so the victory framing keeps the face and RCPH mark unobstructed.
- Regression assertions guard the revised landmark placement. A fresh render and contact-sheet review must confirm clearance; this source change is not visual acceptance. Release remains DRAFT_ONLY / NOT_PUBLISHED.


### Episode hero identity zero-value validation fix — 2027-01-02
- Diagnosed intermittent Episode 4 hero gate failures: the validator treated integer geometry variant 0 as missing because it used truthiness instead of checking field presence. The generator legitimately emits 0 for one of five variants.
- Changed validation to accept any present, non-null geometry variant while still requiring a non-empty archetype; added a regression test using variant 0. This removes a nondeterministic false block without weakening missing-field checks.
- The full end-to-end workflow must rerun after this fix. Visual originality remains subject to human comparison. Release remains DRAFT_ONLY / NOT_PUBLISHED.


### Episode 4 front-facing action coverage refinement — 2027-01-02
- Fresh render inspection showed the hero was still turning away from camera during several +X traversal beats. Updated action-shot camera positions to the hero's front-left side, matching the rig's -X facing direction while preserving the newly cleared finish arch.
- Regression assertions now lock the front-side shot positions. A fresh render must confirm face/chest readability and avoid new foreground obstruction. This remains a source-level refinement until inspected.


### Episode 4 environment depth pass — 2027-01-02
- Reviewed the actual latest contact sheet: camera framing and the RCPH hero were improved, but the Seven Doors route still sat in a mostly empty navy void. Added a layered gate-hall environment: seven paired rune pillars, four monumental rear arches, a nine-tower distant skyline, and fourteen restrained route lanterns. All additions are positioned outside the playable jump corridor and close camera foreground.
- Added source regression checks for environmental landmarks and safe offsets. This is a scene-art implementation, not proof of visual acceptance; CI must rerender and the resulting contact sheet/full playback must be reviewed for clutter, readability, lighting, and performance.
- Release remains DRAFT_ONLY / NOT_PUBLISHED.


### Environment pass Godot type-inference correction — 2027-01-02
- CI caught a Godot 4.8 parser issue in the new side-pillar loop: the loop variable is Variant-typed, so inferred pillar_z had no static type. Declared it explicitly as float and updated the regression assertion. Unit tests had passed; the actual render gate correctly caught the engine-level failure. A fresh Godot render is required before accepting the environment pass.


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
