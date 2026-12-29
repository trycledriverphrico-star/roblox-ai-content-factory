# ROBLOX CHALLENGE PH — Permanent Original Hero Character Standard

Status: **USER-APPROVED PROJECT-WIDE CHARACTER DIRECTION — 2026-12-29**

This standard applies to every final ROBLOX CHALLENGE PH project output: Episode 1, all later episodes, trailers, Shorts, teasers, thumbnails that depict the hero, and any reusable 3D scenes or promotional renders. It is not a one-episode experiment.

## 1. Approved character direction

Use one consistent, original Roblox-inspired block-style hero. The design should be immediately recognizable as a friendly block-avatar character, while remaining original and not copying Roblox's official avatar, proprietary assets, or any specific game character.

Preserve across every project:
- The same block-style head, torso, arms, hands, legs, feet, and overall proportions.
- The same face design and facial placement.
- The same hair/head silhouette, clothing design, and accessories.
- The same approved material palette, color values, and surface finish.
- The same rig hierarchy, joint pivots, and animation proportions.
- The same scale relative to platforms, obstacles, props, and camera framing.

Do not randomly redesign, recolor, resize, or replace the hero between episodes. A deliberate character redesign requires a new creator approval and a documented version change.

## 2. Animation and performance identity

Reuse the same character rig and animation library for idle, walk, run, jump takeoff, airborne/fall, landing/recovery, stumble, and victory. Animation must communicate anticipation, clear airtime, grounded landing, and purposeful follow-through. Blend transitions; avoid pose snapping, broken joints, floating feet, sliding, and clipping.

The character must be clearly visible and performing the story action. Do not substitute static title cards, text-only scenes, or a distant/unreadable avatar for the actual 3D hero.

## 3. Shared cinematic world and presentation

Use the project-wide `cinematic_obby_v1` target from the Master Plan:
- Deep navy/purple world, cyan highlights, white readable text, and orange/red/yellow lava glow.
- Floating platforms with depth and perspective above a wide, continuous animated lava sea.
- A readable finish gate/portal and uncluttered background.
- Clear key/fill/rim lighting that separates the hero from the world.
- Smooth tracking/three-quarter camera views that keep the hero and next landing area visible.
- Phone-safe 9:16 composition, readable captions, and no debug/beat labels or watermarks.

Default master: 9:16, 720x1280, 18 FPS, 35 seconds unless an episode brief explicitly approves a different format.

## 4. Audio identity

Keep the approved female English neural narrator default, `en-US-AriaNeural`, using the current relaxed rate. Use concise natural narration, synced phrase captions, and a balanced original/cleared music and SFX mix. If neural TTS is unavailable, fail clearly; do not silently switch to robotic speech.

## 5. Reuse rule

Every episode and final project must inherit the same versioned hero identity and presentation profile. Only story, obstacles, level layout, camera shot timing, and episode-specific props may vary. Any approved one-off visual override must be recorded in that episode's manifest and must not silently change the permanent hero.

## 6. Release and verification boundary

This document records the creator's approval of the character direction. It does **not** claim that every cinematic feature is already implemented or that any unreviewed render is final. A project is final only after its own full render passes technical QA, visual and full-audio review, Android playback, and explicit creator approval. Keep public publishing disabled until the actual final video and destination details are approved.

## 7. Implementation follow-through

The current Godot prototype already contains an original procedural block-style hero and a reusable motion-state foundation. The next implementation work is to centralize the approved hero dimensions/materials/identity into a reusable versioned profile and have every scene/episode consume that same profile, then improve rigged animation, camera, lighting, and cinematic world presentation. CI tests must assert that episode configurations inherit the same profile and stable hero identity. Human visual review remains required for appearance and motion quality.


## 8. Creator-approved preview skin lock — 2026-12-29

The creator explicitly approved the hero skin shown in the Episode 1 CI visual-review preview on 2026-12-29 and instructed that this same hero be used across the project. Treat that visible preview appearance as the approved baseline skin for ROBLOX CHALLENGE PH.

