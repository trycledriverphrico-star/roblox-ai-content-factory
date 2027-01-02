# Roblox AI Content Factory

A local Python app that drafts short-form Roblox video scripts and platform-specific captions for YouTube Shorts, TikTok, and Facebook Reels, then renders vertical MP4 files with FFmpeg.

**Local rendering only:** this project does not upload, schedule, or publish videos.

## Requirements
- Python 3.10+
- FFmpeg for MP4 rendering
- Optional: eSpeak NG for offline computer-generated narration (`pkg install espeak-ng` on Termux)

## Install the basic app
The app uses Python's standard-library HTTPS client for optional AI generation, so there is no large SDK or native extension to compile:

```bash
git clone https://github.com/trycledriverphrico-star/roblox-ai-content-factory.git
cd roblox-ai-content-factory
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -e .
```

## Render a sample MP4 offline
Install FFmpeg first (Termux: `pkg install ffmpeg`; Debian/Ubuntu: `sudo apt install ffmpeg`). Then run:

```bash
python -m roblox_content_factory --topic "My Roblox obby challenge" --demo --video
```

This creates:
- `output/content-pack.json` — sample script and captions for Shorts, TikTok, and Reels.
- `output/roblox-short.mp4` — vertical 720x1280 MP4 with title, hook, narration, and visual-direction cards. By default it is silent.

## Add offline computer-generated narration

Install eSpeak NG, then add `--voice` to the render command:

```bash
pkg install espeak-ng
python -m roblox_content_factory --topic "My Roblox obby challenge" --demo --video --voice
```

This creates spoken English narration locally without an AI account or internet connection. The voice is synthetic/robotic. You can combine `--voice` with `--footage`; use `--audio` instead if you already have your own narration/music file.

## Render with your own gameplay and audio
Place media files on your device, then pass their local paths:

```bash
python -m roblox_content_factory --topic "My Roblox obby challenge" --demo --video --footage "media/gameplay.mp4" --audio "media/narration.mp3"
```

- `--footage` is optional background gameplay video. It is scaled and cropped to vertical 720x1280, looped or trimmed to the target duration, and overlaid with the script cards.
- `--audio` is optional narration or music audio. It is encoded into the MP4 and padded/trimmed to the target duration.
- Use media you created or have permission to use. If no media files or `--voice` are supplied, the renderer makes the silent text-card version. Gameplay footage is still supplied by the user; the app does not record Roblox gameplay itself.
- `--video-output "output/final.mp4"` changes the MP4 destination.
- Supplying `--footage` or `--audio` requires `--video`.

## Optional AI draft generation
AI draft generation is a separate optional feature and requires locally configured Gemini access. Never commit credentials or share them in chats.

## Prepare a publishing review bundle

The `--final` command also creates `output/publish-manifest.json` after rendering. It organizes the captions for YouTube Shorts, TikTok, and Facebook Reels and marks each destination as `not_uploaded`. This is **not** automatic publishing and does not connect accounts. Review the video and captions, then use official platform publishing tools with the account owner's authorization. Never commit or share OAuth credentials.

## Tests
```bash
python -m unittest discover -s tests -v
```

Tests mock external AI calls and require no network.

## Security and scope
- Credentials are loaded only from local environment configuration and never printed.
- `.env`, virtual environments, bytecode, and generated output are excluded from Git.
- No social-media publishing, upload, scheduling, or account-authentication integrations are included.
- Review content for accuracy, age appropriateness, Roblox Community Standards, and platform policies before use.

## ROBLOX CHALLENGE PH Command Center (W1)

The first local workstation module creates an episode workspace, a versioned `episode.json` manifest, a 12-stage task ledger, logs, and a release approval gate. It uses only the Python standard library and does not call paid services or publish anything.

After pulling the latest repository, run:

```bash
python -m factory create --episode "THE IMPOSSIBLE LAVA OBBY"
python -m factory status
python -m factory validate
```

