# Approved Episode Visual Reference Set

The default QA gate reads `data/approved_episode_visual_references.json`.

## Current approved references

| Episode | GitHub Actions artifact | Samples |
|---|---:|---:|
| Episode 1 | `18147140674` | 10%, 30%, 50%, 70%, 90% |
| Episode 2 | `18158822051` | 10%, 30%, 50%, 70%, 90% |

These artifact IDs are the creator-approved preview versions recorded in the project history. The JSON stores 64-bit grayscale average hashes for five frames from each preview. The raw approved MP4s are retained in GitHub Actions artifacts; this checked-in manifest avoids committing large video files.

## How the gate uses them

- It samples the candidate MP4 at 10%, 30%, 50%, 70%, and 90% of its duration.
- It computes the same 64-bit grayscale average hash for each candidate frame.
- It compares each candidate frame against all ten approved reference hashes.
- A Hamming distance of 6 or less is flagged as possible visual reuse and blocks QA.
- Missing or invalid reference data and extraction errors also block QA.

## Limits

This is a near-duplicate screen, not a semantic vision model. A changed camera, recolor, crop, or redesigned scene may evade a pixel-hash check. A pixel-distinct result is still marked `PIXEL_DISTINCT_REQUIRES_SEMANTIC_REVIEW`; it is not an originality pass. Human review must compare hero identity, course geometry, obstacles, environment, camera composition, and victory area against prior episodes.

## Adding a future approved episode

Only after the creator explicitly approves a specific rendered MP4 version:
1. Preserve its exact GitHub Actions artifact ID and episode ID.
2. Extract five representative frames at the same sample fractions.
3. Compute 64-bit grayscale average hashes using the same 8×8 average-hash algorithm.
4. Append the five records to `data/approved_episode_visual_references.json`, retaining artifact provenance.
5. Run the unit-test matrix and verify the approved episode's own five samples are recognized as near-duplicates by the reference detector.

Do not add unapproved drafts or rejected previews to the reference set. Do not merge or publish as part of reference maintenance.
