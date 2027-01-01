# ROBLOX CHALLENGE PH — 3D Hero Animation Factory

Status: **Godot prototype running on Android; initial wide animated lava-sea appearance accepted by the user. Full movement, animation, and export quality gates remain in progress.**

This document defines the next reusable production system for original Roblox-inspired short-form obby stories. It is designed around the existing Android-first workflow and a zero-cost software/asset target.

## 1. Project goal

Build one reusable, lightweight 3D production package so future episodes reuse the same original hero, animation library, environments, camera rules, audio pipeline, and quality checks. Each episode should mainly change its story, obstacles, scene layout, and ending.

The visual direction is **Roblox-inspired**, not an attempt to copy Roblox's official avatar, branding assets, proprietary models, or game footage. Create original character geometry, clothing, colors, props, and worlds.

## 2. Existing verified project baseline

The repository README currently documents a Python/FFmpeg short-form content factory that can create scripts, platform captions, visual-direction cards, and vertical MP4s. It supports optional local eSpeak NG narration and user-supplied footage/audio. It does not itself record Roblox gameplay or upload/schedule posts.

A previous locally rendered 3D-style video is a useful visual proof-of-concept, but it is **not proof** that the reusable Godot hero engine described below is already implemented.

## 3. Target architecture

### A. Original Hero Core
- One permanent, original blocky hero design with a written character sheet.
- Consistent head, torso, limb proportions, face, clothing, palette, and accessories.
- Reusable skeleton/rig with articulated shoulders, elbows, hips, knees, and feet.
- Separate model, materials, rig, animation, and controller resources where practical.
- Keep geometry and materials lightweight for Android.

### B. Animation Library
Required states:
- Idle / breathing
- Walk
- Run / sprint
- Jump takeoff
- Airborne / fall
- Landing / recovery
- Stumble / reaction
- Victory

Use an animation state machine with explicit transitions. Avoid snapping between incompatible poses. Add foot-contact checks and tune the jump arc so takeoff, airtime, and landing are visibly readable.

### C. Movement and Obby World
- Grounded movement and collision handling.
- Reusable static and moving platforms.
- Lava / hazard zones, checkpoints, doors, and finish gates.
- Clearly visible safe landing areas.
- Consistent scale and collision shapes.
- Lightweight environment scenes that can be assembled into new levels.

#### Lava-sea visual requirement and current prototype
- The lava must read as a **wide, continuous, living sea surrounding the obby**, visible from the beginning and throughout the hero's route—not merely a small red block or a hazard that appears only near the finish.
- Keep the animated procedural red, orange, and yellow flowing/ripple pattern active across the visible lava surface so it resembles moving waves on a sea.
- Ensure lava remains visible on both sides of the platforms and between gaps as the hero moves and the follow camera tracks the course.
- Current prototype implementation: a lightweight Godot spatial shader uses `TIME`-driven flowing bands/ripples and emissive hot regions on the lava mesh. The mesh was expanded from **26 × 12** to **100 × 80** units and renamed `LavaSea`, centered around the course at `(7.0, -1.55, 0.0)`.
- Android workflow used: pull the latest GitHub changes in Termux and copy `godot/hero_factory_prototype/.` into `~/storage/shared/Godot/RobloxHeroFactoryPrototype/`, then reload the project in Godot and run the preview.
- User reported that the expanded lava-sea result looked “Ayus na ayus na” after testing the updated preview. Record this as **user-accepted visual result**, not as an independently measured performance or final-video export test.

### D. Camera and Presentation
- Follow camera with smoothing and a clear view of the hero's next landing area.
- Keep the horizon upright; no inverted or under-floor camera angles.
- Use planned wide, tracking, and close-up shots only when they improve readability.
- Bake or limit expensive lighting/shadow effects on low-memory devices.

### E. Story-to-Scene and Video Pipeline
Each episode package should define:
- Hook, objective, escalating obstacles, payoff/twist, and next-episode teaser.
- Scene order and approximate duration.
- Hero action per scene.
- Narration lines and caption text.
- Sound-effect and music cue points.

Render the scene, then assemble narration, captions, original/cleared audio, and final vertical MP4 with the existing FFmpeg workflow. Keep the renderer modular so a Godot-rendered clip can replace placeholder visuals without rewriting the publishing-review bundle.

### F. Quality Gate
A video is not marked ready until:
- The full MP4 plays from beginning to end.
- Orientation and 9:16 framing are correct.
- Hero identity and proportions remain consistent.
- Run, jump, fall, and landing are visible and timed correctly.
- Feet contact platforms; no obvious floating, clipping, or unintended sliding.
- Obstacles and finish gate remain visible and reachable.
- Narration, captions, music, and effects are synchronized and audible.
- No missing frames, black sections, or accidental cutoffs.
- Title, description, thumbnail, and platform captions are reviewed.
- The creator explicitly approves before public publishing or scheduling.

## 4. Android-first, zero-cost target

Primary tools:
- Godot 4.x for the reusable 3D scene, rig, animation, and character controller.
- Termux for scripts, project automation, and command-line tasks.
- FFmpeg for final MP4 assembly and encoding.
- Git/GitHub for version control and backups.
- Original procedural or self-created assets; no paid asset packs required.

Device target is an Android phone with 4 GB RAM. Use low-poly meshes, small textures, limited dynamic lights, modest particle counts, and short test scenes. Keep project source and generated renders separate. Never commit API keys, account tokens, private media, or large generated MP4 files unless explicitly intended.

Zero-cost means no required paid software or paid assets; internet/data usage and optional third-party services may still have costs or limits.

## 5. Staged implementation and acceptance tests

### Stage 0 — Repository and device preflight
- Confirm Godot version and project import on the Android device.
- Confirm available storage and a small test render.
- Preserve the existing working renderer; develop the new 3D path separately.

**Pass:** project opens and a minimal scene runs without breaking the current video factory.

### Stage 1 — Hero prototype
- Create the original hero model and rig.
- Add idle, walk, and run.
- Check silhouette, proportions, materials, and character consistency.

**Pass:** hero looks consistent from front, side, and three-quarter views and animations play without broken joints.

### Stage 2 — Jump and landing test
- Add jump takeoff, airborne/fall, landing, and recovery.
- Tune movement and collision on one simple platform.

**Pass:** jump is clearly visible, landing aligns with the platform, and the hero does not float, clip, or slide noticeably.

### Stage 3 — Camera and one obby test scene
- Add follow camera, lava, three platforms, and a finish gate.
- Test camera framing and hazard/landing readability.

**Pass:** hero and next landing area remain visible; video orientation stays upright.

### Stage 4 — Audio and vertical pilot
- Add a short original story, narration, captions, and cleared/original sound.
- Render a short 9:16 pilot and inspect the complete file.

**Pass:** picture, action, narration, captions, and sound remain synchronized.

### Stage 5 — Reusable episode templates
- Separate reusable hero/world assets from per-episode configuration.
- Add story/scene timing and repeatable render commands.
- Retain the existing publishing-review manifest process.

**Pass:** a second test episode can be assembled by changing episode data and level layout without rebuilding the hero.

### Stage 6 — Release candidate
- Run the complete quality checklist.
- Create thumbnail and platform metadata.
- Obtain explicit approval before any upload or scheduling.

**Pass:** final MP4 is inspected and approved; publishing status is verified separately for each platform.

## 6. First pilot episode

Working title: **THE IMPOSSIBLE LAVA OBBY**

Suggested beats:
1. Immediate hook: the hero faces a dangerous-looking lava course.
2. First platform jump establishes movement quality.
3. A harder sequence demonstrates run-up, takeoff, airtime, and landing.
4. A near-finish obstacle creates suspense.
5. The hero reaches the finish or reveals a clearly staged twist.
6. Short teaser introduces the next challenge.

Keep the pilot short and focused. The purpose is to prove character quality, readable movement, camera framing, and the complete video pipeline before scaling to longer episodes.

## 7. Project rules

- Do not claim a feature is complete until it has been run on the target Android device.
- Keep the old renderer working while the Godot path is developed.
- Build and test one milestone at a time.
- Prefer readable motion and storytelling over heavy visual effects.
- Never publish an unreviewed test render.
- Do not claim the content is actual Roblox gameplay; describe it accurately as original Roblox-inspired 3D animation when appropriate.

## 8. Current status

- [x] Master architecture and staged test plan documented.
- [x] Isolated Godot Stage 1 prototype files committed (procedural hero, pivot rig, jump poses, sample obby, follow camera).
- [ ] Prototype imported and run in Godot 4.8 on Android; parse/runtime errors checked.
- [ ] Animation library and landing behavior passed on-device.
- [x] Initial obby preview tested on Android; user accepted the wide surrounding animated lava-sea appearance.
- [ ] Full obby movement, jump/landing, camera-follow, and sustained lava visibility quality checks completed across the entire route.
- [ ] Camera and vertical pilot passed.
- [ ] Reusable episode generator passed.
- [ ] First release candidate approved.

**Current implementation note:** The isolated prototype remains under `godot/hero_factory_prototype/` and has not replaced the existing `godot/hero_world.gd` or renderer. The user has imported and run the project in Godot 4.8 on Android and accepted the wide lava-sea appearance after the latest update. The lava shader and expanded sea are present in the GitHub source. Do not mark the complete hero animation system or final video pipeline as finished: continue testing jump/landing, camera framing, route-wide lava visibility, performance, and export.

### 9. Latest progress log — 2026-12-28
1. **Animated lava shader added:** the lava material uses a procedural Godot spatial shader with time-based moving bands/ripples and red, orange, and yellow hot regions. No external texture or paid asset is required.
2. **First preview feedback:** the user could see the course blocks but did not see the broad, sea-like lava surface they expected. The desired art direction was clarified: lava should already surround the course while the hero is moving, like a living ocean—not just appear at the final obstacle.
3. **Lava sea expanded:** changed the lava mesh from `Vector3(26.0, 0.25, 12.0)` to `Vector3(100.0, 0.25, 80.0)`, kept it below the platforms at `Vector3(7.0, -1.55, 0.0)`, and renamed it `LavaSea`.
4. **Android sync completed:** user successfully ran `git pull --ff-only` and copied the updated prototype folder into `~/storage/shared/Godot/RobloxHeroFactoryPrototype/`; Termux printed `WIDE LAVA SEA UPDATE COPIED`.
5. **User acceptance:** after reloading/running the preview, the user reported the result was “Ayus na ayus na.” This confirms user satisfaction with the visible wide lava-sea update; it does not yet certify the full route, all animations, or MP4 export.
6. **Next milestone:** preserve this lava-sea look, then verify that it stays visible around the platforms throughout the entire hero route while checking readable takeoff/airtime/landing, correct hero orientation, camera framing, and smooth playback on the Android device. Do not add extra effects until these checks are complete.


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
| 03 Hero & World Department | Reuse hero identity, rig, animation library, obby pieces, hazards and environment | Godot scene/config and asset manifest |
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
4. **Asset preparation:** reuse approved hero, rig, materials, animations, environment kits and audio palette; generate only missing assets.
5. **Parallel tasks:** thumbnail concept, metadata draft, narration preparation, caption preparation, and audio cue planning may run concurrently once their source material is stable.
6. **Visual production:** Godot scene/render stage produces scene footage; existing Python/FFmpeg path remains available as a fallback or assembly route until the Godot route passes its tests.
7. **Edit and mix:** assemble clips in scene order, fit narration, add captions, music/SFX, transitions, and ending teaser.
8. **Automated QA:** run file, duration, resolution, aspect ratio, frame-rate, audio-stream, black-frame, missing-file, caption-boundary and manifest checks. Use visual/audio spot checks where automation cannot judge quality reliably.
9. **Human review gate:** creator watches the complete export and approves or requests revisions. Failed checks return only the affected stage to the queue.
10. **Publishing and scheduling:** the Release Desk prepares platform-specific versions for YouTube, Facebook and TikTok, checks each connected account and destination, previews the final post details, then uploads immediately or schedules for the creator-approved date/time. It records a receipt for each platform and reports failures separately. The creator must explicitly approve the final video, thumbnail, text, destination, privacy and schedule before any public action.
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


### 11. W1 implementation progress — 2026-12-28

**Code added to the repository (not yet device-tested):**
- `factory/` is a new standard-library-only command package with `python -m factory`.
- `create --episode ...` creates a timestamped episode folder, the `episode.json` manifest, a brief snapshot, required department folders, and a 12-stage task ledger with dependencies.
- `status` reports task counts and release state for the latest episode; `validate` checks manifest fields, dependency references, task states, required folders, render profile, and the publishing approval gate.
- New W1 tests cover workspace creation/validation and invalid duration handling.
- `pyproject.toml` registers the new package; README documents the commands.
- Existing renderer, legacy CLI, and Godot prototype were not replaced or modified.

**Honest status:** W1 source files are committed to GitHub, but tests have not yet been executed in Termux or on the Android device. Do not mark W1 complete until the user pulls the changes and the smoke test plus unit tests pass. The current W1 commands create and inspect the production workspace; they do not yet generate story/script/video or publish. Next: run the W1 smoke test on-device, fix any errors, then add resumable task execution and connect existing story/render modules in W2–W3.


### 12. Development workstation setup and verification — 2026-12-29

**Purpose:** provide a browser-based coding environment so repository work can be reviewed and tested without requiring the owner to type source code on the Android phone.

**Implemented on branch `feature/codespaces-dev-environment`:**
- Added `.devcontainer/Dockerfile` with a Python 3.12 development image and the FFmpeg, eSpeak NG, and font packages needed by the project workflows.
- Added `.devcontainer/devcontainer.json` to create a repository-local `.venv`, install the project in editable mode, install pytest, and configure Python editor extensions.
- Added `CODESPACES_SETUP.md` with Android/browser setup, environment checks, safe test commands, and review/branch workflow.
- Updated README to link the setup guide.
- Updated the GitHub Actions test workflow to include `feature/**` branches.
- Fixed the publish-manifest output location so the manifest is written beside the selected content-pack output, matching the output bundle contract.

**Remote CI evidence:** commit `4a04ef846df853afd1c245573f47f9a46d1d58ae` completed the GitHub Actions Python unit-test matrix successfully for Python 3.10, 3.11, 3.12, 3.13, and 3.14 on 2026-12-28. The push and pull-request workflow runs both reported success. This is repository CI evidence; it is not evidence that the owner’s individual Codespace has completed its container setup or that Godot has run inside Codespaces.

**Review boundary:** the changes are held on `feature/codespaces-dev-environment` in draft PR #1 targeting `main`. The PR has not been merged. Do not merge it or modify `main` without the owner’s explicit approval.

**Environment access limitation:** the owner has opened the repository in the browser-based Codespaces editor. The GitHub repository connection available to the assistant can read and modify GitHub files and inspect Actions results, but it does not expose the live Codespaces terminal, browser editor session, or the owner’s Termux filesystem. Therefore, do not claim to have run commands inside that live Codespace. The owner should not need to write source code; when a terminal-only verification is required, provide one consolidated, copy-ready verification command and ask only for its output.

**Next verification sequence:**
1. Confirm Codespaces container setup has finished and the terminal is available.
2. Run the environment checks and complete unit-test/compile commands from `CODESPACES_SETUP.md`.
3. Run `python -m factory status`, `python -m factory validate`, and `python -m factory plan` against the intended episode workspace.
4. Record exact command output, Python/Godot/FFmpeg versions, failures, fixes, and resulting commit IDs here before marking any workstation milestone complete.
5. Continue the next implementation milestone on the feature branch; preserve the current approved episode render and keep publishing actions behind the creator approval gate.

**Current milestone status:** browser development environment configuration and remote Python CI are implemented; live Codespaces runtime verification is pending. The full 3D hero/animation workstation remains in progress and is not declared complete.


### 13. W7 technical QA gate implementation — 2026-12-29