Optional: set `--duration 35`, `--language English`, or `--platforms youtube facebook tiktok`. Defaults are 35 seconds, English, and all three listed platforms. Each create run makes a fresh episode folder under `episodes/`; status and validate use the latest folder unless `--episode-dir` is supplied. The task ledger tracks each department. The local Story and Script departments are available through `python -m factory run`; 3D assets, camera, voice, captions, music, thumbnail, rendering, QA, and publishing still require their own implementation. The existing content factory and renderer remain separate and unchanged.

Run the W1 tests with:

```bash
python -m unittest discover -s tests -p 'test_command_center.py' -v
```


### W2 dependency-aware orchestrator

W2 adds a read-only dependency planner and a safe failed-task reset:
- `python -m factory plan` lists tasks whose dependencies are passed, completed tasks that will not repeat, and tasks waiting on dependencies.
- `python -m factory retry-failed` resets only failed task states; passed tasks remain passed.
- Both commands default to the latest episode and accept `--episode-dir PATH`.

The planner does not execute creative, rendering, or publishing work yet. It is the scheduling foundation for registered task handlers; it never marks a task complete just because it appears in the plan.


### W3 local Story and Script execution

W3 adds two deterministic, offline department handlers and the first execution command:

```bash
python -m factory run
python -m factory status
python -m factory plan
```

The runner executes only registered handlers whose dependencies have passed. Story creates `story/story.json` and `story/story.md`; Script reads that story and creates `script/script.json` and `script/script.md`. It verifies that output files exist and are non-empty before marking a task passed, records attempts and logs, and will not repeat passed tasks. It stops when the next ready department has no handler.

W3 does not generate voice audio, captions files, music, thumbnails, 3D scenes, or MP4s. It does not publish or schedule anything. Publishing has no registered handler, and the human approval gate remains required. The Story and Script drafts are offline template-based drafts, not claims of external AI generation.

Run the command-center tests:

```bash
python -m py_compile factory/*.py tests/test_command_center.py
python -m unittest discover -s tests -p 'test_command_center.py' -v
```


### W4 Hero & World asset packaging

The `assets` task is now a registered local handler. After Story and Script pass, it copies the reusable original Godot prototype into the episode workspace at `assets/godot_project/`, writes `assets/asset_manifest.json`, and maps script scene beats into `scenes/scene_plan.json`. It does not overwrite the shared prototype or the existing renderer.

This is packaging and scene planning, not a new rendered episode or a claim that Godot has been tested on-device. Import, camera framing, animation, and performance still require verification in Godot on the Android device. The copied project uses procedural meshes and built-in materials; no paid assets are required.

The W4 test verifies the copied project files, manifests, dependency ordering, task status, and that a second run does not repeat passed tasks.


### W5 Cinematography plan and thumbnail concept

The `camera` handler creates `scenes/camera_plan.json` from the episode scene plan, with timed shot framing, movement, vertical-safe composition, continuity rules, and an explicit full-jump/landing visibility requirement. It is a shot-direction document, not a live Godot camera animation or rendered camera pass.

The `thumbnail` handler creates `thumbnail/thumbnail_concept.svg` (1280×720) and `thumbnail/thumbnail_spec.json`. This is an editable vector concept draft; it still needs visual review and conversion to a platform-ready PNG/JPEG before upload.

Both handlers are local and deterministic. They do not call paid APIs. Voice and audio remain unimplemented until actual audio files can be generated and validated; the runner must not mark text-only notes as completed audio.


### W6 offline Voice and Music/Sound departments

Install the free Termux speech engine before running the workstation's voice task:

```bash
pkg install espeak-ng
```

The `voice` handler reads the episode script and uses eSpeak NG's `en-us+f3` female English voice variant to generate one WAV file per scene plus a timed `voice/narration.wav` track and `voice/voice_manifest.json`. It checks that each spoken segment fits its assigned scene window. This is offline synthetic TTS, not the neural Microsoft voice used in the earlier sample render; listen for pronunciation and pacing before release.

The `audio` handler creates two original, separate mono PCM WAV tracks with Python's standard library: a low-volume procedural suspense music bed and timed synthesized jump/reveal chimes. It writes `audio/audio_manifest.json`. The tracks are not yet mixed with narration; the later render/mix department must balance them and verify sync.

