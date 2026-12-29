# Mandatory Task — New Original Hero for Every Episode

Status: REQUIRED / IMPLEMENTATION AND VISUAL VERIFICATION PENDING
Applies to: every episode, beginning with Episode 2
Branch target: `feature/codespaces-dev-environment`

## Creative direction — changing characters, consistent channel identity

Every new episode must introduce a **different, newly designed original hero character**. Do not keep reusing the Episode 1 hero as the on-screen character, and do not merely recolor, rename, or change accessories on the previous hero.

The channel identity must remain recognizable even as the hero changes:
- a warm, confident, positive signature smile;
- an upbeat, brave, playful, determined success/goal-reaching aura;
- family-friendly expressions, movement, and storytelling;
- consistent ROBLOX CHALLENGE PH branding: navy / purple / cyan / white, `ROBLOX CHALLENGE PH`, and `PLAY • JUMP • WIN`;
- consistent quality bar for 3D animation, lighting, sound, narration, captions, and vertical 9:16 presentation.

The smile and success spirit are **style traits**, not a requirement to duplicate the same face. Each hero must have a distinct face, hair/headwear, silhouette, outfit, colors, and character details while remaining within the channel's positive tone and visual brand.

## Reference-image rules

Use two kinds of reference material:

1. **Channel quality reference:** the approved Episode 1 hero still, extracted from the exact approved preview:
   - GitHub Actions run: `52525943396`
   - Artifact ID: `18147140674`
   - Source MP4: `E20261229_130059_023e_can_you_beat_this_obby/renders/final/ROBLOX_CHALLENGE_PH_FINAL.mp4`
   - Extracted still timestamp: `00:00:10.000`
   - Verified local file: `approved_hero_reference.png` (720x1280)
   - Repository target: `docs/references/approved_episode1_hero_reference.png`
   - Sidecar: `docs/references/approved_episode1_hero_reference.json`

   This still is a **channel quality/style reference only**, not a permanent character identity lock. The PNG has been extracted and visually checked, but is not yet committed to the repository. Do not mark reference integration complete until the binary PNG is committed at the target path and its SHA-256 is recorded.

2. **Episode-specific Roblox-platform inspiration:** for each episode, collect or use suitable visual references for the requested game genre, obby theme, character archetype, costume theme, and environment. Use these references to guide original character concepts and game-world styling. Prefer official Roblox platform/game references where available. Record source URLs, creator/game attribution, and retrieval date in the episode's reference manifest.

   Do not copy another creator's exact avatar, distinctive outfit, UGC item, logo, game map, or proprietary asset. Do not present a copied avatar as original. Build a distinct original character and environment inspired by broad visual ideas. If a reference cannot be accessed or its rights/status are unclear, use it only as high-level inspiration or exclude it.

Do not use the old channel branding-kit avatars (headphones + black hoodie) as the default hero. They are not the approved Episode 1 hero and must not become a repeated template.

## Per-episode character generation

For each episode, the orchestrator must:
1. Read the channel style guide and the Episode 1 approved still as a quality reference, not as a character template.
2. Read the current episode story, theme, setting, and target emotion.
3. Gather and record suitable Roblox-platform inspiration references for that episode.
4. Generate a new original character concept with a distinct face, hair/headwear, silhouette, outfit, palette, and character details.
5. Run a similarity/reuse check against prior episode hero designs. Reject near-duplicates, recolors, accessory swaps, or reused meshes/material combinations that make the new character essentially the same.
6. Preserve the signature positive smile/confident expression and channel success aura without cloning the prior hero's face.
7. Create a fresh episode-scoped 3D character scene/instance with a unique ID and asset-generation manifest.
8. Generate new story-driven poses, animation events, interactions, camera blocking, obby environment, and obstacle layout for the episode.
9. Pass the newly generated character, scene, and animation timeline into the actual Godot renderer.
10. Record hashes/IDs for story, references, character concept, generated assets, scene, timeline, and final render.
11. Assemble the MP4 only from the current episode render. Never use the previous episode's MP4 or footage as the next episode's visual source.