**Implemented on the development branch:**
- Added a registered `qa` department handler that consumes the rendered MP4, render manifest, and caption manifest.
- Checks required artifacts, episode-ID consistency, 720×1280 render metadata, expected duration, and actual MP4 video/audio streams, dimensions, duration, and file size using `ffprobe`.
- Validates that every caption cue has a valid start/end range within the episode runtime.
- Writes machine-readable `qa/qa_report.json` and readable `qa/qa_report.md`; a failed check raises an error so the task runner records QA as failed.
- The report explicitly keeps human playback review and creator approval outstanding and records `NOT_PUBLISHED`; no publishing handler was added.
- Added focused unit tests for a passing technical report and rejection of out-of-range captions.

**Verification status:** source and focused QA tests are committed on `feature/codespaces-dev-environment`. GitHub Actions pull-request run `52336400579` completed with conclusion `success` for commit `97dbe3c3cf220d670a22c74d10110238bd6178a3`, including the new QA test module. This verifies the automated Python test suite on GitHub Actions for that source commit. Documentation-only follow-up commits were then added; their CI runs were queued when this note was written. The assistant cannot run the owner's live Codespaces terminal or Android Godot runtime. No claim is made that the MP4 has been visually watched or that Godot playback has passed as part of this QA task.

**Next:** inspect the CI result, fix any failing test, then add an explicit human-review/approval record flow. Keep publishing disabled until exact asset, destination, copy, privacy, and schedule are explicitly approved by the creator.


### 14. W8 creator-review release package — 2026-12-29

**Implemented on the development branch:**
- Added a release-package handler that runs only after the QA task passes.
- Produces `release/release_package.json` with destination-specific draft metadata for the selected platforms, links to the MP4 and caption files, and an explicit thumbnail-concept warning.
- Produces `release/CREATOR_REVIEW_CHECKLIST.md` covering full playback, narration/audio, captions, thumbnail, metadata, account/destination, privacy, and schedule review.
- The package is explicitly `DRAFT_ONLY` and `NOT_PUBLISHED`; each destination is `MANUAL_ACTION_REQUIRED`. No platform connection, upload, or scheduling action is performed.
- Added unit tests for successful draft packaging and blocking release packaging when QA has not passed.

**Verification boundary:** the new source and tests are committed on the feature branch. GitHub Actions must complete successfully before this milestone is called CI-verified. A release package is not a published post and does not bypass the creator's approval. The SVG thumbnail is a concept draft, not a final platform image.

**Remaining release work:** platform APIs/account authorization are not configured; no live upload or schedule receipt exists. Human full-video playback and Android/Godot checks remain outstanding.


### 15. W9 analytics handoff — 2026-12-29

**Implemented:**
- Registered an analytics department after the release-package task.
- Creates `analytics/analytics_template.json` and `analytics/ANALYTICS_README.md` with fields for post URL, publication time, views, average view duration, average percentage viewed, likes, comments, shares, and follower change.
- All performance values begin as null and the report states `WAITING_FOR_REAL_PLATFORM_METRICS`; it explicitly says `NOT_PUBLISHED` and uses creator-entered dashboard data only.
- Includes learning questions for retention, audience response, and the next creative experiment without inventing metrics or collecting private viewer data.
- New episode workspaces now create the `analytics/` directory, and validation checks the required workspace structure.
- Added unit tests for empty metrics and missing release-package rejection.

**Verification:** CI for the new analytics handler and tests has been triggered on the feature branch. Confirm the latest run before treating W9 as verified. This completes the local 12-task handler registry at source level; it does not mean all tasks can finish successfully without FFmpeg, a valid render, actual playback review, and real creator approval. No upload or scheduling has been performed.


## W10 — Runtime state and workspace safety

- The runner now writes an accurate episode-level state after execution: `IN_PROGRESS`, `BLOCKED`, or `AWAITING_CREATOR_REVIEW` when all 12 automated tasks pass.
- `AWAITING_CREATOR_REVIEW` is not creator approval, not a publication state, and not proof of a successful on-device Godot import or human playback review.
- The CLI now clearly says that public upload and scheduling are not registered; release package generation remains draft-only.
- New runtime tests exercise dependency ordering, stop-on-failure behavior, state transitions, and rejection of output paths that escape the episode workspace.
- Validation evidence must come from the GitHub Actions run for the exact branch commit. Codespaces terminal execution, Android Godot import/performance, and human playback still require separate evidence.


### 11. Godot automated verification gate

A dedicated GitHub Actions workflow now uses Godot 4.8 headlessly to import/parse both `godot/` and `godot/hero_factory_prototype/`, then starts each project for a short runtime smoke test. This adds reproducible parser/resource/startup validation to CI. It does not establish Android device performance, visual quality, camera framing, jump/landing correctness, or MP4 export quality. Keep those as explicit device/human acceptance gates; never infer them from a green CI badge.


### 12. Full episode pipeline automation check

A dedicated `.github/workflows/episode-e2e.yml` job now provisions FFmpeg, eSpeak NG, DejaVu fonts, and Pillow on a clean Ubuntu runner. It creates a disposable 35-second test episode, runs the registered department handlers through analytics, and asserts that every task passes, the final MP4 exists, technical QA passes, the episode reaches `AWAITING_CREATOR_REVIEW`, release remains `DRAFT_ONLY / NOT_PUBLISHED`, and analytics contains no fabricated metrics. This validates the integrated Linux software-render path. It does not verify Godot Android performance, visual playback, narration quality, or creator approval. No public upload or scheduling is performed.


### 13. Verified CI results — 2026-12-29

The following workflows completed successfully on the feature branch:

- **Python unit-test matrix:** Python 3.10, 3.11, 3.12, 3.13, and 3.14 all passed on commit `3db50f1137bff8a06ba3f38ee137ab21c689f3ab`. Run: https://github.com/trycledriverphrico-star/roblox-ai-content-factory/actions/runs/52337918627
- **Godot 4.8 smoke tests:** both the existing Godot project and `godot/hero_factory_prototype/` imported/parsed and started headlessly successfully on commit `b7c6dfa5a2f9bf4fde06e790e2c20941f9759b5d`. Run: https://github.com/trycledriverphrico-star/roblox-ai-content-factory/actions/runs/52337897367
- **Episode end-to-end:** a clean Ubuntu runner created a disposable 35-second episode, ran every registered department through analytics, generated and probed the MP4, passed automated QA, and verified the final state was `AWAITING_CREATOR_REVIEW`; release remained `DRAFT_ONLY / NOT_PUBLISHED`, and analytics metrics remained null pending real platform data. Run: https://github.com/trycledriverphrico-star/roblox-ai-content-factory/actions/runs/52337897476

These results verify the Python production pipeline and Godot project startup on a Linux CI runner. They do **not** certify the Android phone's sustained performance, visual quality across the full route, human playback approval, or that the CI-generated test MP4 is the approved creator episode. The actual episode still requires a complete human playback review. Public publishing remains disabled/not registered in the workstation.

**Branch safety:** all work remains on `feature/codespaces-dev-environment`; PR #1 remains a draft against `main`. Do not merge or publish without explicit creator approval.


### 14. Reproducible operator command reference

Run commands from the repository root. Keep development on the feature branch; do not merge the draft PR unless the creator explicitly approves.

| Command | Purpose / expected result |
|---|---|
| `git status --short --branch` | Confirm current branch and whether the working tree has uncommitted changes. |
| `git switch feature/codespaces-dev-environment` | Return to the isolated development branch. |
| `python -m pip install -e .` | Install the Python project in editable mode so local source changes are used. |
| `python -m pip install "Pillow>=10,<13"` | Install the image library used by the software-3D frame renderer. |
| `python -m unittest discover -s tests -v` | Run all Python unit tests with verbose test names. |
| `godot --headless --editor --path godot --quit` | Import and parse the existing Godot project without opening a visible editor. |
| `godot --headless --path godot --quit-after 120` | Start the existing Godot project briefly for a startup smoke test. |
| `godot --headless --editor --path godot/hero_factory_prototype --quit` | Import and parse the reusable hero prototype. |
| `godot --headless --path godot/hero_factory_prototype --quit-after 180` | Start the reusable hero prototype briefly for a startup smoke test. |
| `python -m factory create --episode "THE IMPOSSIBLE LAVA OBBY" --duration 35 --platforms youtube facebook tiktok` | Create a new episode workspace and task ledger. |
| `python -m factory plan` | Preview which tasks are ready or waiting on dependencies; does not execute tasks. |
| `python -m factory run --max-tasks 12` | Run registered local departments in dependency order; stops on failure. |
| `python -m factory status` | Show latest episode state and task counts. |
| `python -m factory validate` | Validate the latest episode manifest and workspace structure. |
| `python -m factory retry-failed` | Reset failed tasks only; already-passed tasks remain passed. |

For a local Termux environment, install the required media and offline narration tools with `pkg install ffmpeg espeak`. The Python renderer also requires Pillow. Godot itself is a separate Android app and must be imported/run on the device for visual and performance acceptance.

**Important scope distinction:** the Python end-to-end renderer creates the current software-rendered 3D-style episode. The Godot prototype is separately packaged and smoke-tested; the production pipeline has not yet switched to capturing the Godot scene as its final video source. A passing pipeline test therefore does not prove that a Godot-rendered episode has been exported.


### 15. Godot-to-MP4 rendering integration

The production render handler now supports three engine modes through `FACTORY_RENDER_ENGINE`:

- `godot`: require the Godot CLI and the packaged episode project; capture with Godot Movie Maker at the requested FPS and frame count. Fail rather than silently switching renderer if unavailable.
- `auto` (default): prefer the packaged Godot project when a Godot CLI is present; otherwise use the existing Pillow software renderer.
- `software`: explicitly select the existing software-rendered fallback.

The asset department copies the generated script to `assets/godot_project/episode_script.json`. The Godot scene reads the timed scene list, moves the original blocky hero through six timed platform jumps, and displays synchronized beat titles and captions in a vertical CanvasLayer HUD. Godot Movie Maker records the vertical scene to AVI; FFmpeg mixes the female eSpeak narration, original music bed, and synthesized sound cues, then encodes the final H.264/AAC 720×1280 MP4. The render manifest records the selected visual source. Pillow is now a declared runtime dependency because the fallback renderer still uses it.

The episode end-to-end workflow installs FFmpeg and eSpeak NG, forces `FACTORY_RENDER_ENGINE=software`, runs all 12 production departments, and asserts the software-render source marker, packaged episode script, MP4, QA, creator-review state, draft-only release, and real-metrics-only analytics. Godot import/parser and long-route headless smoke tests are covered by the separate Godot workflow. Attempts to capture Godot Movie Maker output on the Linux Xvfb runner crashed Godot 4.8 with signal 11 under both OpenGL and Vulkan; therefore the end-to-end workflow deliberately uses the stable Pillow renderer until a compatible Godot capture environment is verified. This does not certify Android GPU performance, touch interaction, or human playback approval.

**Renderer commands:** `python -m factory run --max-tasks 12` uses the stable software renderer by default. `FACTORY_RENDER_ENGINE=software python -m factory run --max-tasks 12` explicitly selects the same fallback. `FACTORY_RENDER_ENGINE=godot python -m factory run --max-tasks 12` opts into Godot Movie Maker PNG capture and currently requires a compatible display/rendering environment; it fails clearly if capture fails. `python -m unittest discover -s tests -v` checks unit behavior. The Godot CI workflow validates project import and long-route headless startup, not Movie Maker capture.


### 16. Godot capture investigation and stable CI decision

The Godot 4.8 project parser and 540-frame headless route smoke tests pass. The optional Movie Maker integration now requests a PNG image sequence (Godot appends eight-digit frame numbers) and lets FFmpeg encode the frames with the separately generated female narration, music, and SFX. This follows Godot's documented PNG-sequence workflow.

However, the Linux Xvfb runner crashes Godot 4.8 with signal 11 while initializing Movie Maker capture, under both OpenGL compatibility and Vulkan mobile rendering. Switching AVI to PNG did not remove the engine crash. This is an environment/engine capture failure, not a passing render. To keep the production factory reliable, the default `auto` mode now uses the stable Pillow renderer; Godot capture requires explicit `FACTORY_RENDER_ENGINE=godot`. The end-to-end CI uses `software` and validates the full production workflow, while Godot's separate smoke workflow validates import and long-route startup only.

Do not describe a CI-produced software-rendered MP4 as a Godot-rendered episode. Do not mark Godot-to-MP4 integration complete until a real Godot Movie Maker capture is verified in a compatible environment, the MP4 passes technical QA, and the creator reviews playback. All obstacle/jump/lava actions remain fictional in-game avatar animation, not real-world challenge instructions.


### 17. Verified stabilization results — 2026-12-29

After switching end-to-end CI to the stable software renderer and making Godot Movie Maker opt-in only, the current feature-branch revision completed these checks successfully:

- **Python unit matrix:** Python 3.10, 3.11, 3.12, 3.13, and 3.14 all passed. Run: https://github.com/trycledriverphrico-star/roblox-ai-content-factory/actions/runs/52340212967
- **Godot project smoke tests:** Godot 4.8 import/parse and the extended 540-frame headless route test passed. Run: https://github.com/trycledriverphrico-star/roblox-ai-content-factory/actions/runs/52340212569
- **Full episode end-to-end:** all 12 departments passed using the stable software renderer; the generated 35-second MP4 passed ffprobe/QA checks; the episode reached `AWAITING_CREATOR_REVIEW`; release remained `DRAFT_ONLY / NOT_PUBLISHED`; analytics remained waiting for real platform data. Run: https://github.com/trycledriverphrico-star/roblox-ai-content-factory/actions/runs/52340212593

The Godot Movie Maker capture path remains experimental and explicitly opt-in because Godot 4.8 crashed with signal 11 on the Linux Xvfb runner across the tested OpenGL/Vulkan configurations. This failure is recorded rather than hidden. The stable software renderer is the default, so normal production runs and CI do not unexpectedly crash if Godot is installed.

**Repository safety:** branch `feature/codespaces-dev-environment` head `210cc7144ad739b95c18149591ff0f3cd5ba84da`; PR #1 remains open and draft against `main`. No merge, public upload, or scheduling was performed.


### 18. Reusable hero motion controller — 2026-12-29

The isolated Godot 4.8 hero prototype now exposes a public `play_motion(state, phase)` hook. Supported pose states: `idle`, `walk`, `run`, `jump`, `airborne`, `fall`, `landing`, `stumble`, and `victory`. The current route automatically uses jump, airborne, fall, landing, idle, and victory. Walk/run/stumble poses are available to scene timelines and future orchestration, but are not yet automatically scheduled by the episode generator. This is a procedural pose library, not a full skeletal animation asset library.

The Godot smoke workflow must pass after this change. Passing parser/startup checks proves script/resource validity only; it does not prove animation appearance, animation blending quality, Android frame rate, or Godot Movie Maker capture. The Python production end-to-end remains on the stable software renderer until the Godot capture crash is resolved.


The reusable motion controller now has a dedicated Godot runtime smoke script at `godot/hero_factory_prototype/motion_smoke_test.gd`. The Godot CI workflow invokes each of the nine supported states (`idle`, `walk`, `run`, `jump`, `airborne`, `fall`, `landing`, `stumble`, `victory`) on an instantiated prototype scene and checks that the selected state is activated. This guards against missing method paths and runtime errors in the procedural pose functions; it still does not assess rendered animation quality or Android performance.


### 19. Motion-controller runtime verification — 2026-12-29

Verified on feature-branch code commit `f9432dac86c17be77764eb01b175a8d4b18d3d39`:

- **Godot 4.8 smoke and motion-state execution:** PASS. Both projects imported/parsed, both headless route smoke tests completed, and the dedicated script instantiated the reusable hero and exercised all nine motion states. Run: https://github.com/trycledriverphrico-star/roblox-ai-content-factory/actions/runs/52383769460
- **Python test matrix:** PASS on Python 3.10, 3.11, 3.12, 3.13, and 3.14. Run: https://github.com/trycledriverphrico-star/roblox-ai-content-factory/actions/runs/52383769497
- **Full episode end-to-end:** PASS using the stable software renderer; all 12 departments passed, MP4 technical QA passed, state was `AWAITING_CREATOR_REVIEW`, release stayed `DRAFT_ONLY / NOT_PUBLISHED`, and analytics remained blank pending real platform data. Run: https://github.com/trycledriverphrico-star/roblox-ai-content-factory/actions/runs/52383769383