If eSpeak NG is missing, the voice task fails with an install hint; it is not marked passed. After installing it, run `python -m factory retry-failed --episode-dir episodes/E20261228_174917_9c56_the_impossible_lava_obby` and then rerun the workstation. These local handlers need no paid API or external asset.


### One-command update and workstation run (Android Termux / Linux)

From the repository root, on the `feature/codespaces-dev-environment` branch, run:

```bash
bash scripts/update-and-run.sh
```

This checks that the correct branch is active and the working tree is clean, fast-forwards from that branch, refreshes the local package, runs up to 12 ready tasks for the latest existing episode, and prints its status. It does not create a new episode, overwrite uncommitted work, merge to `main`, or upload/schedule/publish anything. If a task is not implemented or needs manual review, the command reports that rather than pretending it finished.

## Browser-based development environment

To edit the complete repository and run real commands in a remote Linux workspace from Android or desktop, follow [CODESPACES_SETUP.md](CODESPACES_SETUP.md). The included `.devcontainer/` installs Python 3.12, FFmpeg, eSpeak NG, project dependencies, and editor tooling. Codespaces availability and billing depend on the GitHub account; review any machine or billing prompt before starting.


### W7 technical Quality Assurance gate

The `qa` department now checks the actual rendered MP4 with `ffprobe`, verifies video/audio streams, 720×1280 dimensions, file size and duration, checks that render/caption manifests belong to the current episode, and validates every caption cue against the episode duration. It writes `qa/qa_report.json` and `qa/qa_report.md`. A failed check blocks the QA task. A passed automated report still requires full human playback review and creator approval; it never publishes or changes the release state.


### W8 creator-review release package

After technical QA passes, the `release` handler creates `release/release_package.json` and `release/CREATOR_REVIEW_CHECKLIST.md`. It drafts platform-specific metadata for the selected destinations and lists the final MP4/caption paths. The package remains `DRAFT_ONLY` and `NOT_PUBLISHED`; every platform is marked `MANUAL_ACTION_REQUIRED`. It does not connect accounts, upload, or schedule posts. The SVG thumbnail remains a concept draft and must be exported/reviewed before posting. Creator review and explicit approval are still required.


### W9 analytics handoff

The `analytics` department creates a metrics-entry template only after the release draft exists. It leaves all performance values empty until the creator enters real data from platform dashboards. It does not claim the episode was published, connect to accounts, or collect viewer information. Each new episode workspace includes an `analytics/` directory.


### W10 runtime state and safety verification

The command center now updates the episode-level state after each run: `IN_PROGRESS` while work remains, `BLOCKED` when a department fails, and `AWAITING_CREATOR_REVIEW` only when every automated task has passed. This final state does not mean the episode is approved or published. The CLI explicitly distinguishes release drafts from public upload/scheduling, which remain unavailable. Runtime tests cover dependency order, failure stopping, creator-review state, and rejection of output paths outside the episode workspace. Run them with `python -m unittest discover -s tests -p 'test_runtime.py' -v`.


### Godot verification

The `.github/workflows/godot-smoke.yml` workflow imports/parses both the existing Godot project and the isolated reusable hero prototype, then runs each headlessly for a short smoke test using Godot 4.8. A passing CI smoke test checks script/resource startup in a Linux runner; it does not certify Android rendering performance, visual quality, touch interaction, or final MP4 export. Those remain on-device acceptance checks.


### End-to-end episode verification

The `.github/workflows/episode-e2e.yml` workflow installs FFmpeg, eSpeak NG, and Pillow, creates a disposable 35-second test episode, runs every registered local department, and checks the rendered MP4, QA result, creator-review state, draft-only release package, and empty real-metrics template. It does not publish or schedule anything. CI success validates the Linux software-render pipeline, not Android performance or human playback approval.


### Godot-backed final rendering

