# CI Preview Review — REJECTED

- Workflow run: 52547257712
- Artifact: 18155244062
- Commit: 19e2e03b7cd9e123e54f93341ef7862ede51b039
- Episode workspace: E20261229_150111_e408
- Review state: REJECTED — NOT FOR CREATOR REVIEW — NOT RELEASED
- Publishing state: NOT_PUBLISHED

## Findings from the actual MP4

The CI artifact passed technical checks for a 35-second 720x1280 H.264/AAC MP4 with audio and timed captions. Those checks do not establish episode uniqueness.

Inspection of an extracted frame from the actual MP4 shows the familiar Episode 1 hero silhouette and outfit: dark cap, dark side hair, blue branded shirt with cyan chest panel, navy shorts and cyan-accent shoes. The visible environment also repeats the bright block-tree scenery, floating square platforms and lava channel. The narration/caption explicitly refers to platforms shifting above lava.

This is a repeat of the Episode 1 hero/course identity, not a genuinely new Episode 2 hero and world. The separately updated underwater renderer is not the renderer used by this Godot end-to-end workflow. The Godot project still constructs the lava/floating-platform course and the prior cap/blue-shirt hero geometry.

## Required correction before another preview

1. Make the Godot production renderer load an episode-specific world profile and build a genuinely different 3D route/environment from it.
2. Make the Godot hero geometry/headwear/outfit genuinely follow the episode-specific hero profile; palette changes alone do not qualify.
3. Feed the episode-specific world/hero identity through the normal workstation task pipeline, not a disconnected demo renderer.
4. Add automated checks that inspect the production scene/profile and sampled rendered frames for forbidden prior-episode reuse.
5. Rebuild from a clean workspace and inspect the actual MP4 before marking it ready for creator review.

Do not merge, upload, schedule, or publish this artifact. Episode 1 approvals do not apply to this preview.