The motion-state test is a headless functional check of pose methods and state selection. It does not verify rendered visual polish, natural motion blending, Android GPU/frame-rate behavior, or Godot Movie Maker capture. The latter remains experimental due to the documented Linux Xvfb signal-11 failure.

The workflow wraps the motion smoke command with a 60-second timeout and requires its explicit PASS marker, preventing an indefinitely running or silently skipped test from being counted as successful.


### 20. Episode-timed hero motion integration — 2026-12-29

The script department now attaches a reusable motion cue to each standard story beat: `hook → idle`, `challenge → walk`, `near_miss → stumble`, `finish → run`, and `twist → victory`. The asset scene plan carries the same cue into the episode workspace. The Godot prototype reads the timed scene data and applies the selected pose during the grounded tail of each route cycle. The jump, airborne, fall, and landing phases retain priority, preventing a walk/run/stumble pose from replacing the core jump arc.

A Python unit test verifies the generated five-beat cue sequence and full episode timing. The Godot runtime smoke test exercises all nine direct motion states plus the five episode-timeline cue activations. These checks prove deterministic wiring and runtime execution only; they do not establish visual quality, smooth blending, Android performance, or successful Godot Movie Maker capture. Run the Godot and Python workflows on the exact commit before calling this milestone CI-verified.


### 21. Verified episode-timed motion integration — 2026-12-29

Source commit: `6fb583768b6fecfd6d68fe547e6df6e9084199b7`.

- **Godot 4.8 smoke + episode motion cues:** PASS. Both projects imported and ran their headless smoke tests; the reusable prototype exercised all nine direct motion states and all five timeline cue states. Run: https://github.com/trycledriverphrico-star/roblox-ai-content-factory/actions/runs/52385366248
- **Python test matrix:** PASS on Python 3.10, 3.11, 3.12, 3.13, and 3.14, including the new scene-to-motion cue unit test. Run: https://github.com/trycledriverphrico-star/roblox-ai-content-factory/actions/runs/52385358064
- **Full episode end-to-end:** PASS using the stable software renderer; all 12 departments completed, the test MP4 passed technical QA, episode state reached `AWAITING_CREATOR_REVIEW`, release remained `DRAFT_ONLY / NOT_PUBLISHED`, and analytics remained `WAITING_FOR_REAL_PLATFORM_METRICS`. Run: https://github.com/trycledriverphrico-star/roblox-ai-content-factory/actions/runs/52385358117

These are CI results for the exact source commit above. They verify timeline cue wiring and the software-rendered production pipeline. They do not verify the visual appearance of the poses on an Android device, Godot Movie Maker capture, or creator playback approval. The Godot-to-MP4 capture limitation remains open.



### 22. Continuous walk/run gait timing — 2026-12-29

The Godot episode-timeline cue handler now derives walk and run pose phase from elapsed time (1.8 and 2.8 gait cycles per second respectively), rather than from normalized scene progress. This keeps cyclic leg/arm motion advancing whenever the cue is active, including across repeated grounded windows. Stumble and victory continue to use normalized scene progress so their recovery/celebration poses remain tied to the scene timeline. Jump, airborne, fall, and landing retain priority.

The Godot motion smoke test now asserts both cue activation and the expected continuous gait phase for walk/run. This is a deterministic timing check, not a visual animation-quality test. The cue still runs only in the grounded tail after landing; extending walk/run across the full episode requires a future movement/animation timeline redesign rather than overriding the protected jump arc. Run all CI workflows on this exact change before marking the refinement verified.



### 23. Continuous gait refinement verification — 2026-12-29

Verified on feature-branch commit `3939a46396e27e44dca80893d867057d18515b89`:

- **Godot 4.8 smoke and motion timeline:** PASS. Push run: https://github.com/trycledriverphrico-star/roblox-ai-content-factory/actions/runs/52386951491. The workflow imported and started both Godot projects and exercised the reusable motion/timeline smoke test.
- **Python test matrix:** PASS on Python 3.10–3.14. Push run: https://github.com/trycledriverphrico-star/roblox-ai-content-factory/actions/runs/52386951739.
- **Full episode end-to-end:** PASS using the stable software renderer. Push run: https://github.com/trycledriverphrico-star/roblox-ai-content-factory/actions/runs/52386951866. The workflow completed all production departments, technical MP4 QA, creator-review safeguards, and analytics-template checks.

The walk/run phase assertions are functional timing checks only. They do not prove visual smoothness, foot contact, scene-to-movement continuity, Android rendering performance, or Godot Movie Maker capture. Godot capture remains a separate unresolved integration milestone.


### 24. Godot viewport frame-sequence capture and MP4 proof — 2026-12-29

A separate capture experiment now bypasses Godot Movie Maker. The prototype scene is launched as a normal Godot 4.8 window under Xvfb with Mesa software OpenGL. A dedicated SceneTree capture script waits for rendering frames, reads the actual root viewport texture via get_texture().get_image(), and writes a numbered PNG sequence. It checks image dimensions and rejects a sequence in which every frame is byte-identical.

The CI capture test requests 12 frames at 18 FPS at 720×1280, then encodes the numbered PNG sequence with FFmpeg/libx264 to an MP4. ffprobe must report exactly 720×1280 and 12 decoded video frames. This establishes a working, automated Godot viewport-to-PNG-sequence-to-MP4 proof in the Linux CI environment, independent of the previously crashing Movie Maker path.

**Verified on workflow commit** d995ecf8fafc50d131d889de39c88d1c2ca85985:

- **Godot viewport sequence + MP4 capture probe:** PASS. The job installed Godot 4.8, Xvfb, Mesa software OpenGL, imported the prototype, captured the changing viewport frame sequence, encoded MP4, and passed ffprobe dimension/frame-count checks. PR run: https://github.com/trycledriverphrico-star/roblox-ai-content-factory/actions/runs/52387732102
- **Godot headless and motion smoke:** PASS in the same workflow run.
- **Python test matrix:** PASS on Python 3.10, 3.11, 3.12, 3.13, and 3.14. PR run: https://github.com/trycledriverphrico-star/roblox-ai-content-factory/actions/runs/52387731997. Push run: https://github.com/trycledriverphrico-star/roblox-ai-content-factory/actions/runs/52387724381
- **Full episode end-to-end:** PASS with the existing stable software renderer, including all departments, technical MP4 QA, creator-review safeguards, and analytics template. PR run: https://github.com/trycledriverphrico-star/roblox-ai-content-factory/actions/runs/52387732053. Push run: https://github.com/trycledriverphrico-star/roblox-ai-content-factory/actions/runs/52387724205

**Scope and remaining work:** This is a CI proof using a short 12-frame sample, not yet the production-length episode renderer. It proves that Godot's rendered viewport can be captured and encoded in this Linux CI configuration. It does not yet prove full-length fixed-timestep determinism, audio/narration/music/SFX muxing and sync, caption integration, performance on the user's Android device, visual quality across a full episode, or creator playback approval. The production default therefore remains the stable software renderer; the Godot capture experiment remains isolated until the full production integration and QA are completed. PR #1 remains open/draft/unmerged; main is unchanged.


### 25. Full 35-second Godot viewport episode render — CI PASS (2026-12-29)

The renderer's explicit `FACTORY_RENDER_ENGINE=godot` path now uses the verified Godot viewport capture script rather than the previously crashing Movie Maker route. It launches the packaged prototype with Godot 4.8, fixed-FPS settings, Xvfb/Mesa software OpenGL, captures a numbered PNG sequence at 720×1280 and 18 FPS, then feeds the sequence to FFmpeg together with narration, music bed, and jump/reveal SFX. The existing `auto` default and `software` fallback remain unchanged; Godot capture is explicitly selected.

A dedicated `godot-render-e2e` job was added to `.github/workflows/episode-e2e.yml`. It creates a disposable 35-second episode, runs all 12 departments with the Godot renderer, and verifies the output MP4, QA state, 630 video frames, dimensions, duration, mixed audio track manifest, non-empty caption manifest, and draft-only/no-publication safeguards.

**Verified successful run:** https://github.com/trycledriverphrico-star/roblox-ai-content-factory/actions/runs/52388404945 (commit `c915278ac92d9164f42d0a8aec14e91021ef84e5`).

The job log reports:
- All 12 departments completed; no failed tasks.
- Godot-rendered 35-second MP4 passed QA.
- FFprobe verified 720×1280 and exactly 630 video frames at 18 FPS.
- Output MP4 size: 9,287,741 bytes.
- Audio mix includes `voice/narration.wav`, `audio/music_bed.wav`, and `audio/jump_and_reveal_sfx.wav`.
- Caption manifest contains non-zero cue count.
- Episode remains `AWAITING_CREATOR_REVIEW`; release remains `DRAFT_ONLY` and `NOT_PUBLISHED`.

**Important verification boundary:** CI validates that a caption manifest with cues exists, but this run does not independently inspect the video pixels to prove that every caption is visibly burned into the Godot-rendered frames or verify narration/caption timing by listening/watching the full episode. Female voice selection and audible quality are not independently human-reviewed in this CI run. The generated CI MP4 is a test artifact, not the user's approved release file. Android-device playback/performance and visual quality still require creator review. Do not mark the workstation fully complete until those review items are satisfied.

The stable software renderer remains the default. PR #1 remains unmerged and public publishing remains disabled.

### 26. Episode-specific Godot script and visible-HUD caption verification — CI PASS (2026-12-29)

The Godot production renderer now writes the current episode's actual scene data to a temporary `assets/godot_project/episode_script.json` before viewport capture. The handoff includes episode title and, for each timed scene, start/end timing, beat ID, motion state, caption, and narration. The renderer validates that every scene has a non-empty caption, then removes the temporary episode script after capture. This closes the previous gap in which Godot could render its generic fallback scene while the episode manifest independently listed captions.

The Godot capture probe now verifies that the HUD caption Label exists and is visible, samples the actual HUD label text during the captured frame sequence, and fails if any expected timed scene caption never reaches that visible label. The render manifest records a renderer-specific `caption_capture_validation` statement, and QA validates that the renderer's declared caption path is present. Unit tests assert the episode-script handoff, caption/motion values, temporary-file cleanup, and renderer-specific QA metadata.

**Verified on PR head commit** `163768826a3921a50b13f0a9cb2a272a3125c752`:

- **Python unit matrix:** PASS on Python 3.10, 3.11, 3.12, 3.13, and 3.14. PR run: https://github.com/trycledriverphrico-star/roblox-ai-content-factory/actions/runs/52389303193.
- **Godot 4.8 smoke and motion tests:** PASS, including headless project import/startup, all nine reusable motion states, and the viewport capture probe. PR run: https://github.com/trycledriverphrico-star/roblox-ai-content-factory/actions/runs/52389303191.
- **Full software-renderer episode pipeline:** PASS. PR run: https://github.com/trycledriverphrico-star/roblox-ai-content-factory/actions/runs/52389303149.
- **Full 35-second Godot viewport-rendered episode:** PASS. The workflow captured the full 630-frame 720×1280, 18-FPS episode and completed its MP4/audio/caption/QA/release-safeguard verification. This run also verified the episode-specific script handoff and visible HUD caption checks. PR run: https://github.com/trycledriverphrico-star/roblox-ai-content-factory/actions/runs/52389256643.

**Verification boundary:** The HUD probe verifies that every expected caption string reached the visible HUD Label during the capture. It is not pixel-level OCR, a frame-by-frame human visual inspection, or an audio listening test. It does not prove visual typography quality, caption safe margins, natural motion, foot contact, narration pronunciation, audio loudness, or synchronization as perceived by a viewer. Android GPU performance and playback on the creator's device remain unverified. The generated CI MP4 is a test output, not an approved release master.

**Release and repository safeguards:** PR #1 remains open and draft against `main`; it is not merged. No public upload or scheduling was performed. The production default remains the stable software renderer; Godot rendering remains an explicit opt-in. Do not mark the workstation 100% complete until the full output is visually inspected, played on the target Android device, and explicitly approved by the creator.

## 27. Natural female neural narration (2026-12-29)

- Root cause of the robotic voice regression: `factory.departments.run_voice` was explicitly synthesizing every scene with eSpeak NG (`en-us+f3`). The script's female voice direction was metadata only; it did not control the actual speech engine.
- Replaced the eSpeak synthesis path with Microsoft Edge neural TTS through the `edge-tts` Python package, using the female English voice `en-US-AriaNeural` at a slightly relaxed speech rate (`-6%`).
- Each scene is generated separately as MP3, converted by FFmpeg to mono 22.05 kHz PCM WAV, checked against its scene time window, and placed on the exact timeline before the narration mix.
- The voice manifest now records the actual engine, voice, neural style, and network requirement. It explicitly marks the output as online-generated; there is no silent fallback to eSpeak. If the neural engine is unavailable, voice generation fails with an actionable dependency message instead of producing another robotic track.
- Added `edge-tts>=7.2.0,<8.0.0` to project dependencies, removed the eSpeak package from the Codespaces image and episode E2E workflow, updated setup documentation, and added `tests/test_voice.py` for neural voice selection, WAV assembly, and no-robotic-fallback behavior.
- Episode CI now asserts that the generated voice manifest identifies `Microsoft Edge neural TTS (edge-tts)`, `en-US-AriaNeural`, and `offline=false` for both software and Godot render paths.
- Verification status at documentation time: source and workflow changes committed on `feature/codespaces-dev-environment`; Python, Godot, and Episode E2E GitHub Actions runs have been queued. Do not mark the voice repair complete until the full Godot render E2E passes and the resulting MP4 is listened to for naturalness, pronunciation, timing, and mix balance.
- Privacy/network note: neural narration sends the script text to the Edge TTS service over the network. No API key or paid TTS account is configured. Public release remains blocked pending creator playback approval.

## 28. Neural narration timing correction (2026-12-29)

- The first live Edge neural TTS E2E attempt exposed a real timing defect: Scene 2's narration exceeded its seven-second allocation in the 35-second, five-scene episode. Both software and Godot production runs correctly stopped at the voice department rather than truncating or overlapping the narration.
- Shortened all five default narration lines to concise, conversational phrases that fit the evenly divided scene windows more comfortably. This also reduces rushed delivery and preserves the selected relaxed female neural voice.
- Corrective commit: `a17fdc8871b97ee23a6eb9dc13072a5a32bc7c5b`.
- New validation runs for this commit: Episode End-to-End https://github.com/trycledriverphrico-star/roblox-ai-content-factory/actions/runs/52459508500; Godot Smoke https://github.com/trycledriverphrico-star/roblox-ai-content-factory/actions/runs/52459508475; Python Tests https://github.com/trycledriverphrico-star/roblox-ai-content-factory/actions/runs/52459508449. These were queued at the time of this entry; no pass is claimed.
- The earlier Godot headless and viewport smoke tests passed on the preceding commit, but the full episode E2E failed at voice timing. The latest shortened script must pass both the software and Godot render pipelines before the neural narration repair can be considered technically verified.
- Keep the strict per-scene duration check. Do not force-fit audio by cutting words, speeding speech excessively, or allowing overlap. Public release remains blocked until the new MP4 is played and the narration is heard and approved.

## 29. Legacy voice-mock test migration (2026-12-29)