The production renderer supports an explicit Godot 4 Movie Maker capture mode. The packaged scene receives the episode's generated `episode_script.json`, drives the original blocky hero through six timed platform jumps, and displays scene-synchronized titles/captions in its vertical HUD. When capture succeeds, FFmpeg combines the Godot PNG frame sequence with the generated female narration, original music and sound cues, and produces the validated 720×1280 MP4. `FACTORY_RENDER_ENGINE=godot` explicitly requires Godot capture; `auto` (the safe default) and `software` use the stable Pillow renderer. Pillow is declared as a project runtime dependency. Godot's project import and long-route headless smoke tests pass in CI, but Godot Movie Maker currently crashes with signal 11 on the Linux Xvfb runner, so the end-to-end CI deliberately uses the stable software renderer until a compatible capture environment is verified. Android visual/performance review remains a separate acceptance gate.


### Reusable hero motion library (prototype)

The isolated Godot hero prototype now exposes `play_motion(state, phase)` for reusable pose control. Supported states are `idle`, `walk`, `run`, `jump`, `airborne`, `fall`, `landing`, `stumble`, and `victory`. The built-in route currently drives the jump/airborne/fall/landing/idle/victory sequence; walk, run, and stumble are reusable controller states for future scene timelines, not yet automatically scheduled by the episode generator. Godot CI checks that the script parses and the project starts headlessly; visual quality and Android playback still require on-device review.


### Episode-timed hero motion cues

The production script now assigns reusable hero motion cues by scene beat (`idle`, `walk`, `stumble`, `run`, and `victory`). The Godot prototype reads those cues from `episode_script.json` and applies them during grounded route-cycle windows; jump, airborne, fall, and landing poses retain priority during their action phases. Python tests verify the generated cue sequence, and the Godot headless smoke test exercises the timeline activation path. This verifies deterministic cue wiring, not visual polish or Android performance.


## Dedicated specialist workers

The workstation includes five callable evidence-producing specialists. Run these from the repository root:

```bash
python -m factory specialist-run --worker executive_producer
python -m factory specialist-run --worker research_analyst
python -m factory specialist-run --worker code_preflight
python -m factory specialist-run --worker safe_patcher
python -m factory specialist-run --worker audio_qa
python -m factory workers
```

They create reports under the selected episode's `specialist_reports/` folder and record verified output hashes in `episode.json`. The research worker does not invent current trends or citations; the safe patcher never edits source code; audio QA reports when human listening or compressed-audio inspection is still required. These workers do not publish or schedule. Every output remains `NOT_PUBLISHED` until the creator separately approves a specific release.


### Automated specialist execution in Episode E2E
The Episode End-to-End CI workflow now runs all five dedicated specialists against the generated test episode and verifies each report's file integrity and SHA-256 hash. Research remains explicitly source-audit-only without verified dated sources. Audio QA always retains a human-listening requirement. CI keeps the episode `DRAFT_ONLY / NOT_PUBLISHED`; worker execution does not grant creator approval or publish anything.
\n\n### Automatic specialist execution in every production run\nThe Command Center now automatically invokes the five dedicated specialists as their prerequisites become available: Research Analyst after Story; Executive Producer and Code Preflight after Script; Audio QA after Render; and Safe Patcher after technical QA. Their reports and SHA-256 evidence are saved in `episode.json`. Release-package preparation is blocked until all five specialist outputs are verified. The Episode E2E workflow verifies this automatic runtime path; it no longer manually invokes workers to simulate integration.\n\nResearch audits dated Roblox Developer Forum updates and loads `data/roblox_2027_trend_watchlist.json`, a dated official 2026 Roblox Replay baseline for role-play, mystery/survival, action/RPG, avatar/emote, family co-play and sports/music creative hypotheses. The watchlist is not a live ranking or a view guarantee; the report labels its scope and limitations. Technical QA validates MP4 streams, decoded audio peak, caption timing and narration alignment, while full playback and human review remain mandatory for animation quality, pronunciation, mix quality and caption readability. All outputs remain `DRAFT_ONLY / NOT_PUBLISHED`; no automatic upload, scheduling or publishing is enabled.\n

