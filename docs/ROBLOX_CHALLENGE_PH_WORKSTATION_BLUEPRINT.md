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