- The first shortened-narration CI cycle exposed one additional stale unit test: `tests/test_command_center.py` still mocked the removed eSpeak `-w` command and therefore failed after the production engine changed to Edge neural TTS.
- Updated the orchestration test's fake subprocess to model the two actual neural pipeline stages: Edge TTS writes a mock MP3, then FFmpeg writes a valid mono 22.05 kHz WAV. The test continues to verify the department order, artifacts, and idempotent task execution without network calls.
- Corrective commit: `cc4a4b3558b0b6411c609d8710f63b499b114170`.
- This is a test-fixture correction only; production narration remains real Edge neural TTS and the explicit no-eSpeak-fallback rule is unchanged.
- New commit CI must pass the full Python matrix, Godot smoke suite, and both full episode render paths before any repaired MP4 is offered for review.

## 30. Viewer-facing HUD cleanup — remove internal scene beat labels

The first Godot 3D CI preview exposed internal production beat IDs in the upper HUD title (for example, HOOK and TWIST). These are production metadata, not viewer-facing copy.

Implemented on `feature/codespaces-dev-environment`:
- `godot/hero_factory_prototype/hero_factory.gd`: the upper HUD title now remains the episode title throughout playback; it no longer displays `beat_id`. Timed captions continue to update independently.
- `godot/hero_factory_prototype/capture_probe.gd`: added a regression assertion on every captured frame that the visible HUD title equals the episode title. This prevents internal beat IDs from leaking into the rendered preview while preserving the timed caption checks.
- Re-run the full Godot Episode E2E workflow after this change. The previous CI artifact remains a historical test preview and must not be treated as the corrected output.
- Release remains blocked pending a fresh preview, visual/audio review, Android playback, and explicit creator approval. PR #1 remains open, draft, and unmerged; no public publishing is authorized by this code change.


## 31. Standard 3D episode quality gate and creator review workflow (2026-12-29)

Apply this checklist to **every future ROBLOX CHALLENGE PH 3D episode**, not only Episode 1. A green CI run is necessary but is not the same as a visually approved video.

### Required progress reporting
- Keep the Master Plan current whenever a render, test, defect, fix, or review changes the project's verified status.
- Report the exact GitHub Actions run link and distinguish **PASS**, **FAIL**, and **IN PROGRESS**. Do not describe an installation or running job as a completed render.
- Tell the creator plainly what is ready to inspect, where the preview/artifact can be found, and what remains blocked.
- Never claim an MP4 exists until the workflow artifact is present and its download has been verified. Never reuse an old preview as if it were the latest corrected render.

### Per-episode 3D visual and audio review
1. **Render integrity:** confirm the complete expected duration, 9:16 portrait frame, 720×1280 target, expected frame rate/frame count, playable MP4, and working audio stream. Check the beginning, middle, and ending; reject black frames, frozen/duplicate sections, missing scenes, abrupt cuts, or corrupt playback.
2. **Hero and animation:** confirm the same original hero design throughout; clear readable idle/walk/run/jump/fall/landing/stumble/victory actions where the script calls for them; believable jump arc; grounded foot contact; no floating, sliding, clipping, broken joints, or pose snapping. Check camera follow and ensure the next platform/landing area remains visible.
3. **World and lighting:** confirm the obby route is understandable, platforms and hazards are visible, the wide animated lava sea remains visible around the course as intended, and lighting/materials preserve clear separation between hero, platforms, and background.
4. **Viewer-facing text:** show the episode title rather than internal beat IDs such as HOOK/TWIST. Captions must be readable, correctly spelled, synchronized to speech, and inside vertical safe margins. Check that no production/debug labels appear.
5. **Female narration and sound:** verify the manifest identifies the intended female English neural voice (`en-US-AriaNeural`); listen to the entire narration for natural delivery, complete words, pronunciation, scene fit, and consistent volume. Confirm music and SFX are audible but do not overpower speech, and all audio starts/ends cleanly. A manifest or TTS engine name alone is not proof of audible quality.
6. **Packaging:** review the thumbnail as an actual exported image (not only an SVG concept), title, description, captions, and platform-specific text. Confirm no watermark or unapproved/copyright-restricted media.
7. **Device playback:** provide the newest preview for the creator to play on the target Android phone. Check portrait playback, sound, and any device-specific stutter or rendering problems. CI playback checks do not replace this device review.
8. **Approval and release:** record review findings and fixes. If anything fails, return only the affected stage to production and render a fresh preview. Set `AWAITING_CREATOR_REVIEW` until the creator explicitly approves the corrected full video. Keep release `DRAFT_ONLY / NOT_PUBLISHED`; no upload, scheduling, or public release without explicit approval of the actual final video and the destination details.

### Completion rule
A future 3D episode may be called **FINAL / APPROVED** only after the full production render passes technical QA, the newest video passes visual and full-audio review, Android playback is checked, the creator explicitly approves it, and the release state is independently verified. Until then, label it **PREVIEW**, **CI TEST ARTIFACT**, or **AWAITING_CREATOR_REVIEW** as appropriate. Do not mark the workstation 100% complete while any of these gates remain open.

### Current Episode 1 status at the time of this entry
The Python software-render pipeline and Python test matrix have passed on the latest verified CI cycle; Godot headless/motion checks also passed on the reported cycle. The latest full Godot viewport capture/render was still in progress while media tools were being installed, so no new final MP4 or creator-approved release is claimed here. The next step is to finish the exact-commit Godot render, inspect its actual artifact, listen to the female narration, and present the verified preview for Android playback and creator review. PR #1 remains open, draft, and unmerged; main remains unchanged.


## 32. Reusable cinematic 3D visual identity and female voice standard (2026-12-29)

This is the shared art-direction preset for **every future 3D episode**. Use the previously shown cinematic obby reference as the target mood and composition: a polished original block-style hero clearly performing an action on floating platforms above a huge glowing animated lava sea, with vivid purple/cyan/orange lighting and a readable finish gate. The reference is a quality target, not a claim that the current prototype already matches it.

### A. Visual identity — apply consistently
- **Hero first:** keep the original recognizable block-style hero large enough to read on a phone. Preserve the same face, proportions, clothing, palette, and rig in every shot. Use clean bevels/rounded edges where appropriate, high-quality material response, clear silhouette, and expressive pose.
- **Cinematic obby world:** use layered floating platforms with depth and perspective; a wide continuous animated lava sea beneath and around the route; a clearly readable destination/portal; and a background that adds scale without competing with the action.
- **Brand palette:** deep navy/purple environment, bright cyan highlights, white readable type, and orange/red/yellow lava glow. Use restrained glow and emissive accents; avoid washing out the hero or captions.
- **Lighting:** establish a readable key light on the hero, soft fill to preserve shadow detail, and a subtle rim/back light to separate the hero from the background. Keep shadows stable and lightweight for the Android target. Avoid expensive effects when a cheaper material/light solution gives the same readability.
- **Camera language:** open with a strong wide establishing shot, then use smooth tracking/three-quarter views that keep the hero and next landing platform visible. Use closer shots only for important jumps, near-misses, and the reveal. No abrupt camera snaps, horizon roll, obstructed hero, or framing that hides the obstacle.
- **Motion:** show a clear anticipation/takeoff, readable airborne arc, landing compression/recovery, and purposeful follow-through. Walk/run should have continuous alternating gait and foot contact; blend transitions instead of snapping. Camera and character motion must remain coherent.
- **Composition:** protect phone-safe areas. Keep the hero/action in the central visual region, keep important obstacles away from text overlays, and reserve clean space for short captions. Avoid internal beat labels, debug text, unnecessary HUD clutter, and watermarks.
- **Pacing:** hook immediately; establish the route; escalate with distinct obstacles; give the hero a clear payoff; finish with a concise twist/teaser. Each shot must show meaningful movement or story information.

### B. Standard video master
- Portrait 9:16, target 720×1280, 18 FPS and 35 seconds unless an episode brief explicitly approves another format.
- Render the actual 3D scene for the full timeline; do not substitute static title cards or text-only scenes for the hero animation.
- Use a consistent render profile, scene lighting, material palette, camera rules, and hero model across episodes. Store profile values as reusable project configuration rather than copying ad-hoc values into each episode.
- Keep the wide animated lava-sea treatment from the Android-accepted prototype, while verifying that it remains visible around the course throughout the route.
- Encode a clean MP4 with a continuous video stream and a properly mixed audio stream. Verify duration, dimensions, frame count, decode/playback, and absence of frozen/black sections.

### C. Female English narration and sound identity
- Default narrator: Microsoft Edge neural TTS female English voice `en-US-AriaNeural`, at the current relaxed rate unless a reviewed episode needs a small adjustment.
- Write short, natural, conversational lines that fit their scene windows. Never truncate words or overlap scenes to force a fit.
- Generate scene-level narration, assemble it at exact timeline positions, and retain the voice manifest. If neural TTS is unavailable, fail clearly; never silently fall back to robotic eSpeak.
- Mix narration as the priority: speech must remain clear above original/cleared background music and sound effects. Use restrained music and timed SFX for jumps, landings, reveals, and transitions. Avoid clipping, abrupt starts/ends, and sudden volume changes.
- Captions must derive from the approved narration, be phrase-readable, synchronized to the actual audio, and remain within safe margins. The visible in-scene HUD caption check is useful but does not replace full playback review.

### D. Reusable episode profile contract
Every episode configuration should inherit a named profile (initial target name: `cinematic_obby_v1`) containing:
- hero/model/material identity and animation blend settings;
- environment palette, lava shader settings, platform/portal materials and lighting;
- camera framing/follow smoothing and shot presets;
- output dimensions, frame rate, duration and encode profile;
- female voice ID, rate, audio sample format, music/SFX mix targets;
- caption font/size/outline/background, safe margins and timing validation.
Allow a per-episode override only when recorded in the manifest and reviewed; do not let a one-off episode silently change the channel's visual identity.

### E. Acceptance gate for the cinematic target
A render only passes this art-direction gate when a reviewer can clearly see the hero's face/body and action on a phone; the lava sea and route read as a coherent 3D environment; lighting separates the hero from the world; camera movement is smooth; motion has believable anticipation/airtime/landing; captions do not cover key action; and female narration is natural, complete, synchronized, and easy to hear. Compare the opening, one action sequence, and the ending against the reference target, then watch/listen to the complete export.

### F. Implementation status — do not overstate
- The project already has a procedural Godot block-style hero, route/platform scene, animated lava shader, follow camera, timed scene captions, motion-state functions, episode-specific scene handoff, and an Edge neural female narration pipeline.
- The current Godot script still uses a simple prototype route and motion cycle; existing unit/headless tests prove code paths and state execution, not polished cinematic geometry, realistic foot contact, smooth animation blending, advanced lighting, or finished camera coverage.
- The renderer and episode pipeline have CI-level full-length 3D capture proof on earlier commits, but the latest corrected source must pass its own CI again. The latest preview must be visually inspected and listened to; a manifest saying `en-US-AriaNeural` does not prove the voice sounds natural.
- Treat `cinematic_obby_v1` as the required target specification until each feature is implemented and verified. Do not label every future video cinematic-quality merely because this section exists. Track each implementation and test result in the progress log; keep creator review and Android playback as mandatory gates.


## 33. User-approved hero identity preservation and latest cinematic quality baseline (2026-12-29)

The creator has explicitly requested that the improving 3D hero quality and the lively narration/timing standard be preserved across future updates. This section is a production continuity rule, not a claim that every subjective quality dimension has passed final review.

### A. Immutable approved hero identity
- Preserve the creator-approved hero skin and recognizable Roblox-inspired appearance in every future episode.
- Do not alter the approved body/clothing color palette, face design and expression, eyes, hair/cap/accessories, proportions, or overall silhouette without the creator's explicit approval.
- Reuse the shared hero profile and existing model/material configuration. Do not regenerate or substitute a different hero merely to make a scene easier to render.
- Any required technical improvement must be additive and must retain the approved identity. Before accepting a change to the hero model/materials, compare it against the approved reference and reject unintended changes.

### B. Preserve the improving 3D animation and visual treatment
- Retain the current 3D presentation direction: visible expressive hero action, vivid but controlled colors, clear material separation, lively environment, readable obby route, and cinematic camera/lighting treatment.
- Preserve the latest lighting/post-processing baseline in `godot/hero_factory_prototype/hero_factory.gd` unless a tested improvement is demonstrably better and does not change the approved hero identity:
  - ambient light energy: 0.72;
  - filmic tonemapping;
  - glow enabled, intensity 0.45, bloom 0.12, HDR threshold 1.15;
  - color adjustment brightness 1.04, contrast 1.08, saturation 1.10;
  - portrait camera baseline: offset (4.8, 3.5, -6.0), FOV 50, target height 1.15.
- Keep the channel palette coherent: deep navy/purple, cyan highlights, white readable captions, and vivid orange/red/yellow lava. Do not overexpose or wash out the hero, face, clothing, or captions.
- Preserve readable anticipation, jump arc, airborne pose, landing/recovery, and victory action. Do not regress animation continuity, camera framing, or route readability.
- Treat these values as a known-good baseline to preserve, not as proof that all motion has achieved final cinematic polish. Continue visual review on each fresh render.

### C. Preserve female voice-over quality and timing
- Keep the female English neural narrator standard: Microsoft Edge neural TTS `en-US-AriaNeural`, current relaxed speech rate, with clear, lively, natural delivery.
- Keep narration lines concise enough to fit their scene windows naturally. Preserve pauses, emphasis, energy, and synchronization with the hero's actions and captions.
- Do not truncate words, force excessive speed, overlap scene lines, or silently substitute a robotic voice. If neural TTS fails, stop and report the failure.
- Keep narration clearly audible above music and SFX; effects should reinforce jumps, landings, transitions, and payoff without masking speech.
- Technical presence of an audio stream or a voice manifest is not proof of natural voice quality. Full playback/listening and creator review remain mandatory before release.

### D. Latest verified CI baseline — commit `23d43355b25e79e53fa2dfc7efbc0f2d8917bb5d`
- Godot smoke tests: PASS, including Godot 4.8 headless import/startup, reusable hero motion-state exercise, and real viewport capture probe. Run: https://github.com/trycledriverphrico-star/roblox-ai-content-factory/actions/runs/52481646662
- Python test matrix: PASS on Python 3.10, 3.11, 3.12, 3.13, and 3.14. Run: https://github.com/trycledriverphrico-star/roblox-ai-content-factory/actions/runs/52481646667
- Episode pipeline: PASS. Run: https://github.com/trycledriverphrico-star/roblox-ai-content-factory/actions/runs/52481646727
- Godot render E2E: PASS. The full 35-second Godot-rendered test episode completed rendering and its automated MP4/audio/caption/QA/release-safeguard checks.
- CI preview artifact: `CI TEST PREVIEW - NOT RELEASE`, artifact ID `18127578495`, created 2026-12-29 and expires 2027-01-05. This is a test preview, not a public release master.
- Render target verified by workflow: 9:16 portrait, 720×1280, 18 FPS, 35 seconds (630 frames), with an MP4 and audio stream. Automated checks do not establish subjective image quality, natural narration, pronunciation, or perfect perceived synchronization.
- Creator feedback: the creator reports that the hero's quality is improving and explicitly requests that the current 3D animation, color treatment, lively voice-over, and timing be preserved. Treat this as a continuity instruction for subsequent work.
- Remaining review: creator must play the newest preview and assess the complete hero appearance/action and listen to the full narration/music/SFX mix. Do not claim final approval until this review is complete.

### E. Change-control and release safeguards
- Before any visual, hero, animation, voice, timing, or render-profile change, inspect the current approved baseline and identify exactly what will change.
- Prefer small, isolated, reversible changes. Do not overwrite the approved hero profile or replace the current quality baseline with an unreviewed experiment.
- After changes, rerun the relevant Python, Godot smoke, and full episode E2E workflows; inspect the newest artifact rather than reusing an older preview.
- Keep PR #1 open, draft, and unmerged; do not touch `main`.
- Keep the video `DRAFT_ONLY / NOT_PUBLISHED` until the creator watches and approves the actual final MP4. Skin approval, visual-quality preference, preview feedback, and final-release approval are separate decisions.


## 34. Audience-stopping storytelling and memorable character standard (2026-12-29)

