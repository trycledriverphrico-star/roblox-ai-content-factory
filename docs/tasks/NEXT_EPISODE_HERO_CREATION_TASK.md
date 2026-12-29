# Mandatory Task — Fresh Hero Creation for Every New Episode

Status: REQUIRED / NOT YET IMPLEMENTED OR VERIFIED
Applies to: every episode after the approved Episode 1 baseline
Branch target: `feature/codespaces-dev-environment`

## Goal

At the end of each episode, the workstation must create a genuinely new episode-specific 3D hero instance for the next episode. It must not simply reuse the previous episode's rendered character, animation, pose sequence, scene, camera path, or obstacle layout.

## Identity lock — do not redesign the approved channel hero

The permanent creator-approved ROBLOX CHALLENGE PH hero identity remains the source of truth:
- dark cap with side locks;
- approved face and skin tone;
- established body proportions and silhouette;
- blue sports shirt with complete ROBLOX / CHALLENGE PH chest branding and cyan accents;
- navy shorts and exposed skin-tone lower legs;
- navy sneakers with cyan soles.

Use `godot/hero_factory_prototype/hero_profile.json` as the machine-readable identity contract. Keep the same recognizable hero identity across episodes. A "new hero" means a freshly instantiated and freshly animated 3D character for that episode—not an unrelated replacement character and not a recolored copy.

## Required visual reference

Use the clean reference still extracted and visually verified from the exact creator-approved Episode 1 preview:
- GitHub Actions run: `52525943396`
- Artifact ID: `18147140674`
- Source MP4 inside artifact: `E20261229_130059_023e_can_you_beat_this_obby/renders/final/ROBLOX_CHALLENGE_PH_FINAL.mp4`
- Extracted still timestamp: `00:00:10.000`
- Verified local reference file: `approved_hero_reference.png` (720x1280 PNG; extracted from the approved MP4, not a branding-kit collage)

Repository destination required: `docs/references/approved_episode1_hero_reference.png` with sidecar `docs/references/approved_episode1_hero_reference.json`. The PNG has been extracted and visually checked in this work session; it is not yet committed into the repository because the available GitHub file-write connector only accepts UTF-8 text files. Do not mark the reference integration complete until the binary PNG is present at the repository destination and its SHA-256 is recorded. The task must stop as BLOCKED if that exact reference file cannot be materialized by the workstation.

Important:
- Do NOT use the old social branding kit avatars (headphones + black hoodie) as the character reference; they do not match the currently approved blue-shirt/dark-cap hero.
- Do NOT use a random Roblox avatar, stock image, or a third-party creator's avatar as a replacement.
- The approved still is a visual identity reference only. Recreate original geometry/materials; do not copy proprietary Roblox assets or another creator's avatar.
- If the approved preview cannot be accessed or the reference image is missing, stop the hero-generation task and report BLOCKED. Do not silently substitute another image.

## Per-episode generation task

For every new episode, the orchestrator must:
1. Read and validate the locked hero profile and approved reference image.
2. Create a new episode-scoped hero scene/node instance with a unique instance ID and generation record.
3. Generate a new action/pose timeline from that episode's story beats (not a fixed default timeline).
4. Generate episode-specific animation timing and transitions: anticipation, takeoff, airborne pose, landing/recovery, reactions, and victory or ending action as appropriate.
5. Generate new environment/obstacle interactions and camera blocking that fit the story.
6. Record hashes/IDs for the profile, reference image, story, animation timeline, and scene plan.
7. Pass the new scene and timeline into the actual Godot renderer.
8. Capture evidence from the rendered frames proving that the current episode ID and new hero instance are present.
9. Assemble the MP4 from the current render only. Previous episode MP4s and character footage must never be used as the visual source for a new episode.

## Anti-reuse validation (hard failure)

Fail the build if any of these are true:
- current hero instance ID is missing or equals a prior episode's instance ID;
- current episode ID is absent from the rendered scene metadata;
- animation timeline is missing, identical to the prior episode without an explicit reviewed reason, or not consumed by Godot;
- scene action/pose sequence is just the prior episode's sequence;
- output render hashes match a previous episode's render;
- the final MP4 contains previous-episode footage or fails to show the new story-driven actions;
- reference image is missing, invalid, or mismatched to the approved identity.

A different seed or JSON ID alone is NOT proof of a new hero creation. Tests must inspect the actual generated scene/timeline and rendered output evidence.

## Required automated tests

- Two consecutive episode fixtures create distinct hero instances and distinct episode-driven animation timelines.
- Same approved identity fields and reference-image hash remain locked across episodes.
- Different story beats produce different action timelines and animation event sequences.
- Godot runtime confirms it loaded the current episode ID, hero instance ID, and animation timeline.
- Render evidence/metadata records the current instance ID and episode ID.
- Regression test rejects reuse of a prior MP4/render or stale scene.
- End-to-end Episode 2 test proves the MP4 visibly contains the new Episode 2 actions and environment, not Episode 1 footage.

## Completion criteria

Do not mark this task complete because JSON files exist or CI exits successfully. Completion requires:
- reference image verified;
- actual fresh hero instance created;
- new story-driven animation visibly rendered;
- anti-reuse tests pass;
- Episode 2 MP4 inspected frame-by-frame and played end-to-end;
- creator reviews the MP4 on Android.

No merge to main, public release, or social publishing is authorized by this task.