- Preserve the preview hero's recognizable face, hair, block proportions, clothing, accessories, and color/material treatment.
- Future episodes must reuse this same skin; do not invent a replacement avatar or apply an unapproved skin variation.
- New animation poses, camera angles, lighting, and environment changes are allowed only when they do not alter the hero's underlying identity/skin.
- If an implementation change is needed for technical reasons, match the approved preview skin as closely as possible and compare a fresh render against the approved preview before asking the creator to approve any visible redesign.
- This approval is limited to the hero skin/design. It is not approval of the complete episode video, narration/audio mix, final release master, or public publishing.


## 9. Shared profile implementation — 2026-12-29

The Godot prototype now reads the creator-approved hero identity from `godot/hero_factory_prototype/hero_profile.json` before building the character. The profile is versioned (`profile_id=roblox_challenge_ph_hero`, `version=1`) and records the approved skin colors, key head/torso dimensions, face/hair/outfit identity, rig root/pivot names, supported animation states, and no-unapproved-variant constraints.

The character builder consumes the shared profile for its shirt, skin, pants, hair, face-detail, cyan-accent, shoulder-trim colors and the head/torso dimensions. Episode-specific scenes should reference this same profile; they must not define replacement hero colors or proportions. This is the first profile-backed implementation step, not proof that every future scene has already been migrated or that visual fidelity has passed human review.


## 10. 97% original-hero quality lock and final-workstation gate — 2026-12-29

The creator has clarified that the target for the final workstation is the earlier original ROBLOX CHALLENGE PH hero they described as approximately **97% matching the intended design**. This earlier high-quality hero is the visual reference to preserve; do not treat a later lower-quality or visibly different procedural approximation as an acceptable replacement.

Permanent requirements:
- Recover and use the exact earlier approved/high-match hero source or scene as the source of truth wherever it is available. Do not redesign the character from memory or substitute a generic block avatar.
- Preserve the approved face, cap/hair silhouette, skin tone, head/body proportions, outfit, chest branding, material finish, and overall recognizable appearance. The shared profile remains the identity lock, not permission to simplify the model.
- Keep the existing high-quality 3D modeling, lighting, materials, camera presentation, animation timing, and polished motion. Improvements may refine quality; they must not reduce fidelity or regress to a basic/low-detail model.
- Keep the approved blue branded shirt, cyan accents, navy athletic shorts, skin-tone lower legs, navy sneakers with cyan soles, and readable two-line ROBLOX / CHALLENGE PH chest logo.
- Reuse the same hero across the final workstation, every episode, previews, and future factory outputs. Episode-specific poses and motion may change; character identity and visual quality may not.
- A low-quality fallback, placeholder, software-only avatar, or visibly different hero must never be labelled or delivered as the final visual output. If the required high-quality hero renderer or source asset is unavailable, fail/mark the final render as blocked rather than silently falling back.
- Keep automated technical tests separate from the creator-facing final render. A green CI result does not override a visible mismatch or creator review.
- Before declaring the workstation complete, compare a fresh full-quality render against the earlier approximately 97% reference, inspect it on Android, and obtain the creator's explicit approval. Do not claim a visual match without that comparison.

Implementation note: the repository contains a Godot procedural hero prototype and a profile-backed identity lock. These are useful reusable components, but they are not automatically proof that the exact earlier 97% reference has been recovered. The source/reference comparison remains an open verification task until the earlier hero is identified and a matching final-workstation render is reviewed.

## 11. Fail-closed production enforcement — 2026-12-29

The workstation must not silently deliver a lower-fidelity software-rendered avatar as the final hero video.

- Asset packaging now requires the shared `hero_profile.json` alongside the Godot project and hero script, and validates the approved profile ID, version, identity fields, and core color fields.
- The episode asset manifest records the exact hero profile ID/version.
- Strict final-quality mode is enabled with `FACTORY_REQUIRE_APPROVED_HERO=1`. In this mode, only `FACTORY_RENDER_ENGINE=godot` is accepted; software and auto fallback are rejected.
- The Godot scene stops with a non-zero exit when the approved profile is missing or invalid, rather than silently using default identity values.
- The Episode End-to-End workflow enables strict mode and checks that the packaged profile is the approved `roblox_challenge_ph_hero`.
- The old standalone Episode 1 renderer workflow is blocked from generating or uploading a misleading final artifact. It is not an approved final-production path.