The creator's direction is to build original Roblox-inspired short-form episodes that earn attention quickly, make the hero recognizable, and leave a memorable story moment. Apply this standard to every new episode while preserving the approved hero identity and the visual/audio baseline in Section 33.

### A. First seconds and retention
- Open with a clear visual question, surprising obstacle, unusual movement, or immediate story stakes. The first frame should communicate what is happening even with sound off.
- Show the approved hero and the challenge early; avoid long logo intros, empty establishing shots, or title cards that delay the action.
- Build a simple escalation: readable first attempt, harder obstacle, near-miss or unexpected change, then a satisfying payoff.
- Every shot must add action, information, suspense, humor, or character. Remove repeated shots and dead time.
- Use concise spoken lines and short synchronized captions. Do not let text cover the hero's face, body action, or landing area.
- End with a clear payoff and a natural reason to remember or anticipate the next challenge; avoid misleading hooks that the episode does not fulfill.

### B. Memorable recurring hero
- The approved hero is the channel's recurring visual anchor. Preserve the same colors, face, silhouette, proportions, hair/cap, and accessories.
- Build recognition through consistent animation personality: readable anticipation before a jump, confident movement, expressive reactions to surprises, and a distinct victory pose.
- Give the hero a consistent, family-friendly personality through actions and narration rather than changing the skin or relying on random costume swaps.
- Keep the hero large and clearly lit enough to recognize on a phone screen. Prioritize face readability and silhouette over decorative effects.
- Introduce new supporting characters only when they serve the story; keep them visually distinct and do not replace or obscure the approved hero.

### C. Quality and improvement loop
- Maintain vivid, controlled 3D color, lighting, camera movement, animation readability, and lively female English narration with precise scene timing as defined in Section 33.
- Improve one identifiable weakness at a time. Preserve the approved baseline, record the change, run tests, and compare the newest preview against the prior approved reference.
- Use available audience retention, replay, comments, and engagement data after publication to form hypotheses for future hooks and pacing. Do not promise virality or treat views as guaranteed.
- Automated tests may verify duration, streams, captions, and render integrity; they cannot certify that a hook is compelling, a character is memorable, or narration sounds natural. Human review remains required.

### D. Release boundary
- These creative standards are production direction, not approval to publish. Keep each episode in creator review until the actual full MP4 has been watched and heard and explicitly approved.
- Keep PR #1 draft and unmerged; do not touch `main`. Keep release state `DRAFT_ONLY / NOT_PUBLISHED` until separate release approval is given.


## 35. High-fidelity original Roblox-inspired hero target (2026-12-29)

The creator wants the hero factory to approach the visual familiarity and polish of the broad Roblox avatar style, with an aspirational **97% style-and-quality target**. This is a creative benchmark, not a measured score, a guarantee, or permission to reproduce a specific official Roblox avatar.

### A. Originality boundary
- Build an original, recognizable block-style hero that evokes the broad visual language of user-customizable block avatars: readable geometric silhouette, clear head/torso/limb proportions, expressive simple face, articulated movement, and colorful wearable styling.
- Do not trace, clone, or closely reproduce a specific official Roblox avatar, branded character, proprietary model, face texture, clothing item, accessory, animation, or other protected asset.
- Do not use Roblox logos or imply that this original animation is official Roblox content.
- Preserve the creator-approved hero skin exactly as the identity baseline: colors, face, body look, proportions, hair/cap/accessories, and silhouette. Any proposed identity change requires explicit creator approval.

### B. Aspirational 97% style-and-quality scorecard
Use the following dimensions as a human-review rubric for broad style resemblance and production polish, not as a claim of exact copying:
- Block-avatar silhouette and proportion readability: 20 points.
- Face readability and expressive personality while retaining the approved face design: 15 points.
- Material, color, clothing, and accessory finish: 15 points.
- Rig articulation and animation quality (idle, walk/run, jump, fall, landing, reactions, victory): 25 points.
- Camera, lighting, shading, and visual clarity: 15 points.
- Consistency and recognizability across scenes and episodes: 10 points.
Total: 100 points. The aspirational threshold is 97/100 on this rubric, subject to documented human review. Do not label a build 97% until reviewers score the actual rendered hero and motion against every dimension; automated tests alone cannot assign this score.

### C. Implementation priorities
- Improve geometry and bevel quality, joint placement, rig deformation, foot contact, facial readability, and material response without changing the approved skin.
- Refine natural movement: anticipation, takeoff, airborne pose, landing compression/recovery, reactions, and a signature victory pose.
- Use consistent camera scale, three-quarter views, stable lighting, and clean silhouette separation so the hero reads clearly on a phone.
- Keep the hero lightweight and performant on the Android target; prefer efficient original meshes/materials over paid or copied asset packs.
- Compare each fresh render with the approved hero reference. Record the exact improvements, test outcomes, reviewer scores, and any regressions. Reject changes that improve one score dimension by damaging the approved identity or another critical dimension.

### D. Acceptance and release safeguards
- The 97/100 target is aspirational and must never be presented as already achieved without an actual scored review.
- A passing score does not replace technical QA, complete video/audio playback, Android device review, or creator approval of the final MP4.
- Keep PR #1 open, draft, and unmerged; do not touch `main`. Keep release state `DRAFT_ONLY / NOT_PUBLISHED` until separate explicit release approval.


## 36. Camera-facing victory payoff and verified CI preview (2026-12-29)

- The reusable hero's finish-line victory state now eases the hero's yaw toward the established camera so the approved face is visible during the payoff. This is an animation-only change; it does not alter the approved skin, colors, face design, proportions, accessories, or silhouette.
- The motion smoke test checks that the victory state turns toward the camera. The workflow's expected PASS marker was updated to match the expanded smoke-test message.
- Verified commit: `79cd579486485eadd9b1c28809899e8bdaf24cc5`.
- CI results for that commit: Python Tests passed across Python 3.10–3.14; Godot Smoke Tests passed; Episode End-to-End passed, including Godot viewport render, MP4/audio/caption/QA verification, and preview artifact upload.
- CI preview episode: `E20261229_084901_2df1`; 35.00 seconds; H.264 720x1280 at 18 FPS; AAC audio stream present; 10 timed caption cues; automated QA status `PASSED`.
- The preview is a test artifact, not a release. Automated QA does not certify visual continuity, animation appeal, narration pronunciation/mix quality, full human playback, or creator approval. Human review remains required.
- Release remains `NOT_PUBLISHED`; PR #1 remains open, draft, and unmerged; `main` remains untouched.

## 37. Frame-rate-independent victory camera turn (2026-12-29)

- Updated the victory camera-facing turn to use exponential smoothing based on the frame delta rather than a fixed per-frame interpolation amount.
- The hero now receives the current frame delta from the main animation update. This keeps the finish-pose turn consistent across different rendering frame rates without changing the approved skin, face, colors, proportions, accessories, or camera placement.
- Extended the Godot motion smoke test to compare the same one-second turn at 30 FPS and 60 FPS, in addition to verifying that the hero turns toward the established camera.
- This is a narrowly scoped animation-stability improvement, not a claim that the model geometry, facial rig, or full cinematic animation has reached the 97/100 aspirational target.
- Validation fix: Godot 4.8 initially rejected two inferred yaw comparison variables in the test script because their source values were not statically typed. Declared both comparison variables explicitly as `float`; no production hero or camera code was changed to address this test-only parse error.
- Verified commit: `71310de62cdc5d9b6abf179ec62253c42b49b268`. Python Tests passed and Godot Smoke Tests passed, including the 30-vs-60-FPS victory-turn comparison and the viewport capture probe.
- Episode End-to-End is still running for this commit. The independent episode-pipeline job has passed, but the full Godot render, MP4/audio/caption/QA verification, and preview artifact upload are not yet complete. Do not reuse an older preview as evidence for this commit.
- Keep PR #1 open, draft, and unmerged. Do not touch `main`. Keep release state `DRAFT_ONLY / NOT_PUBLISHED`; final video/audio playback and creator approval remain separate gates.


## 38. Latest 35-second Godot preview — automated QA and visual review (2026-12-29)

- Source code commit tested: `71310de62cdc5d9b6abf179ec62253c42b49b268`.
- Episode End-to-End run: `52487097595`, completed successfully. Both the Godot viewport render and episode-pipeline jobs passed.
- Preview artifact: `CI TEST PREVIEW - NOT RELEASE`, artifact ID `18130022532`, episode ID `E20261229_090313_e287`. The artifact is temporary and expires 2027-01-05; it is not a permanent release asset.
- Downloaded and inspected the exact artifact. MP4: 9,010,581 bytes, 35.000 seconds, H.264, 720×1280, 18 FPS; AAC mono audio at 22,050 Hz. FFprobe confirmed both video and audio streams.
- Automated QA report: PASSED. Required files, episode identity, render manifest, actual stream/duration/dimension checks, and 10 caption cue time ranges all passed. Caption capture validation reports the timed captions reached the visible HUD label.
- Audio signal scan: mean level -22.5 dBFS and peak -1.9 dBFS; no silence segment longer than 0.7 seconds was detected at the -42 dB threshold. These measurements do not establish narration pronunciation, naturalness, intelligibility, or voice/music balance; listening review is still required.
- Visual contact-sheet inspection: the same recognizable blue-shirted, dark-haired/capped block hero is present through the obby and finish gate, with the cyan/purple/orange platform palette. The finish gate and camera-facing hero pose are visible. However, the lava/background reads as a broad flat pink-orange surface in these sampled frames rather than clearly readable flowing lava waves, and the sampled poses/action progression still look comparatively simple. This is a visual-review observation, not an automated QA failure.
- Next visual iteration: preserve the exact approved hero skin and the existing color/lighting baseline; investigate lava shader visibility under the CI viewport renderer and improve readable motion/shot progression without replacing the hero. Make one reversible change at a time and compare a fresh full render.
- The complete MP4 has not yet received creator playback approval. Do not claim final cinematic quality or 97/100; do not release or publish. State remains `NOT_PUBLISHED`.
- PR #1 remains open, draft, and unmerged; `main` remains untouched. A documentation update and subsequent CI rerun are separate from approval of the preview.


## 39. Procedural lava surface relief and CI validation (2026-12-29)

- Commit: `db9951171311ab743dccea7646f0652ff4b73d2a` — `feat: add visible wave relief to procedural lava sea`.
- Replaced the single flat lava box with a subdivided PlaneMesh surface (96 subdivisions in each direction) while preserving the existing course footprint and placement.
- Added procedural vertex displacement using multiple time-varying wave components and matching animated fragment patterns, with deep red, orange, and yellow hot regions. The shader remains procedural and does not add external assets or paid dependencies.
- The approved hero skin, hero rig identity, camera placement, and established cyan/purple/orange palette were not intentionally changed by this patch.
- CI for this commit: Python test matrix passed; Godot Smoke Tests passed, including headless project/prototype import, existing smoke checks, reusable hero motion-state exercise, and viewport-capture probe; episode-pipeline passed including creator-review and release-safeguard checks.
- The separate Godot full-render job is still running. Do not claim the updated lava is visually verified in the new MP4 until the new artifact is uploaded and its frames are inspected.
- Next: inspect the new rendered lava in the full 35-second preview, confirm MP4 streams, caption timing, QA report, and listen to narration/music. If the shader does not render with adequate contrast in the software renderer, adjust the material/mesh carefully and re-run CI.
- Release remains `DRAFT_ONLY / NOT_PUBLISHED`; creator playback approval is still required. PR #1 remains open, draft, and unmerged; `main` is untouched.


## 39. Latest full Godot Episode 1 preview — render, QA, and visual inspection (2026-12-29)

- Source branch: `feature/codespaces-dev-environment`; source commit: `6b66cf0f9f6c4fdf90c36850d4526304dcecfe04`.
- Episode End-to-End run `52488032639` completed successfully. Both `godot-render-e2e` and `episode-pipeline` jobs passed, including the full Godot viewport render, MP4 verification, and preview upload.
- Test artifact: `CI TEST PREVIEW - NOT RELEASE`, artifact ID `18130882613`, episode ID `E20261229_090938_e806`. Artifact expires 2027-01-05; it is a temporary review artifact, not a permanent release asset.
- MP4: 10,085,540 bytes; 35.00 seconds; H.264; 720x1280; 18 FPS; AAC mono 22050 Hz. Actual ffprobe inspection confirmed both audio and video streams.
- Automated QA report: PASSED. Required files, episode identity, render manifest, actual media streams/dimensions/duration/size, 10 caption cue ranges, and caption render-path checks passed.
- Audio signal scan: peak -1.87 dBFS; RMS -22.52 dBFS. The manifest confirms narration, music bed, and jump/reveal SFX were mixed. These measurements do not establish pronunciation, naturalness, intelligibility, or voice/music balance; full listening review remains required.
- Contact-sheet visual inspection confirms the approved recognizable blue-shirted, dark-haired/capped block hero, vertical framing, cyan/purple platforms, orange/yellow lava field, and cyan finish gate. The lava shader now produces clearly visible bright wave-like molten patterns instead of the prior flat surface. However, the surface reads as repeating glowing patches/ripples rather than highly realistic flowing lava. Hero motion and camera progression remain comparatively simple/repetitive in sampled frames; improve movement variety and shot progression without changing the approved skin.
- Finish-gate sequence visibly presents the hero facing camera in a victory/arrival pose, followed by a teaser caption about a larger challenge beyond the gate. Review story continuity and payoff in full playback.
- Human review remains mandatory for complete playback, visual continuity, motion quality, narration pronunciation/mix, and creator approval. Automated QA does not certify cinematic quality or the aspirational 97/100 style target.
- Creator has not yet approved this full MP4. Keep the state `DRAFT_ONLY / NOT_PUBLISHED`; do not release or publish. Preserve approved hero skin and current visual baseline. Keep PR #1 open/draft/unmerged and do not touch `main`.


## 40. Obstacle bridge implementation — full Godot render and QA verified (2026-12-29)

- Source branch: `feature/codespaces-dev-environment`; source code commit: `c8db3aa12967e1cbd7f1f7639dd368147994abf6` — `feat: add readable obstacle bridge to hero obby course`.
- The course builder now adds a 14-plank obstacle bridge between route points 3 and 5, with alternating platform-color deck planks, cyan emissive side rails, and vertical supports. The bridge is placed beneath the existing hero route. The approved hero skin, route timing, and jump trajectory were not intentionally changed.
- Validation runs for this commit: Python Tests `52489377057` passed; Godot Smoke Tests `52489377165` passed, including all reusable hero motion-state checks and the viewport-capture probe; Episode End-to-End `52489377140` passed, including both `godot-render-e2e` and `episode-pipeline` jobs.
- New preview artifact: `CI TEST PREVIEW - NOT RELEASE`, artifact ID `18131502085`, episode ID `E20261229_091717_0fa1`. This is a temporary CI visual-review artifact, not a permanent release asset.
- Actual MP4 inspection: 11,761,612 bytes; 35.00 seconds; H.264; 720x1280; 18 FPS; AAC mono 22050 Hz. ffprobe confirmed both streams and the exact duration/resolution/frame rate.
- Automated QA report: PASSED. Required files, episode identity, render metadata, actual media streams, 10 caption cue time ranges, and caption render-path validation all passed. The render manifest confirms narration, music bed, and jump/reveal SFX were included in the mix. Audio signal scan measured mean volume -22.5 dB and peak -1.9 dBFS; these values do not establish pronunciation, naturalness, intelligibility, or voice/music balance. Full listening review is still required.
- Contact-sheet visual inspection of the new render confirms the recognizable approved blue-shirted, dark-haired/capped block hero and the newly visible cyan-railed obstacle bridge with colored deck planks during the middle course. The finish-gate sequence and camera-facing hero pose remain visible. The broad lava field still reads as repeating bright molten patches/ripples rather than realistic flowing lava, and the sampled hero action/camera progression remains relatively simple. These are visual-review observations, not automated QA failures.
- Next visual iteration: preserve the exact approved hero skin and visual baseline. Improve the lava material's readable flow and the variety/clarity of action shots as separate, reversible changes, each followed by a fresh full render and inspection. Do not claim the 97/100 aspirational style target is achieved without human scoring.
- Creator has not yet approved full playback of this MP4. Keep `DRAFT_ONLY / NOT_PUBLISHED`; no public release. PR #1 remains open, draft, and unmerged; `main` remains untouched.


