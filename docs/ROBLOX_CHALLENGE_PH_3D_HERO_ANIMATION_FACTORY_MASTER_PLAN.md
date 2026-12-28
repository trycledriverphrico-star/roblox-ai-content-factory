# ROBLOX CHALLENGE PH — 3D Hero Animation Factory

Status: **Blueprint committed; implementation and device testing not yet verified.**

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
- [ ] Obby prototype tested on Android.
- [ ] Camera and vertical pilot passed.
- [ ] Reusable episode generator passed.
- [ ] First release candidate approved.

**Current implementation note:** Stage 1 prototype source has been added under `godot/hero_factory_prototype/` without replacing the existing `godot/hero_world.gd` or renderer. It is code-created but not yet executed in the user's Godot Android app. **Next action:** import this isolated folder in Godot 4.8, run it, and report any parse/runtime issues before claiming the prototype works.
