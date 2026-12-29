# 3D Hero Factory — Stage 1 Prototype

This is an isolated Godot 4.x prototype. It does **not** overwrite `godot/hero_world.gd` or the existing video renderer.

## What it contains
- Original procedural blocky hero.
- Hierarchical pivot rig: torso, head, shoulders, elbows, hips, and knees.
- Readable jump takeoff, airborne tuck, and landing poses.
- Five landing decks over a lava field and a finish gate.
- Follow camera and lightweight materials.

## Open on Android
1. Open Godot 4.8.
2. Choose **Import**.
3. Select this folder's `project.godot`.
4. Let the project import, then press Play.

## Test checklist
- [ ] Project opens without parse errors.
- [ ] Hero appears upright and fully in frame.
- [ ] Arms and legs articulate at the pivots.
- [ ] Each jump has a visible takeoff, airtime, and landing.
- [ ] Hero lands centered on each platform.
- [ ] Camera stays upright and keeps the next platform visible.
- [ ] No unexpected clipping, flicker, or frame stalls on the Android device.

## Known prototype limits
This is a scripted animation prototype, not yet a physics-driven game controller. It has no audio, captions, or MP4 export yet. Those are later stages after the hero and camera pass on-device.

The scene uses procedural meshes and built-in materials; no paid assets are required.


## Automated smoke test

GitHub Actions runs Godot 4.8 headlessly to import/parse this prototype and start it for a short smoke run. This catches many GDScript and scene startup errors before Android testing. A green CI run is not a substitute for the Android checklist above: verify the full jump route, camera framing, lava visibility, and sustained playback on the target phone.