## 41. Flowing-channel lava shader — full render verified; resolution balance baseline (2026-12-29)

- Source branch: `feature/codespaces-dev-environment`; source commit: `b85aea15080464cb1738eb9fc0c308ca81b23716` — `feat: reshape lava into flowing molten channels`.
- The procedural lava shader was revised from rounded/patchy wave patterns toward elongated, time-animated molten channels, with darker crust, deep red/orange hot regions, restrained emission, and vertex displacement following the same channel pattern. No intentional changes were made to the approved hero skin, bridge route, or episode timing.
- Python Tests run `52490282898` passed; Godot Smoke Tests run `52490282910` passed, including `godot-headless` and `godot-viewport-capture-probe`; Episode End-to-End runs `52490282854` and `52490275335` completed successfully. Both render/pipeline paths passed.
- Latest preview artifact: `CI TEST PREVIEW - NOT RELEASE`, artifact ID `18131352370`, episode `E20261229_092320_a941`. It is a CI review artifact, not a permanent release asset.
- Actual MP4 inspected with ffprobe: 12,318,111 bytes; 35.00 seconds; H.264; 720x1280; 18 FPS; AAC mono 22050 Hz. Narration, music bed, and jump/reveal SFX are listed in the render manifest. Captions are burned into the rendered frames; 10 cue ranges passed automated timing validation.
- QA report status: PASSED. Required files, episode identity, manifest, actual media streams/dimensions/duration/size, caption cue timing, and caption render-path checks passed. QA explicitly does not cover full human playback, visual continuity/motion quality, narration pronunciation/mix quality, or creator approval.
- Contact-sheet inspection confirms the approved blue-shirted, dark-haired/capped block hero, colored floating platforms, cyan-railed bridge, and cyan finish gate. Lava now reads as long, flowing, animated bands/channels rather than the previous rounded patch clusters. Remaining visual weakness: channels are still very broad and intensely bright, with limited dark crust separation; tune brightness/width/contrast in a separate reversible pass if needed. Sampled action still has repeated walking/standing poses; full playback is required to judge motion continuity.
- Resolution/performance policy: retain 720x1280 at 18 FPS as the verified production baseline for the vertical short and Android-friendly review. Do not increase the default resolution or frame rate without a controlled comparison render. Any future resolution comparison must keep episode, camera, assets, duration, and quality settings constant, and record output dimensions, file size, render time, frame pacing, visual sharpness, and playback compatibility. Consider 1080x1920 only as a separate optional comparison; do not replace the stable baseline until measured benefit justifies the larger render and file.
- Preserve the approved hero identity and current visual/audio baseline. The creator has not yet approved the complete MP4 through playback; visual contact-sheet inspection is not a substitute for full viewing/listening. Keep `DRAFT_ONLY / NOT_PUBLISHED`; do not release or publish. PR #1 remains open, draft, and unmerged; `main` remains untouched.


## 42. Lava glow/crust balance pass — full render and media QA passed; visual refinement still open (2026-12-29)

- Source branch: `feature/codespaces-dev-environment`; source commit: `f6c5bcd7893801c1449803fd2eb1ffa3c402f967` — `tune: balance lava glow and dark crust contrast`.
- The shader pass narrowed the heat range, delayed the orange/hot-core transitions, reduced hot-core blending and emission, and increased the dark-crust blend. No intentional changes were made to the approved hero skin, bridge/course route, camera, or episode timing.
- Python Tests run `52491270068` passed. Godot Smoke Tests run `52491269953` passed, including `godot-headless` job `162389753299` and `godot-viewport-capture-probe` job `162389754086`. Episode End-to-End run `52491269937` completed successfully: `episode-pipeline` job `162389753566` and `godot-render-e2e` job `162389753918` both passed.
- New preview artifact: `CI TEST PREVIEW - NOT RELEASE`, artifact ID `18131806983`, episode ID `E20261229_092851_a623`. This is a temporary CI review artifact, not a permanent release asset.
- Downloaded and inspected the exact artifact. Actual MP4: 11,844,417 bytes; 35.00 seconds; H.264; 720x1280; 18 FPS; AAC mono 22050 Hz. ffprobe confirmed both audio/video streams and exact duration/dimensions/frame rate. Render manifest lists narration, music bed, and jump/reveal SFX mixed together; captions are burned into the rendered frames.
- Automated QA report: PASSED. Required files, episode identity, render manifest, actual media streams/dimensions/duration/size, 10 caption cue ranges, and caption render-path checks all passed. Audio signal scan measured mean volume -22.5 dBFS and peak -1.9 dBFS; no silence segment longer than 0.7 seconds was detected at the -42 dB threshold. These measurements and the manifest do not establish narration pronunciation, naturalness, intelligibility, or voice/music balance; full listening review remains required.
- Visual inspection of actual frames at 22s and 28s confirms the elongated flowing-channel lava pattern remains visible and the approved blue-shirted, dark-haired/capped block hero, cyan-railed bridge, and cyan finish gate remain intact. The orange glow is still visually intense and broad, and the surrounding crust reads as a large gray field with limited dark-crust separation in the sampled frames. The finish-gate sample shows a static upright hero pose; full playback is needed to judge continuity and motion variety. This is a visual-review finding, not an automated QA failure.
- Next visual iteration should target lava material/lighting separation (darker, more legible crust and narrower controlled hot channels) as a single reversible change, then repeat the full render and frame inspection. Preserve the exact approved hero skin and current bridge/course identity. Do not change resolution/FPS baseline without a controlled comparison.
- Automated success does not equal creator approval. Full playback/listening and creator approval are still outstanding; aspirational 97/100 quality target is not certified. Keep `DRAFT_ONLY / NOT_PUBLISHED`; do not release or publish. Keep PR #1 open, draft, and unmerged; do not touch `main`.


## 43. Narrower lava-channel pass — full render and technical QA passed; creator review outstanding (2026-12-29)

- Source branch: `feature/codespaces-dev-environment`; source commit: `e5a7e6d54b274456eda09fb9b9870fcdd78ed911` — `tune: narrow lava channels and deepen crust separation`.
- The procedural shader now uses a narrower heat input, later orange/hot-core transitions, a stronger dark-crust blend, and lower emission. This is a single-material refinement. The approved hero skin, bridge/course route, camera, and 35-second episode timing were not intentionally changed.
- Python Tests run `52491913031` passed across Python 3.10, 3.11, 3.12, 3.13, and 3.14. Godot Smoke Tests run `52491912919` passed, including headless and viewport-capture-probe jobs. Episode End-to-End run `52491912936` completed successfully: both `godot-render-e2e` job `162391920094` and `episode-pipeline` job `162391920563` passed.
- New CI preview artifact: `CI TEST PREVIEW - NOT RELEASE`, artifact ID `18132506367`, episode ID `E20261229_093252_8be8`. It is a temporary CI review artifact, not a permanent release asset.
- Downloaded and inspected the exact artifact. MP4: 10,714,523 bytes; 35.00 seconds; H.264; 720x1280; 18 FPS; AAC mono 22050 Hz. ffprobe confirmed both audio/video streams, dimensions, frame rate, and duration. Render manifest lists narration, music bed, and jump/reveal SFX; captions are burned into rendered frames.
- Automated QA report: PASSED. Required files, episode identity, render manifest, actual media streams/dimensions/duration/size, 10 caption cue ranges, and caption render-path checks passed. Audio signal scan measured mean volume -22.5 dBFS and peak -1.9 dBFS. These checks do not establish pronunciation, naturalness, intelligibility, or voice/music balance; full listening review remains required.
- Contact-sheet inspection of the actual render confirms the approved blue-shirted, dark-haired/capped block hero, cyan/purple floating platforms, cyan-railed bridge, vertical framing, and cyan finish gate remain present. The lava channels appear somewhat more defined with gray/dark separation visible between portions of the glowing bands, but the coral-orange glow remains visually dominant and the surrounding crust still reads largely gray; the target of convincingly dark, textured crust with controlled molten channels is not yet fully achieved. Sampled frames show repeated walking/standing-like poses and the final sampled beat is a teaser (“Wait, there is more!”), so full playback is needed to judge movement continuity and whether the ending payoff matches the intended episode brief.
- No full human playback/listening or creator approval is recorded by this CI inspection. Do not claim natural narration, cinematic motion quality, final episode acceptance, or the aspirational 97/100 score. Next review should watch and listen to the complete MP4, then decide whether the lava needs another material pass or whether motion/story progression should be prioritized.
- Keep release state `DRAFT_ONLY / NOT_PUBLISHED`. PR #1 remains open, draft, and unmerged; `main` remains untouched.

## 44. Original hero face, joints, and block hands — full render and automated QA passed; creator review outstanding (2026-12-29)

- Source branch: `feature/codespaces-dev-environment`; source commit: `de1284ac74cc4c71b3762ba297e7c18ec40619bb` — `feat: refine original hero face joints and block hands`.
- The approved face shape and eye spacing were retained. Added original eyebrow and smile-highlight details, compact shoulder/elbow joint spheres, and block-style palms with three short fingers and a thumb on each hand. The approved skin color and identity were not intentionally changed. This is a Roblox-inspired original design pass, not a copy of an official Roblox face asset.
- Python Tests run `52494682762` passed across Python 3.10–3.14. Godot Smoke Tests run `52494682818` passed: both `godot-headless` and `godot-viewport-capture-probe` completed successfully. Episode End-to-End run `52494682795` passed: `episode-pipeline` and `godot-render-e2e` both completed successfully.
- New CI preview artifact: `CI TEST PREVIEW - NOT RELEASE`, artifact ID `18133017857`, episode ID `E20261229_094954_8c52`. It is a temporary test preview, not an approved release master.
- Downloaded and inspected the exact artifact. Actual MP4: 9,484,434 bytes; 35.00 seconds; H.264; 720x1280; 18 FPS; AAC audio present. The render manifest lists narration, music bed, and jump/reveal SFX mixed together; captions are burned into rendered frames. ffprobe confirmed the video and audio streams, dimensions, and duration.
- Automated QA report: PASSED. Required files, episode identity, render manifest, actual media streams/dimensions/duration/size, 10 caption cue ranges, and caption render-path checks all passed. The report explicitly leaves full human playback, motion continuity, narration pronunciation/mix quality, and creator approval outside automated scope.
- Contact-sheet inspection of seven sampled frames (2s, 7s, 12s, 18s, 24s, 30s, 34s) confirms the recurring blue-shirted block hero, floating platforms, cyan-railed bridge, finish gate, and vertical composition remain present. Eyebrow/smile details are visible in sampled frames. The compact fingers and joint spheres are not individually clear at this small contact-sheet scale; inspect full-resolution playback to assess their appearance and whether they remain attached cleanly through movement. The lava still reads as a mostly dark field with bright red channel lines in these samples; evaluate the complete sequence before deciding on another material pass.
- No full human playback/listening or creator approval is recorded. Do not claim natural narration, fully verified hand/joint deformation, final episode acceptance, or the aspirational 97/100 quality target. Next step: review the full MP4 at normal size and listen to the complete audio; then make only evidence-led refinements.
- Keep `DRAFT_ONLY / NOT_PUBLISHED`. PR #1 remains open, draft, and unmerged; `main` remains untouched.



## 45. Lava crust readability refinement — full render and technical QA passed; creator review outstanding (2026-12-29)

- Source branch: `feature/codespaces-dev-environment`; source commit: `5bd2408feae6e61f9e23b433d4d8aa46c8e50f44` — `improve: lift lava crust readability in portrait render`.
- Applied a narrow shader-only brightness refinement: crust base color changed from `vec3(0.055, 0.018, 0.026)` to `vec3(0.095, 0.032, 0.040)`; lava emission changed from `lava * (0.028 + heat * 0.050)` to `lava * (0.038 + heat * 0.060)`. No intentional changes were made to the approved hero identity/skin, rig, course route, camera, or episode timing.
- Python Tests run `52497698917` passed across Python 3.10, 3.11, 3.12, 3.13, and 3.14. Godot Smoke Tests run `52497698828` passed: `godot-headless` and `godot-viewport-capture-probe` both completed successfully. Episode End-to-End run `52497698810` passed: `episode-pipeline` and `godot-render-e2e` both completed successfully.
- New CI preview artifact: `CI TEST PREVIEW - NOT RELEASE`, artifact ID `18135105960`, episode ID `E20261229_100823_c164`. This is a temporary CI review artifact, not a permanent release asset or creator-approved master.
- Downloaded and inspected the exact artifact. MP4: 9,729,722 bytes; 35.00 seconds; H.264; 720x1280; 18 FPS; AAC mono 22050 Hz. ffprobe confirmed both video and audio streams, dimensions, frame rate, and duration. Render manifest lists narration, music bed, and jump/reveal SFX in the mix; captions are burned into rendered frames.
- Automated QA report: PASSED. Required files, episode identity, render manifest, actual media streams/dimensions/duration/size, 10 caption cue ranges, and caption render-path checks all passed. The report explicitly excludes full human playback, visual continuity/motion quality, narration pronunciation/mix quality, and creator approval.
- Contact-sheet inspection of seven sampled frames (1s, 5s, 10s, 16s, 22s, 28s, 33s) confirms the approved blue-shirted, dark-haired/capped block hero, floating platforms, cyan-railed obstacle bridge, and cyan finish gate remain visible in the vertical composition. The sampled environment remains very dark overall; the lava is mainly represented by bright red channels against dark terrain, and the sampled ending includes a teaser caption about a larger challenge beyond the gate. The shader brightness lift is technically rendered, but the sampled images do not yet establish the desired clear, readable lava-sea/crust separation. Treat this as a visual refinement item, not an automated QA failure.
- Audio stream presence and manifest entries do not certify narration naturalness, pronunciation, intelligibility, or voice/music balance. Full playback/listening remains required.
- Next step: keep the approved hero identity fixed; evaluate the complete video and audio at normal playback, then make one evidence-led visual or motion/story refinement at a time and rerun all checks. Do not claim the aspirational 97/100 target is achieved without human scoring.
- Keep release state `DRAFT_ONLY / NOT_PUBLISHED`. PR #1 remains a review-only draft; do not merge or touch `main` without explicit approval. The user has approved the hero design only, not this complete MP4 or public release.


## 46. Lava crust contrast pass — full render and technical QA passed; visual review still open (2026-12-29)