### Verified research and originality screening
Research Analyst retrieves dated official Roblox platform-update entries from the Roblox Developer Forum Updates RSS feed, validates the HTTPS host, publication date and source metadata, and records SHA-256 evidence. These are official platform-update sources, not proof of popularity or trends; the system must not invent trend claims. Candidate story premise, world theme and activity sequence are screened against approved Episode 1 and Episode 2 story references. Likely repeat concepts block release packaging. A distinct metadata result still requires human semantic review of the actual hero, world, course, camera, animation, audio and rights provenance. If the official feed is unavailable, research is marked unavailable rather than fabricated.


### Dated Roblox trend watchlist
The Research Analyst emits the official Replay publication date, source, creative signals and limitations into each research audit. Refresh current platform evidence before scripting; never treat popularity/search data as a guarantee of short-form views.

### Stable cloud render runner
The Episode 3 draft-render workflow uses Ubuntu 24.04 and installs only FFmpeg/Xvfb/font/Mesa dependencies with bounded apt retries and an 18-minute dependency-step ceiling, then verifies the tools before production. The first Ubuntu 24.04 preflight showed FFmpeg is not preinstalled, so the workflow installs it instead of assuming it exists. A successful preflight is not a rendered deliverable: the MP4, narration, captions, contact sheet, technical QA and human creator review must still pass. All outputs remain DRAFT_ONLY / NOT_PUBLISHED.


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

### Episode 4 trend-informed creative brief — January 2, 2027
The approved working concept is **7 Doors, 1 Safe Path!**: an original symbol-pattern guessing obby with harmless cartoon resets, a clear final pattern payoff, and the RCPH hero. The brief records the dated trend hypothesis and its limits, 40-second scene/narration/caption plan, original-IP boundaries, natural-motion requirements, and technical plus human QA gates. It is inspiration from broad “Guess the…” and obby formats only—not a copy of any game or creator and not a view guarantee. See `docs/EPISODE_04_7_DOORS_SAFE_PATH_CREATIVE_BRIEF.md`. Status remains DRAFT_ONLY / NOT_PUBLISHED; no publication or release approval is implied.


### Episode 4 — 7 Doors, 1 Safe Path!
Episode 4 now has a separate, original Godot course renderer for seven symbol gates, alternating circle/star clues, six platform transitions, harmless checkpoint bounce-back effects, and a cyan finish arch. The production path supports a 40-second vertical draft with the existing articulated RCPH hero, English neural narration, timed captions, original music/SFX, thumbnail draft and automated technical QA. The Episode 4 pipeline is isolated in `.github/workflows/episode4-seven-doors-e2e.yml`; its full unit suite and Episode 4 regression tests run before rendering. The output remains DRAFT_ONLY / NOT_PUBLISHED and requires full human playback, motion, audio, caption, originality and watermark review.


Episode 4 implementation is maintained as a separate draft PR until its dedicated render and QA gates complete.


### Episode 4 hero-readability correction — January 2, 2027
Review of the actual Episode 4 contact sheet found the hero silhouette and dark clothing underexposed against the navy course. The seven_doors lighting profile now raises ambient/key/fill illumination, adds portrait-distance fill reach, increases scene brightness and slightly reduces contrast without changing the established navy/purple/cyan palette or other episode themes. Regression assertions guard the Episode 4-only values. This is a targeted source correction: rerender and inspect new frames plus full-speed playback before claiming visual acceptance. Keep DRAFT_ONLY / NOT_PUBLISHED; human originality, motion, audio, caption and watermark review remain release gates.


### Episode 4 camera-side softbox pass — January 2, 2027
The first lighting correction was not sufficient in the reviewed contact sheet. Added an Episode 4-only camera-side neutral-cyan softbox, positioned to lift the hero's face, hands and RCPH chest mark against the navy course without changing other episode profiles. Regression tests guard its presence and intensity. This source change still requires a fresh full render and visual review; do not infer final readability from code or CI alone. DRAFT_ONLY / NOT_PUBLISHED.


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