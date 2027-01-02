# Episode 4 Creative Brief — 7 Doors, 1 Safe Path!
Date: 2027-01-02
Project: ROBLOX CHALLENGE PH
Status: DRAFT_ONLY / NOT_PUBLISHED

## Trend hypothesis (not a promise)
A dated third-party Roblox trend snapshot published Jan 1, 2027 reported the “Guess the …” title format as an early-growth theme (+28% vs its measured market over 24 hours), while Obby & Platformer remained a large active genre. A separate YouTube gaming trend tracker reported Roblox “Steal an Egg” as a current multi-channel topic. These are external snapshots, not official Roblox rankings, not channel-specific audience data, and not guarantees of reach. Episode 4 uses only the broad interactive guessing + obby structure; it does not copy any existing game, creator, map, character, visual asset, dialogue, or branded mechanic.

## Creative premise
RCPH hero enters an original floating “Seven Door Trial”. Each door displays a simple symbol clue. The hero must infer the safe symbol and cross a matching platform route. Wrong choices trigger harmless cartoon effects (a puff of cloud, a bounce-back pad, or a harmless reset to the checkpoint); no realistic danger, injury, or unsafe real-world challenge is depicted. The final reveal is that the correct route is encoded in the seven symbols seen along the path.

## Locked visual identity
- Vertical 9:16; original low-poly fantasy obstacle world.
- ROBLOX CHALLENGE PH branding in titles/metadata; hero clothing mark is RCPH only.
- Navy / purple / cyan / white; Bangers-style display titles.
- Hero remains large and readable; keep the RCPH chest mark unobstructed.
- Natural, fluid anticipation, take-off, flight, landing, turns and reactions; avoid robotic sliding or static airborne poses.
- Original geometry, symbols, lighting, music/SFX and choreography.

## 40-second scene plan
| Time | Visual action | Narration / on-screen caption |
|---|---|---|
| 0–3s | Fast push-in: seven floating doors; hero points to the route. | “SEVEN DOORS. ONLY ONE SAFE PATH!” |
| 3–8s | Three symbols illuminate; hero notices a repeating clue. | “Watch the symbols. The clue is right there!” |
| 8–14s | First choice: hero studies, commits, jumps; platform lights cyan. | “Circle, star… then circle. Follow the pattern!” |
| 14–20s | Two doors swap positions; hero pivots naturally and lands on the matching tile. | “Wait— they moved! Stay focused!” |
| 20–27s | Quick two-step sequence across moving platforms; clear full take-off and landing. | “Jump, turn, land! Keep the rhythm!” |
| 27–34s | Final door presents a new symbol combination; brief pause then decisive choice. | “Last door. Trust the pattern!” |
| 34–40s | Correct route lights up; hero reaches a bright finish arch; celebratory victory pose. | “We found it! Would you solve all seven?” |

## Production requirements
- English narration with natural pacing and no clipped phrases.
- Burned-in, synchronized, phone-readable captions; keep captions out of the hero's face/chest and key action.
- Original music bed and restrained, timed jump/reveal SFX; narration remains intelligible.
- Change meaningful visual beat every 3–4 seconds; show full hero and landing contact on jumps.
- 9:16 framing, no watermark, clear RCPH identity.
- Generate platform-specific title/description/caption, relevant hashtags, and YouTube tags only after the final cut is known.

## QA and release gates
Automated technical checks must verify MP4 decode, 720x1280 portrait dimensions, audio stream, narration/caption timing, file integrity and manifest hashes. Human review is still required for full-speed natural movement, hero scale and RCPH legibility, pronunciation, music/SFX balance, caption readability, watermark absence, semantic originality and rights provenance. A successful CI run is not a substitute for these checks.

Release state remains DRAFT_ONLY / NOT_PUBLISHED. No upload, scheduling, publication, merge or public release is authorized by this brief. Creator must review the exact final export and separately approve any release.


## Seven-beat production correction — January 2, 2027
The implementation previously compressed the approved seven-part story into five scenes. The production script is now aligned to seven distinct beats: hook, pattern scan, first crossing, gate shuffle, harmless checkpoint recovery, final sequence, and victory reveal. Each beat has a distinct activity and action direction; narration now has seven matching lines across the 40-second runtime. This is a source-level correction only. A fresh render, regression suite, motion review and full audio/caption inspection are mandatory before creator review. DRAFT_ONLY / NOT_PUBLISHED.

## January 2, 2027 — narration timing correction

The seven scene narration cues were shortened to concise, conversational English lines so the neural voice can fit each evenly allocated scene window without rushing. The exact approved cue text lives in `factory/departments.py`; the Episode 4 regression test checks the opening cue. Fresh CI render and audio/caption QA are required before review. Release remains `DRAFT_ONLY / NOT_PUBLISHED`.


### Episode 4 final-performance correction — 2027-01-02
The final six-second beat is now authored as one continuous finish performance: a landing settle, alternating celebratory arm waves, and a deliberate open-arm final hold. The hero no longer repeats the generic three-hop locomotion arc while the victory narration is playing. The ending receives the scene's normalized 0–1 progress rather than a short looping phase. Regression assertions cover the staged timing and the victory-specific hop suppression. This is a source-level improvement only; rerender and inspect the full-speed final six seconds for natural timing, framing and audio/caption sync. Keep DRAFT_ONLY / NOT_PUBLISHED.