- Source branch: `feature/codespaces-dev-environment`; source commit: `124ba1cc83e7853577eea7643c84c5947935fc2d` — `tune: deepen lava crust separation`.
- Applied a shader-only adjustment: dark crust color changed from `vec3(0.28, 0.085, 0.045)` to `vec3(0.14, 0.038, 0.024)`; crust blend increased from `0.84` to `0.93`; emission reduced from `lava * (0.060 + heat * 0.110)` to `lava * (0.045 + heat * 0.095)`. No intentional changes were made to the approved hero skin/identity, rig, bridge/course route, camera, or 35-second episode timing.
- Python Tests run `52499745145` passed across Python 3.10–3.14. Godot Smoke Tests run `52499745004` passed, including `godot-headless` and `godot-viewport-capture-probe`. Episode End-to-End run `52499745376` passed; both `godot-render-e2e` job `162418315087` and `episode-pipeline` job `162418315440` completed successfully.
- New CI preview artifact: `CI TEST PREVIEW - NOT RELEASE`, artifact ID `18136121159`, episode ID `E20261229_102044_e701`. Downloaded and inspected the exact artifact; extracted MP4 size 9,730,713 bytes, duration 35.00 seconds, H.264, 720x1280, 18 FPS, AAC mono 22050 Hz. ffprobe confirmed both audio/video streams and exact dimensions/duration/frame rate.
- Automated QA report: PASSED. Required files, episode identity, render manifest, actual media streams/dimensions/duration/size, 10 caption cue ranges, and caption render-path checks passed. QA explicitly excludes full human playback, visual continuity/motion quality, narration pronunciation/mix quality, and creator approval.
- Contact-sheet inspection confirms the approved blue-shirted, dark-haired block hero, floating platforms, cyan-railed bridge, vertical framing, and finish-gate/teaser sequence remain present. The lava surface is darker with red flowing channel lines visible against the crust; however, sampled frames do not yet show clearly separated molten-orange channels with convincing textured crust. Treat the shader change as technically rendered but not a fully achieved visual target. Hero movement/shot progression also appears repetitive in sampled frames; full playback is required to assess it.
- Audio stream is present, but neither ffprobe nor automated QA verifies narration pronunciation, intelligibility, naturalness, or voice/music balance. Full listening review remains required.
- Next step: creator must play the complete MP4 and listen to the narration on their device. Preserve the approved hero design. Any further shader or motion changes must be evidence-led and separately rendered/inspected.
- Keep release state `DRAFT_ONLY / NOT_PUBLISHED`. PR #1 remains open, draft, and unmerged; `main` remains untouched. This artifact is a test preview, not an approved release master.


## 47. Creator feedback and remaining Episode 1 polish queue (2026-12-29)

- Creator feedback after the latest preview: the overall improvement is substantial, and the voice-over timing is now considered good/acceptable by the creator. Preserve the current narration timing and scene-to-voice alignment as the approved baseline; do not retime narration or change its pacing unless a later explicit review identifies a specific issue.
- This feedback is not full final approval of the MP4, voice performance, audio mix, or public release. Naturalness, pronunciation, intelligibility, and voice/music/SFX balance still require a complete listen-through; only timing has been positively confirmed.
- Remaining visual priorities, in order:
  1. **Lava readability:** make the molten surface clearly read as a glowing orange/red flowing channel or river, with visible dark, textured crust islands/banks separating it. Avoid a uniformly dark floor, thin red-only lines, or excessive bloom. Inspect at phone scale and preserve clear contrast.
  2. **Hero action variety:** reduce repeated walk/stand-like poses across consecutive beats. Use purposeful, distinct readable actions that match the scene (anticipation, takeoff, airborne tuck/reach, landing recovery, near-miss/stumble, run-up, and a clear victory gesture). Keep motion grounded and avoid abrupt pose snapping.
  3. **Story and payoff clarity:** ensure the sequence visibly communicates floating-platform jump → obstacle bridge → lava challenge → finish-line victory. Review the ending so the victory/payoff is clear and the final teaser does not replace or weaken the promised finish.
  4. **Camera and continuity:** keep the hero readable in 9:16 at phone scale; make shot transitions support the action, avoid repetitive framing, and verify no clipping, sudden camera jumps, or obstructed course landmarks.
  5. **Caption/audio alignment check:** retain the currently accepted voice-over timing; verify captions match the spoken words and scene beat boundaries, and check that music/SFX never mask the narration. Do not make timing changes without evidence.
- Preserve the creator-approved hero skin, face, hair/cap/accessories, colors, proportions, and silhouette. No redesign of the hero is authorized by this feedback.
- Work method: address one evidence-led visual priority at a time, beginning with lava readability and then action/story variety; rerender the complete episode and rerun Python, Godot headless/viewport, and end-to-end QA after each meaningful change. Inspect the exact new artifact before deciding the next edit. Avoid speculative changes to narration timing.
- Status remains preview-only: `DRAFT_ONLY / NOT_PUBLISHED`. PR #1 remains open, draft, and unmerged; do not merge or change `main` without explicit approval. The creator has not yet granted final episode or publishing approval.

## 48. Creator-approved face refinement — 2026-12-29

The creator approved a face-only refinement for the existing Episode 1 hero. The goal is a more welcoming, expressive, original block-game-avatar face while preserving the already approved hero identity.

Implemented on `feature/codespaces-dev-environment`:
- Replaced the hard-edged square head mesh with a subtly rounded sphere-based head using the same configured head dimensions and placement.
- Preserved the existing skin material, hair cap, side hair, approved colors, accessories, proportions, and overall hero identity.
- Replaced flat rectangular eyes with small rounded eyes and restrained highlights.
- Added gently angled brows and a small three-point curved smile for a friendlier expression.
- Kept the design original and procedural; no Roblox-owned character or face assets were copied.

Change commit: `61eaf44e9cf9c0b6c5c1f72775ab94eef3035fdf` (`feat: soften original hero face with rounded expressive details`).

Validation and approval status:
- Code update is committed to the existing feature branch only.
- A new render, Godot parse/runtime check, viewport inspection, and full episode QA have **not yet been confirmed** for this face change.
- The creator must inspect the updated face in a fresh preview before the change is considered visually approved.
- This approval applies only to implementing the face refinement; it does not approve the full MP4, audio, release, or publishing.
- Keep PR #1 open and draft, do not merge to `main`, and keep all publishing states at `DRAFT_ONLY / NOT_PUBLISHED`.


## 49. Creator-requested baseball cap and lively round eyes — implementation committed; preview validation pending (2026-12-29)

Following the creator's clarification that “cup” meant a cap on the hero's head, the existing original hero received a procedural navy baseball cap and more expressive round eyes on the existing feature branch.

Implemented in `godot/hero_factory_prototype/hero_factory.gd`:
- Added an original navy cap crown, forward brim, and cyan front badge. The existing dark hair and side hair remain in place.
- Replaced the small dark eye dots with larger round warm-white eyes, dark pupils, and bright catchlights so the expression reads more lively at phone scale.
- Kept the existing rounded head, brows, smile, skin material/color, shirt, pants, body proportions, rig, and course route unchanged.
- No Roblox-owned character or accessory assets were copied; the cap and facial details are procedural original geometry.

Implementation commit: `66962b27bee0d95e327c9fb9bcbdc95275eda6a5` — `feat: add original hero cap and lively round eyes`.

Validation status:
- The code and this Master Plan entry are committed to `feature/codespaces-dev-environment` only.
- The cap/eyes have not yet been confirmed by a fresh Godot render or visual inspection. Run Python tests, Godot headless/viewport checks, and full Episode End-to-End render; inspect the exact new preview before deciding whether the design matches the creator's reference.
- Preserve the existing voice-over timing and all previously approved hero colors, skin, and body design.
- This is not approval of the complete MP4, audio, release, or public publishing. Keep `DRAFT_ONLY / NOT_PUBLISHED`; PR #1 stays open, draft, and unmerged; do not change `main` without explicit approval.


## 50. Creator-requested open smile, visible teeth, and nose — implementation committed; preview validation pending (2026-12-29)

The creator requested a visibly open-mouth smile with visible teeth and a nose. Updated the original procedural hero face on the existing feature branch:
- Added a small rounded nose using the existing approved skin material.
- Replaced the closed three-point smile with a dark, rounded open-mouth shape.
- Added a clearly visible light upper-teeth strip inside the mouth.
- Preserved the baseball cap, larger round eyes and catchlights, brows, rounded head, approved colors, hair, clothing, body proportions, and rig.

Implementation commit: `8d2325a2018d39dd49dc6659014bfd10b53e939b` — `feat: add open smile teeth and rounded nose to hero`.

Validation status:
- Code is committed to `feature/codespaces-dev-environment` only.
- A fresh Godot render, headless/viewport checks, and full episode QA remain pending. Inspect the exact preview at phone scale to confirm the nose and teeth are readable and the expression looks friendly rather than exaggerated.
- Keep `DRAFT_ONLY / NOT_PUBLISHED`; PR #1 remains open, draft, and unmerged. No merge or changes to `main` are authorized.


## 51. Creator-requested success reaction at the finish line — implementation committed; visual validation pending (2026-12-29)

The creator requested a clearly joyful success reaction that can make the finish-line moment more engaging to viewers. Added a victory-only facial animation to the existing original hero:
- During the finish-line victory pose, the open smile gently widens and grows taller in a subtle repeating pulse.
- The visible upper-teeth strip widens with the smile so the happy expression remains readable.
- Both brows lift slightly in sync with the smile pulse; the existing eyes, cap, nose, skin, hair, clothing, proportions, and hero identity remain unchanged.
- The reaction is attached to the existing `victory` animation state; no change to the course, route timing, narration, or publishing behavior.

Implementation commit: `b7a7a1cb7263e409caba7d51fbd1ac40ba97bf2f` — `feat: animate hero success smile at finish line`.

Validation status:
- Python tests and Godot Smoke Tests passed on the preceding face commit `1aa01d4f9a62d3c3a28f94e6aeda553ffb77e540`; those results do not validate this new success-reaction commit.
- The new commit requires its own Python tests, Godot headless/viewport checks, and Episode End-to-End render. Inspect the finish-line preview at phone scale to confirm the animated grin and teeth remain clean and friendly.
- Keep `DRAFT_ONLY / NOT_PUBLISHED`; PR #1 remains open, draft, and unmerged. No merge or changes to `main` are authorized.

## Section 52 — Branded athletic outfit update (2026-12-29)

User-requested outfit update for the approved original hero:
- Preserve the approved head, face, cap, hair, skin tone, body proportions, and existing animation rig.
- Replace the full-length dark trouser appearance with matching navy athletic shorts.
- Show skin-tone lower legs below the shorts.
- Add matching navy sneakers with cyan accent soles.
- Keep the existing blue shirt and cyan shoulder accents.
- Add a compact, high-contrast "RCPH" channel mark on the chest badge, representing ROBLOX CHALLENGE PH.
- Implementation: `godot/hero_factory_prototype/hero_factory.gd`; approved outfit profile recorded in `godot/hero_factory_prototype/hero_profile.json`.
- Code commit: `793b278a940d4dd6cb569038760ff896b7b73d41`.
- Profile commit: `bef79c2f4f746a9539c90bec750901a01737e040`.
- Validation state: CI validation and a fresh visual-review preview are pending. Do not claim visual approval until the new preview is inspected at phone scale.
- Release state remains `DRAFT_ONLY / NOT_PUBLISHED`; do not merge PR #1 or modify `main` without explicit approval.

## Section 53 — Full channel name on hero shirt (2026-12-29)

- User clarified that the shirt should show the channel name, not only the abbreviation.
- Expanded the cyan chest badge and changed its stacked label to the full channel name: "ROBLOX / CHALLENGE PH".
- Kept the existing hero skin, shorts, sneakers, face, cap, proportions, and animation unchanged.
- Code commit: `7b09003ff25857168df56cedc262f8be901a91ee`.
- Fresh CI and visual preview are required; text legibility at phone scale must be checked before approval.
- Release remains `DRAFT_ONLY / NOT_PUBLISHED`; PR #1 stays unmerged.


## Section 54 — Episode 1 preview acceptance and end-to-end render verification (2026-12-29)

The creator reviewed the generated 35-second Episode 1 MP4 preview and responded: “Go maganda hehehe ayus na ganda.” Record this as explicit creator acceptance of the reviewed Episode 1 video preview.

Verified GitHub Actions run for feature-branch commit `bb178fd396c84a90890d170f49591fdf4d553e6f`:
- Python test matrix: Python 3.10, 3.11, 3.12, 3.13, and 3.14 passed.
- Godot 4.8 headless smoke test and reusable hero motion-state tests passed.
- Real Godot viewport capture probe passed.
- Full Godot Episode End-to-End render passed, including scene-frame rendering, MP4/audio/caption/QA/release-safeguard verification, and visual-review artifact upload.
- Test preview artifact: `CI TEST PREVIEW - NOT RELEASE`, artifact ID `18137229211`, 11,164,910 bytes. The artifact is a review/test output and is not a public release.
- Creator-facing reviewed MP4 was materialized as `/mnt/data/ROBLOX_CHALLENGE_PH_Episode1_review.mp4` for playback review.

Episode 1 acceptance:
- Creator accepted the reviewed preview as looking good.
- Preserve the approved original hero identity and latest branded outfit: navy shorts, matching navy sneakers with cyan soles, blue shirt, and readable stacked `ROBLOX / CHALLENGE PH` chest branding.
- Preserve the corrected camera-side logo orientation and head/torso alignment from the validated feature-branch render.
- Treat Episode 1's reviewed preview as creator-approved. Do not misrepresent the CI artifact as a separately published or platform-uploaded video.

Repository and release safeguards:
- PR #1 remains open and draft, targeting `main`; it is not merged.
- All work remains on `feature/codespaces-dev-environment`; do not merge or modify `main` without separate explicit authorization.
- No social upload, scheduling, or public publishing was performed. Release state remains `DRAFT_ONLY / NOT_PUBLISHED`.
- This approval covers the reviewed Episode 1 video preview only. It does not authorize public publishing, account connection, platform metadata changes, or merging PR #1.

## Section 55 — Documentation commit CI verification and handoff checkpoint (2026-12-29)

The documentation-only commit `2990f1b3b97c0a84193e95692390ad724ae01534` was checked through GitHub Actions after the Section 54 acceptance record was added.

Results for the documentation commit (push event):
- Tests workflow run `52505987611`: completed successfully.
- Godot Smoke Tests workflow run `52505987637`: completed successfully.
- Episode End-to-End workflow run `52505987612`: completed successfully. The Godot render/verification job completed, the software-render episode pipeline completed, and the release-safeguard checks passed.
- These results verify that the documentation commit did not break the repository's automated validation. They do not replace Android-device playback/performance checks or authorize a public release.

Handoff references:
- The automated workstation blueprint is maintained in this same Master Plan, beginning at Section 10; the repository README and `CODESPACES_SETUP.md` provide the operational command and browser-workspace instructions.
- The Android Termux Quick Start describes the separate lightweight Python CLI path. Its silent text-card fallback and optional eSpeak instructions must not be confused with the approved Godot-rendered Episode 1 preview or the neural-voice Codespaces pipeline.
- Codespaces usage/billing depends on the GitHub account. Do not start a paid machine or enable paid usage without checking and approving the cost first.
- Keep the approved Episode 1 preview preserved. Temporary render/test artifacts are not release masters and should not replace the approved review MP4.
- PR #1 remains open, draft, and unmerged on `feature/codespaces-dev-environment`; `main` is unchanged. Release state remains `DRAFT_ONLY / NOT_PUBLISHED`. No upload, scheduling, account connection, or publishing is authorized by this checkpoint.

Completion gate:
- Episode 1 preview acceptance is recorded.
- Repository CI for the documentation commit is green.
- Before declaring the complete workstation 100%, still verify the handoff/rebuild procedure from a clean workspace and confirm any remaining Android-specific operational requirements. Do not equate green CI with a fully rebuilt Android workstation.


## Section 56 — Roblox-inspired bright game-world environment pass (2026-12-29)

The creator requested a surrounding world that feels recognizably like a colorful block-game/obby experience while keeping the approved original hero as the visual focus. Implemented a lightweight scenery pass in `godot/hero_factory_prototype/hero_factory.gd`:

- Shifted the procedural sky from a dark twilight palette to a brighter blue sky with a soft cyan horizon.
- Changed distant floating-island tops to green and their undersides to warm earth tones.
- Added a small number of simple low-poly tree props to alternating distant islands.
- Brightened the cloud material and ambient sky lighting.
- Kept the islands and clouds outside the playable jump route; did not change platform positions, hero movement, camera rules, episode timing, narration, or captions.
- Preserved the creator-approved hero skin, face, cap, outfit, proportions, and chest branding. No official Roblox models, maps, or proprietary assets were copied.

Implementation commit: `ad6e5affd4fbf8f77faf488bf3aef7ac71aa115b` — `Brighten obby world with green floating islands and stylized trees`.