## Anti-reuse and quality validation (hard failure)

Fail the build if:
- the current episode has no newly generated original hero design;
- the hero is a recolor, rename, accessory swap, or near-duplicate of a previous episode's hero;
- the episode reuses a prior hero mesh/scene as its main character without a clearly documented, approved reason;
- the positive smile/success tone or channel branding is missing;
- Roblox reference provenance is absent, or an exact third-party avatar/asset is copied;
- Godot did not load the current episode's generated character and story-driven timeline;
- action/pose timeline or environment is merely reused from the prior episode;
- current episode ID, hero ID, or render evidence is missing;
- stale footage or a previous episode MP4 appears in the new output;
- final render does not visibly show the new hero performing this episode's unique story actions.

A different random seed, JSON ID, or filename alone is NOT proof of a newly designed hero.

## Required automated and visual tests

- Consecutive episode fixtures generate visibly distinct hero designs, not just different IDs.
- The channel smile/positive-success style and brand palette remain consistent.
- Roblox reference sources and attribution are recorded per episode.
- Reuse/similarity validation rejects cloned, recolored, or accessory-swapped heroes.
- Different stories produce different character actions, animation timelines, environments, and camera plans.
- Godot runtime confirms it loaded the current episode ID, newly generated hero ID, and timeline.
- Render evidence records the current episode and hero IDs.
- Regression tests reject stale scene/render/MP4 reuse.
- Episode 2 end-to-end MP4 is inspected frame-by-frame and played end-to-end to prove the new hero and story are visible.

## Completion criteria

Do not mark complete because JSON files exist or CI passes. Completion requires:
- approved Episode 1 style reference committed and hashed;
- Episode 2 Roblox inspiration references recorded;
- a genuinely distinct original Episode 2 hero generated;
- the positive smile and channel success aura retained;
- new hero, animation, and environment visibly rendered by Godot;
- anti-reuse tests pass;
- Episode 2 MP4 inspected and played end-to-end;
- creator reviews the MP4 on Android.

No merge to main, public release, or social publishing is authorized by this task.


## Mandatory per-episode world and platform redesign — worker reference

**A new hero must arrive in a genuinely new game level.** Changing the hero while reusing the same platform course and scenery is not acceptable; it makes consecutive videos feel like the same gameplay with a character swap.

For every episode, the worker/orchestrator must design and render a distinct level identity, including:
- a new platform/route layout and traversal pattern (not the same floating-platform path with cosmetic edits);
- new obstacle types, placements, spacing, and challenge mechanics;
- a different environment/theme with clearly changed surroundings, background landmarks, props, and atmosphere;
- episode-specific lighting, sky/underwater/cavern/city setting, color treatment, and camera composition;
- story-driven interactions and a finish/victory area that belong to that level.

Examples of distinct level directions include a cloud-island sky course, a volcanic lava cavern, a neon city rooftop route, or underwater ruins. These are examples only; the worker must choose a fitting original theme for each episode rather than repeating this list mechanically.

**Do not count these as a new level:** recoloring the old platforms, moving a few obstacles, changing only the background image, changing the hero only, or assigning a new episode ID to the same scene. The underlying playable route, platform geometry, obstacle design, and environment composition must be meaningfully different.

### Level anti-reuse validation (hard failure)

Fail the episode build if:
- platform geometry/layout or traversal route is copied from the previous episode with only superficial changes;
- the same obstacle course is reused with different colors or textures;
- the environment/background is effectively the same scene with minor prop swaps;
- the new hero is placed into a recycled level without a story-approved reason;
- the rendered MP4 does not visibly prove the new level through multiple shots/frames.

The worker must compare the new episode's level plan and rendered evidence against the previous episode, record distinct level/theme/layout identifiers, and verify that both the hero **and** the world are new in the actual MP4. Keep channel branding and production quality consistent, but make the game world itself feel like a fresh game/level every episode.