Strict production command:

```bash
FACTORY_RENDER_ENGINE=godot FACTORY_REQUIRE_APPROVED_HERO=1 python -m factory run --max-tasks 12
```

This is a technical non-regression safeguard, not proof that the current procedural hero is identical to the earlier approximately 97% reference. That exact image/source has not yet been recovered and matched. Keep the visual-fidelity gate open until the reference is identified, a fresh full render is compared against it, and the creator approves Android playback. CI success does not authorize release, merge, or public publishing.


## 12. Dark-cap hero visual direction, victory expression, and color harmony — 2026-12-29

The creator confirmed the dark-cap visual direction and requested a successful, smiling victory expression after completing an obstacle/block. Apply these as refinements to the already-approved original hero, not as a replacement character.

- Visual reference direction: dark backward cap; minimalist friendly face; blue shirt; dark lower outfit; blocky Roblox-inspired proportions; polished stylized 3D finish. Website/player-avatar imagery is inspiration only and must not be copied or treated as the creator's original hero source.
- Preserve the existing identity lock: approved face and skin tone, dark cap with side locks, original proportions/silhouette, blue branded shirt with the full two-line ROBLOX / CHALLENGE PH chest mark, navy shorts, exposed skin-tone lower legs, and navy sneakers with cyan soles.
- Victory-only expression after successfully completing an obstacle: broaden the existing smile, show a subtle upper-teeth strip, lift brows slightly, and pair with the existing restrained victory bounce. Do not permanently alter the neutral face or change identity.
- Color harmony is a scene-wide requirement: maintain readable separation between the blue/cyan hero and the environment while balancing green floating islands/terrain, blue sky/clouds, cyan platform accents, purple rim light, and warm lava/finish highlights. Avoid clipped highlights, washed-out skin, oversaturated cyan, muddy navy, or a hero that looks pasted onto the background.
- Keep the cinematic 3D material response, soft key/fill/rim lighting, grounded shadows, natural rig articulation, and readable face/logo at phone size. Review the full frame and hero/environment balance, not only the avatar close-up.
- Acceptance remains blocked until a fresh full-quality Godot render is compared against the exact earlier high-match hero source and the creator approves playback on Android. The exact earlier ~97% source image is still not recovered; these web-style reference traits do not prove exact recovery or authorize a redesign.


## 13. Episode-specific hero and world rule — creator's latest instruction (2026-12-29)

**This section supersedes any earlier wording in this document that says the same hero skin, face, hair, outfit, or level must be reused across every episode.** The creator's latest explicit instruction is:

- Episode 1's approved hero is a quality/style reference only.
- Starting with Episode 2, every episode must use a genuinely new original hero. Change the face, hair/headwear, silhouette, outfit, colors, and character details. A recolor, accessory swap, or minor face edit is not a new hero.
- Preserve only the channel identity: a friendly/confident smile, positive energy, success aura, and the ROBLOX CHALLENGE PH brand/presentation quality.
- Every episode must also use a genuinely new level and environment. Change the route geometry and traversal pattern, platform shapes/placement/elevation, obstacle mechanics and placement, environment theme, background landmarks/props, lighting/atmosphere, camera composition, and finish/victory area.
- Never reuse the prior episode's route or scenery with cosmetic changes. A new hero placed into the old course is a failed episode.
- Both the new hero and the new world must be visibly present in the rendered MP4 across multiple shots. Metadata, IDs, filenames, JSON plans, and CI success alone are not evidence.
- Compare the current episode against the previous episode's actual rendered frames and scene/level manifests. Any meaningful similarity/reuse in hero identity or course layout must block the render for creator review.
- Episode 1 remains unchanged and approved only as its exact previously reviewed preview. Do not replace or overwrite that file.

**Release gate:** Any render that repeats the old hero face or the old floating-platform/lava route is marked REJECTED — NOT FOR CREATOR REVIEW. Keep the project DRAFT_ONLY / NOT_PUBLISHED. No merge to main and no public posting without separate explicit approval.