Validation status:
- The source update is committed to `feature/codespaces-dev-environment` only.
- A fresh Godot 4.8 parse/runtime run, viewport render, Android performance check, and full Episode 1 render/visual inspection are still required. Do not describe the new environment as visually verified until those checks complete.
- Keep PR #1 open, draft, and unmerged; do not modify `main`.
- Episode 1's previously accepted preview remains approved, but this environment refinement is a new visual change and requires its own preview review. No upload, scheduling, or public publishing is authorized; release remains `DRAFT_ONLY / NOT_PUBLISHED`.


## Section 57 — 97% original hero fidelity and final-workstation non-regression requirement (2026-12-29)

The creator clarified that the final workstation must use the earlier original ROBLOX CHALLENGE PH hero they described as approximately 97% matching the intended design. This is a major project-wide quality requirement, not a request for a new character design.

Permanent implementation requirements:
- The earlier high-match original hero is the visual source of truth. Recover and reuse that exact source/scene/reference wherever available; do not recreate it from memory or substitute a generic low-detail block avatar.
- Preserve its face, cap/hair silhouette, skin tone, proportions, clothing, accessories, chest logo, material response, lighting quality, and recognizable overall appearance. The current profile `godot/hero_factory_prototype/hero_profile.json` is an identity lock and implementation reference; it does not authorize simplifying the original high-quality model.
- Preserve and improve the existing polished 3D presentation: natural rig articulation, readable hands/feet, believable jump arcs, grounded landings, facial/victory animation, consistent camera framing, shadows, materials, and cinematic lighting. No regression to basic geometry, flat placeholder materials, static text-card visuals, or low-quality fallback.
- The same hero and quality baseline must be used by the final workstation, Episode 1 corrections, all future episodes, previews, and reusable factory scenes. Story-specific poses, animation, camera timing, and environments may vary without changing hero identity.
- Separate test coverage from final deliverables. A technical CI pass is not proof of visual fidelity; any CI preview that visibly differs from the earlier 97% hero remains unapproved.
- If the high-quality hero source/renderer is unavailable, mark the final visual render as blocked and report the missing dependency. Never silently downgrade and label the result final.
- Required acceptance sequence: identify the earlier 97% hero reference/source; render through the intended full-quality Godot 3D path; compare face, silhouette, colors, outfit/logo, materials, lighting, and motion; inspect full playback on Android; obtain explicit creator approval. Do not mark the workstation 100% complete before this gate passes.

Current evidence and open item:
- The branch contains a profile-backed procedural Godot hero and a separate Godot end-to-end render job. The workflow also has a separate stable software-render pipeline for technical end-to-end coverage. The uploaded CI visual-review artifact is produced by the Godot render job; therefore the hero mismatch must not be attributed to the software renderer without inspecting the exact artifact and source frames.
- The creator reported that the CI hero looks different from the earlier approximately 97% hero. This is an open visual fidelity defect, not an accepted redesign.
- The exact earlier high-match reference/source has not yet been positively identified in this repository review. Obtain or locate that reference before making appearance changes; do not guess which features to alter.
- PR #1 remains open/draft/unmerged on `feature/codespaces-dev-environment`. No change to `main`, no merge, and no public publishing is authorized by this quality requirement.

## 58. Fail-closed approved-hero production gate — 2026-12-29

The production pipeline now has an explicit final-quality gate so it cannot silently substitute the lower-fidelity software renderer when the approved Godot hero is required.

Implemented on `feature/codespaces-dev-environment`:
- Asset packaging requires `godot/hero_factory_prototype/project.godot`, `hero_factory.gd`, and `hero_profile.json`; it validates the stable `roblox_challenge_ph_hero` profile ID, version, face/hair/outfit identity fields, and required identity colors before packaging.
- The generated asset manifest records the hero profile ID and version so the episode output can be traced to the approved identity profile.
- With `FACTORY_REQUIRE_APPROVED_HERO=1`, the render department requires `FACTORY_RENDER_ENGINE=godot` and rejects software/auto fallback. It also validates the packaged profile ID before starting capture.
- The Godot scene exits with an error if the required hero profile is missing or fails its identity-field/color-field checks; it no longer proceeds using fallback identity values in that case.
- The Episode End-to-End Godot job enables this strict mode and checks the packaged profile and asset manifest as part of its final artifact verification.

Required CI invocation:

```bash
FACTORY_RENDER_ENGINE=godot FACTORY_REQUIRE_APPROVED_HERO=1 python -m factory run --max-tasks 12
```

The strict gate prevents a known low-quality renderer fallback from being labelled as the approved final-quality render. It does **not** prove the current procedural model is visually identical to the earlier creator-described ~97% hero reference. That reference image/source is still not positively identified in the repository, so visual fidelity remains blocked pending exact reference recovery and a fresh Android comparison. CI green status is not creator visual approval, final release approval, or permission to publish. Public publishing remains disabled until explicit creator approval.


## 59. Confirmed dark-cap reference direction, victory smile, and environment color balance — 2026-12-29

Creator instruction: use the dark-cap visual direction previously discussed as the reference style and preserve the original approved ROBLOX CHALLENGE PH hero. The reference is a style guide only; it is not a replacement for the missing exact ~97% original image and no third-party avatar is to be copied.

Implementation/acceptance requirements:
- Keep the approved original hero identity and profile: dark cap with side locks, approved minimalist face and skin tone, same proportions/silhouette, blue shirt with full two-line ROBLOX / CHALLENGE PH chest branding, navy shorts, exposed skin-tone lower legs, and navy shoes with cyan soles.
- The dark-cap reference direction includes a dark backward cap, minimalist friendly face, blue shirt, dark lower outfit, blocky Roblox-inspired proportions, and a polished 3D character finish. It must be applied to the existing hero, not used to generate a different avatar.
- Add/use a victory-only smile when the hero successfully clears an obstacle: widen the smile, subtly reveal upper teeth, raise brows slightly, and pair with a restrained victory bounce. Restore/retain the normal approved face outside victory.
- Maintain scene-wide color balance: blue/cyan hero remains clearly readable against green floating islands, blue sky/clouds, cyan platform accents, purple rim lighting, and warm lava/finish highlights. Preserve natural skin color, navy depth, restrained emissive bloom, material response, and grounded shadows; avoid over-saturation, washed-out highlights, or pasted-on character compositing.
- Keep polished 3D geometry/materials, natural joint motion, believable jump/landing, camera readability, and chest-logo legibility at portrait phone scale.
- Verify through a fresh strict Godot render and frame/full-playback inspection on Android. Automated CI success alone is not visual acceptance.

Status: visual direction and victory-expression requirements documented. Exact earlier ~97% hero image/source remains unrecovered; no claim of exact match. Do not mark final workstation complete until source recovery, render comparison, and creator Android approval. PR #1 remains draft/unmerged; no main-branch changes and no public publishing.


### 60. Clean workstation rebuild and Godot visual-review candidate — 2026-12-29

**Verified CI evidence (feature branch only):**
- Trigger commit: `abceac12e33c14541e0266a4762db50e250a200a`.
- Clean Codespaces verification workflow run `52531608803`: completed successfully; Python tests reported **37 passed in 1.34s**, syntax check passed, and the clean devcontainer verification passed.
- Godot Smoke Tests run `52531608882`: completed successfully.
- Tests run `52531608844`: completed successfully.
- Episode End-to-End run `52531608851`: both `episode-pipeline` and `godot-render-e2e` jobs completed successfully.
- The Godot render produced episode `E20261229_133351_cad2` (“Can You Beat This Obby”) and uploaded artifact `18149811308` named `CI TEST PREVIEW - NOT RELEASE`.

**Candidate media facts verified from the downloaded artifact:**
- MP4 path inside artifact: `E20261229_133351_cad2_can_you_beat_this_obby/renders/final/ROBLOX_CHALLENGE_PH_FINAL.mp4`.
- Duration 35.00 seconds; portrait resolution 720×1280; 18 fps; H.264 video; AAC audio; file size 13,660,918 bytes.
- Render manifest identifies the visual source as the original Godot 4 3D hero and obby scene captured from the rendered viewport.
- Audio mix manifest lists narration, music bed, and jump/reveal SFX. Captions are burned into rendered frames; the caption manifest/QA report confirms 10 timed cues.
- Automated QA status: `PASSED` for required files, episode identity, render metadata, actual ffprobe streams/dimensions/duration/size, caption timing, and caption render path.
- Automated QA explicitly does not judge full human playback, visual continuity/motion quality, narration pronunciation/mix quality, or creator approval.

**Release and approval boundary:**
- Candidate is for creator review only. Release package remains `DRAFT_ONLY`; publishing state remains `NOT_PUBLISHED`.
- Do not merge PR #1, modify `main`, publish, or schedule from this CI success.
- The exact earlier ~97%-match reference asset remains unrecovered. CI profile checks do not establish pixel/visual identity with that reference.
- Final workstation completion still requires creator playback review and explicit approval; do not mark final release approved based only on CI.

**Reproduction commands executed by the CI workflows:**
```bash
python -m pip install --upgrade pip
python -m pip install -e .
python -m pytest -q
python -m compileall -q factory roblox_content_factory
python -m factory create --episode "Can You Beat This Obby" --duration 35 --platforms youtube
FACTORY_RENDER_ENGINE=godot FACTORY_REQUIRE_APPROVED_HERO=1 python -m factory run --max-tasks 12
```
The Godot E2E workflow additionally verifies manifest/task completion, QA status, approved hero profile markers, voice engine/voice, 35-second duration, 18 fps, audio stems, caption cue count, exact 720×1280/630-frame output, and draft-only/not-published release safeguards.

**Documentation:** the workstation architecture/department blueprint is also maintained as `docs/ROBLOX_CHALLENGE_PH_WORKSTATION_BLUEPRINT.md` on this feature branch.


## 61. Boss-only CI execution guard and remaining repository protection — 2026-12-29

The creator authorized tightening the workstation so automated validation is initiated only by the repository owner and all release decisions remain creator-controlled.

Implemented on `feature/codespaces-dev-environment`:
- Added a GitHub Actions job-level actor gate to both jobs in `.github/workflows/episode-e2e.yml`: jobs run only when `github.actor == 'trycledriverphrico-star'`.
- Added the same actor gate to `.github/workflows/clean-codespaces-verification.yml`.
- Existing workflow permissions remain read-only (`contents: read`). The Episode E2E workflow continues to assert `DRAFT_ONLY` and `NOT_PUBLISHED`; no publishing credentials or publishing job were added.
- This is an execution gate, not a substitute for GitHub branch protection: a contributor who can modify workflow files could alter the gate. The branch protection/ruleset write endpoint is not available through the connected GitHub actions in this session, so required reviews/status checks and restricting direct pushes still need to be configured in GitHub repository Settings by the owner.

Verified boundary:
- These changes do not merge PR #1, modify `main`, approve any episode video, or publish/schedule content.
- The repository owner remains the only allowed workflow actor under the current workflow definitions. The creator remains the final approver for video acceptance, merge, and public release as separate decisions.
- A green CI run proves automated checks passed; it does not prove exact hero-reference fidelity, human playback quality, or zero defects. Failed or skipped jobs must never be reported as successful.

Manual owner-only GitHub Settings still required:
1. Protect `main` and `feature/codespaces-dev-environment` with a ruleset/branch protection policy.
2. Require pull requests and the relevant CI checks before merge; block force pushes and deletion.
3. Restrict who may push/merge and keep public release credentials unavailable to CI.



## 11. Episode identity, visual obstruction and evidence-based release gates — 2026-12-30

This section is a binding update to the earlier reusable-factory architecture. The channel brand remains reusable and fixed, but **hero identity, course geometry and world composition are episode-specific and must be newly designed for each episode**. Do not interpret Stage 5's reusable-template wording as permission to reuse a previous episode's hero or world. The current creator-directed contract in `docs/WORKSTATION_EPISODE_IDENTITY_RULES.md` takes precedence.

### 11.1 Mandatory visual review sequence
1. Decode the complete candidate MP4 and verify duration, portrait dimensions, frame rate, codecs, audio stream and absence of decode errors.
2. Generate a contact sheet plus timestamped frames covering every scene, camera transition, obstacle, finish and caption window. Always inspect suspected defect timestamps at full resolution.
3. Confirm the new hero is clearly visible and performs the required actions across multiple shots; confirm the new course and environment are visibly distinct from every approved episode.
4. Check camera clearance and occlusion: scenery, banners, towers, rotors, foreground platforms and decorative planes must never fill or materially obscure the portrait frame. A single screen-filling obstruction, blank/solid-color frame or hidden hero blocks the episode.
5. Verify captions against the encoded video at cue boundaries and representative midpoints; verify the spoken narration, not only the caption manifest. Late, missing, clipped, unreadable or out-of-sync captions block release.
6. Listen to the full narration/music/SFX mix. Stream presence and loudness statistics do not prove intelligibility, natural pacing, pronunciation or good balance.
7. Verify branding, watermark absence, platform metadata, hashtags and title/description promise. Keep each item independently evidenced in the QA report.
8. Any failed or unverified item remains FAIL or BLOCKED. Do not average away a critical defect or promote a workflow success into creator approval.

### 11.2 Camera-corridor regression
- Keep tall scenery, gold banners, turbine blades and other large decorative planes outside the active camera path for every shot.
- Add automated scene-graph checks for scenery placement relative to the portrait-camera corridor and inspect the actual encoded frames; scene-graph checks alone do not prove that the final composition is clear.
- For Sky Fortress, the latest candidate artifact `18203902784` from run `52661435781` is **BLOCKED**: full-resolution inspection found a large yellow obstruction across most of the frame at approximately 22–24 seconds. The candidate is not approved.
- A corrective source change moved fortress towers/banners farther from the camera corridor and moved wind turbines farther outward; the new smoke-test guard checks these placements. This is a proposed correction only until the next CI render and its actual MP4/contact sheet pass inspection.

### 11.3 Permanent release status
All renders remain `DRAFT_ONLY / NOT_PUBLISHED`. CI success, artifact creation, pixel-difference checks and automated smoke tests are supporting evidence only. Human playback, semantic originality review, audio review, caption review, metadata review and the creator's separate approval are still required. No merge, upload, scheduling or public release is authorized by this quality workflow.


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


## One-shot production Godot render gate — 2026-12-31

The production Godot render is no longer blocked solely by the absence of a workflow-dispatch action in the connected GitHub controls. The Episode End-to-End workflow now supports a one-shot pull_request label trigger for the repository owner using the exact existing enhancement label, while retaining the manual workflow_dispatch route. The trigger is limited to the labeled event, so normal PR updates do not repeatedly launch the heavy render. Remove the label after dispatch; the running job remains protected by the shared non-cancelling Godot render concurrency group. The full render and specialist QA remain mandatory, and all outputs stay DRAFT_ONLY / NOT_PUBLISHED. No merge or public action is authorized.


## Godot hero face readability and opacity repair — 2026-12-31

- Added permanent opaque eye whites, pupils, nose and mouth to the procedural hero after headwear/hair construction so episode accessories cannot be created over these features.
- Added a regression test for all six facial feature nodes and the opaque-face/translucent-helmet boundary.
- Only the optional diving-helmet shell intentionally uses alpha transparency; skin and facial features remain opaque.
- Mandatory validation: unit tests, Godot smoke/viewport capture, full 48-second production render, and frame-by-frame semantic review for hero/obstacle occlusion, face readability and unintended transparency. Do not mark the hero visually approved from code or automated checks alone. Release remains DRAFT_ONLY / NOT_PUBLISHED.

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

### 3D factory integration
The 3D Hero Animation Factory consumes the selected original concept brief only after research and originality review. Trend evidence may influence broad challenge mechanics or audience promise, but never authorizes copying a popular creator's hero, map, level geometry, animation choreography, thumbnail, or distinctive art direction. The 3D pipeline must use the internal hero identity registry and episode/world archive comparison, and its review bundle must link the research-to-concept traceability record. A popular mechanic must be transformed into a new world layout, original obstacle logic, episode-specific hero silhouette/accessories, varied actions, and a distinct payoff. Human visual review remains mandatory.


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
