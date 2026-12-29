# CI Preview 7A1D661 — Rejected

**Decision:** REJECTED — NOT FOR CREATOR REVIEW — NOT RELEASED  
**Commit under test:** `7a1d661`  
**Episode artifact:** `18157455534`  
**Workflow run:** `52549535440`  
**Episode ID:** `E20261229_151259_ab38`  
**Release state:** `DRAFT_ONLY / NOT_PUBLISHED`

## What passed

- Clean Codespaces workstation verification completed successfully.
- Python tests: 43 passed.
- Godot editor/headless smoke tests passed.
- Godot production-render workflow produced a 35-second, 720x1280, 18 FPS H.264 MP4 with AAC audio.
- Automated QA passed file presence, episode identity, stream metadata, duration, and caption-timing checks.

## Human visual review — rejected

Sampled actual MP4 frames at approximately 3s, 12s, and 25s.

- The new explorer/helmet elements are visible, but the hero does not clearly match the specified deep-sea explorer design: teal wetsuit, orange harness, oxygen pack, flippers, and distinct overall silhouette are not convincingly visible.
- The environment reads as a sparse dark-blue scene with basic block platforms and pillars. The underwater temple identity, coral/kelp scenery, and distinct world dressing are not sufficiently visible in the sampled frames.
- Some shots have obstructed/oversized foreground geometry that obscures the hero and course.

The automated checks do not validate visual uniqueness, environmental richness, hero design fidelity, continuity, narration pronunciation, or audio mix quality.

## Required remediation

1. Improve the Godot underwater temple scene with clearly visible coral/kelp, ancient temple architecture, varied route geometry, and distinct obstacles.
2. Make the Episode 2 hero visibly match the approved deep-sea explorer profile in multiple shots: diving helmet, curly hair detail, teal suit, orange harness, oxygen pack, aqua gloves, and flippers.
3. Fix camera framing and obstacle occlusion so the hero and route remain readable.
4. Rebuild from a clean workspace and inspect multiple actual MP4 frames before reconsidering creator review.

**No merge, public upload, scheduling, or release is authorized by this record.**
