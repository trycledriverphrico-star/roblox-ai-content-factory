import json
import tempfile
import unittest
import wave
import struct
from pathlib import Path

from factory.departments import _story_data, run_story, run_script, run_release, run_thumbnail, run_audio


class Episode4SevenDoorsTests(unittest.TestCase):
    def setUp(self):
        self.manifest = {
            "episode_id": "E20270102_000000_e4a4",
            "episode_number": 4,
            "title": "7 Doors, 1 Safe Path!",
            "world_theme": "seven_doors",
            "brief": {
                "duration_seconds": 40,
                "language": "English",
                "platforms": ["youtube", "facebook"],
                "world_theme": "seven_doors",
            },
        }

    def test_seven_doors_world_has_layered_hall_scenery_outside_route(self):
        source = (Path(__file__).resolve().parents[1] / "godot/hero_factory_prototype/hero_factory.gd").read_text(encoding="utf-8")
        self.assertIn("SevenDoorsHallPillar_%02d_%s", source)
        self.assertIn("SevenDoorsHallArchTop_%02d", source)
        self.assertIn("SevenDoorsSkylineTower_%02d", source)
        self.assertIn("SevenDoorsSkylineBeacon_%02d", source)
        self.assertIn("SevenDoorsLantern_%02d", source)
        self.assertIn("var pillar_z: float = side * 8.2", source)
        self.assertIn("var arch_z := 12.0", source)

    def test_episode4_camera_uses_bounded_continuous_parallax(self):
        source = (Path(__file__).resolve().parents[1] / "godot/hero_factory_prototype/hero_factory.gd").read_text(encoding="utf-8")
        self.assertIn("var orbit_angle := sin(progress * PI) * 0.055", source)
        self.assertIn("sin(elapsed * 0.32 + float(scene_number)) * 0.018", source)
        self.assertIn("seven_doors_offset = seven_doors_offset.rotated(Vector3.UP, orbit_angle)", source)
        self.assertIn("seven_doors_offset.y += sin(elapsed * 0.72", source)
        self.assertIn("camera.global_position = camera.global_position.lerp(seven_doors_focus + seven_doors_offset", source)

    def test_episode4_has_distinct_seven_door_world_and_safe_pattern(self):
        story = _story_data(self.manifest)
        self.assertEqual(story["world_theme"], "seven_doors")
        self.assertEqual(story["duration_seconds"], 40)
        self.assertEqual(len(story["scene_beats"]), 7)
        self.assertEqual(len({beat["activity"] for beat in story["scene_beats"]}), 7)
        self.assertIn("airborne arc", story["scene_beats"][2]["action"])
        self.assertIn("checkpoint", story["scene_beats"][4]["id"])
        self.assertIn("seven original floating gates", story["premise"].lower())
        self.assertIn("harmless cartoon", story["premise"].lower())
        self.assertNotIn("lava", story["premise"].lower())
        self.assertNotIn("underwater", story["premise"].lower())
        self.assertNotIn("sky island", story["premise"].lower())

    def test_episode4_script_has_seven_timed_beats_and_original_narration(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            run_story(folder, self.manifest)
            run_script(folder, self.manifest)
            script = json.loads((folder / "script" / "script.json").read_text())
        self.assertEqual(script["duration_seconds"], 40)
        self.assertEqual(len(script["scenes"]), 7)
        self.assertEqual(script["scenes"][0]["start_seconds"], 0)
        self.assertEqual(script["scenes"][-1]["end_seconds"], 40)
        self.assertEqual([scene["beat_id"] for scene in script["scenes"]], [beat["id"] for beat in _story_data(self.manifest)["scene_beats"]])
        self.assertEqual(script["scenes"][0]["narration"],
                         "Seven doors. Find the path!")
        self.assertEqual(script["scenes"][-1]["end_seconds"], 40)
        self.assertEqual("Solved! Safe path found! Did you spot the pattern?", script["scenes"][-1]["narration"])
        self.assertTrue(all(scene["caption"] == scene["narration"] for scene in script["scenes"]))

    def test_episode4_thumbnail_includes_the_original_rcph_hero(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            run_story(folder, self.manifest)
            outputs = run_thumbnail(folder, self.manifest)
            svg = (folder / "thumbnail" / "thumbnail_concept.svg").read_text()
            png = folder / "thumbnail" / "thumbnail_preview.png"
            self.assertIn("RCPH", svg)
            self.assertIn("RCPH Pathfinder", _story_data(self.manifest)["characters"][0]["name"])
            self.assertIn("thumbnail/thumbnail_preview.png", outputs)
            self.assertTrue(png.is_file())
            self.assertGreater(png.stat().st_size, 10000)

    def test_episode4_refuses_unapproved_or_unknown_worlds(self):
        invalid = dict(self.manifest, world_theme="sky_fortress")
        with self.assertRaises(ValueError):
            _story_data(invalid)
        later = dict(self.manifest, episode_number=5)
        with self.assertRaises(ValueError):
            _story_data(later)

    def test_episode4_audio_generates_non_silent_sfx_for_all_seven_beats(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            run_story(folder, self.manifest)
            run_script(folder, self.manifest)
            outputs = run_audio(folder, self.manifest)
            sfx_path = folder / "audio" / "jump_and_reveal_sfx.wav"
            with wave.open(str(sfx_path), "rb") as audio:
                self.assertEqual(audio.getframerate(), 22050)
                samples = struct.unpack("<" + "h" * audio.getnframes(), audio.readframes(audio.getnframes()))
            self.assertGreater(max(abs(sample) for sample in samples), 32,
                               "Episode 4 SFX must contain audible samples, not a silent placeholder.")
            audio_manifest = json.loads((folder / "audio" / "audio_manifest.json").read_text())
            self.assertEqual(len(audio_manifest["cue_times_seconds"]), 7)
            self.assertIn("audio/jump_and_reveal_sfx.wav", outputs)

    def test_godot_renderer_has_separate_episode4_course_and_profile_gate(self):
        source = Path("godot/hero_factory_prototype/hero_factory.gd").read_text()
        self.assertIn('if theme == "seven_doors":', source)
        self.assertIn("func _build_seven_doors_course() -> void:", source)
        self.assertIn('"seven_doors"]', source)
        self.assertIn("SevenDoorGate_", source)
        self.assertIn("SafePathFinishHeader", source)
        self.assertIn("1.55 if seven_doors else 0.88", source)
        self.assertIn("0.98 if seven_doors else 1.08", source)
        self.assertIn("Color(0.82, 0.87, 0.96) if seven_doors", source)
        self.assertIn("1.16 if seven_doors else 1.04", source)
        self.assertIn("1.65 if seven_doors else 1.35", source)
        self.assertIn("SevenDoorsHeroFrontSoftbox", source)
        self.assertIn("hero_front_softbox.light_energy = 2.6", source)
        self.assertIn("hero_front_softbox.omni_range = 18.0", source)
        self.assertIn("hero.add_child(hero_front_softbox)", source)
        self.assertIn("door_root.position = point + Vector3(0.0, 0.0, 2.8)", source)
        self.assertIn('finish + Vector3(-4.0, 1.45, 0.0)', source)
        self.assertIn('finish + Vector3(-1.6, 1.45, 0.0)', source)
        self.assertIn('finish + Vector3(-2.8, 3.0, 0.0)', source)
        self.assertIn('var seven_doors_world := str(world_profile.get("theme", "")) == "seven_doors"', source)
        self.assertIn("channel_logo.font_size = 72", source)
        self.assertIn("channel_logo.pixel_size = 0.0040", source)
        self.assertIn("channel_logo.outline_size = 7", source)
        self.assertIn("var shot_fov := 49.0", source)
        for fov in ("56.0", "42.0", "47.0", "50.0", "52.0", "57.0", "46.0"):
            self.assertIn("shot_fov = " + fov, source)
        self.assertIn("shot_fov = lerpf(48.0, 44.0, victory_progress)", source)
        self.assertIn("Vector3(6.4, 3.9, -5.4)", source)
        self.assertIn("Vector3(-3.5, 2.25, -2.9)", source)
        self.assertIn("Vector3(-4.4, 1.65, -3.5)", source)
        self.assertIn("Vector3(4.6, 2.7, -3.7)", source)
        self.assertIn("Vector3(-5.2, 3.0, -4.2)", source)
        self.assertIn("Vector3(-6.2, 3.7, -4.6)", source)
        self.assertIn("Vector3(-3.7, 2.3, -2.9)", source)
        self.assertIn("seven_doors_focus += Vector3(0.0, 0.12, -0.22)", source)
        self.assertIn("var shot_arc := sin(progress * PI) * 0.18", source)
        self.assertIn("var orbit_angle := sin(progress * PI) * 0.055", source)

    def test_episode4_final_mix_keeps_music_audible_through_the_full_outro(self):
        source = Path("factory/departments.py").read_text()
        self.assertIn('"[2:a]volume=0.75[music_raw];"', source)
        self.assertIn('"[music_raw][voice_key]sidechaincompress=threshold=0.025:ratio=8:attack=20:release=600[music];"', source)
        self.assertIn('"[1:a]asplit=2[voice][voice_key];"', source)
        self.assertIn('"[voice][music][sfx]amix=inputs=3:duration=longest:normalize=0,"', source)


if __name__ == "__main__":
    unittest.main()
