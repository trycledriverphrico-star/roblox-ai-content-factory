import json
import tempfile
import unittest
import wave
from pathlib import Path
from unittest.mock import patch

from factory.command_center import create_episode, validate, status
from factory.orchestrator import build_plan, retry_failed
from factory.runtime import run_available_tasks


class CommandCenterTests(unittest.TestCase):
    def _workspace(self, tmp):
        import factory.command_center as cc
        old_root = cc.ROOT
        cc.ROOT = Path(tmp) / "episodes"
        folder = create_episode("THE PRISMATIC CLOUD VAULT", 35,
                                ["youtube", "facebook", "tiktok"], "English")
        return cc, old_root, folder

    def test_create_and_validate_workspace(self):
        with tempfile.TemporaryDirectory() as tmp:
            cc, old_root, folder = self._workspace(tmp)
            try:
                self.assertEqual(validate(folder), [])
                snapshot = status(folder)
                self.assertEqual(snapshot["tasks"]["pending"], 12)
                self.assertEqual(snapshot["release"], "NOT_PUBLISHED")
                self.assertTrue((folder / "analytics").is_dir())
            finally:
                cc.ROOT = old_root

    def test_orchestrator_respects_dependencies_and_passed_tasks(self):
        manifest = {"tasks": [
            {"id": "story", "status": "passed", "depends_on": []},
            {"id": "script", "status": "pending", "depends_on": ["story"]},
            {"id": "render", "status": "pending", "depends_on": ["script"]},
            {"id": "thumbnail", "status": "pending", "depends_on": ["story"]},
        ]}
        plan = build_plan(manifest)
        self.assertEqual(plan.ready, ("script", "thumbnail"))
        self.assertEqual(plan.completed, ("story",))
        self.assertEqual(plan.blocked, {"render": ("script",)})

    def test_retry_failed_preserves_passed_tasks(self):
        manifest = {"tasks": [
            {"id": "story", "status": "passed"},
            {"id": "script", "status": "failed", "error": "temporary"},
        ]}
        self.assertEqual(retry_failed(manifest), 1)
        self.assertEqual(manifest["tasks"][0]["status"], "passed")
        self.assertEqual(manifest["tasks"][1]["status"], "pending")
        self.assertIsNone(manifest["tasks"][1]["error"])

    def test_run_executes_registered_departments_once(self):
        def fake_neural_tts(command, **kwargs):
            output_path = Path(command[-1])
            output_path.parent.mkdir(parents=True, exist_ok=True)
            if command[0] == "/fake/edge-tts":
                output_path.write_bytes(b"mock-mp3")
            elif command[0] == "/fake/ffmpeg":
                with wave.open(str(output_path), "wb") as wav_file:
                    wav_file.setnchannels(1)
                    wav_file.setsampwidth(2)
                    wav_file.setframerate(22050)
                    wav_file.writeframes(b"\\x00\\x00" * 22050)
            else:
                raise AssertionError(command)
            return None

        with tempfile.TemporaryDirectory() as tmp:
            cc, old_root, folder = self._workspace(tmp)
            try:
                import factory.runtime as runtime
                handlers_without_render = {key: value for key, value in runtime.HANDLERS.items() if key != "render"}
                with patch("factory.runtime.HANDLERS", handlers_without_render), patch(
                    "shutil.which",
                    side_effect=lambda name: {
                        "edge-tts": "/fake/edge-tts",
                        "ffmpeg": "/fake/ffmpeg",
                    }.get(name),
                ), patch("subprocess.run", side_effect=fake_neural_tts):
                    result = run_available_tasks(folder)
                    # Keep render excluded on the idempotency pass too. Otherwise the
                    # second call executes the real 35-second FFmpeg render in a unit test.
                    first_manifest = json.loads((folder / "episode.json").read_text(encoding="utf-8"))
                    first_specialist_runs = first_manifest.get("specialist_runs", [])
                    second = run_available_tasks(folder)
                self.assertEqual(result["completed"], ["story", "script", "assets", "camera", "voice", "captions", "audio", "thumbnail"])
                self.assertEqual(result["failed"], [])
                self.assertEqual(result["ready_unimplemented"], ["render"])
                specialist_runs = {item["worker_id"]: item for item in first_specialist_runs}
                self.assertEqual(
                    set(specialist_runs),
                    {"research_analyst", "executive_producer", "code_preflight", "production_baseline_guard", "episode_hero_identity_designer"},
                )
                # The integration fixture may lack an individual identity field; the
                # specialist must keep its manifest result consistent with its report.
                hero_run = specialist_runs["episode_hero_identity_designer"]
                hero_report = json.loads((folder / "specialist_reports" / "episode_hero_identity.json").read_text(encoding="utf-8"))
                self.assertTrue(hero_report["human_review_required"])
                if hero_report["status"] == "METADATA_CHECKS_PASSED_REQUIRES_VISUAL_ORIGINALITY_REVIEW":
                    self.assertEqual(hero_run["status"], "OUTPUTS_VERIFIED")
                    self.assertTrue(all(hero_report["checks"].values()))
                else:
                    self.assertEqual(hero_run["status"], "FAILED")
                    self.assertIn("BLOCKED_HERO_IDENTITY", hero_run["failure"])
                    self.assertTrue(any(value is False for value in hero_report.get("checks", {}).values()))
                self.assertTrue(all(
                    item["status"] == "OUTPUTS_VERIFIED"
                    for worker_id, item in specialist_runs.items()
                    if worker_id != "episode_hero_identity_designer"
                ))

                manifest = json.loads((folder / "episode.json").read_text(encoding="utf-8"))
                states = {task["id"]: task for task in manifest["tasks"]}
                self.assertEqual(states["story"]["status"], "passed")
                self.assertEqual(states["script"]["status"], "passed")
                self.assertEqual(states["assets"]["status"], "passed")
                self.assertEqual(states["camera"]["status"], "passed")
                self.assertEqual(states["thumbnail"]["status"], "passed")
                self.assertEqual(states["voice"]["status"], "passed")
                self.assertEqual(states["audio"]["status"], "passed")
                self.assertEqual(states["captions"]["status"], "passed")
                self.assertEqual(states["story"]["attempts"], 1)
                self.assertEqual(states["script"]["attempts"], 1)
                self.assertEqual(states["assets"]["attempts"], 1)
                self.assertEqual(states["camera"]["attempts"], 1)
                self.assertEqual(states["thumbnail"]["attempts"], 1)
                self.assertEqual(states["voice"]["attempts"], 1)
                self.assertEqual(states["audio"]["attempts"], 1)
                self.assertTrue((folder / "voice" / "narration.wav").is_file())
                self.assertTrue((folder / "voice" / "voice_manifest.json").is_file())
                self.assertTrue((folder / "audio" / "music_bed.wav").is_file())
                self.assertTrue((folder / "audio" / "jump_and_reveal_sfx.wav").is_file())
                self.assertTrue((folder / "audio" / "audio_manifest.json").is_file())
                self.assertTrue((folder / "assets" / "asset_manifest.json").is_file())
                self.assertTrue((folder / "assets" / "godot_project" / "project.godot").is_file())
                self.assertTrue((folder / "assets" / "godot_project" / "hero_factory.gd").is_file())
                self.assertTrue((folder / "scenes" / "scene_plan.json").is_file())
                self.assertTrue((folder / "scenes" / "camera_plan.json").is_file())
                camera = json.loads((folder / "scenes" / "camera_plan.json").read_text(encoding="utf-8"))
                self.assertEqual(len(camera["shots"]), 5)
                self.assertIn("full jump arc", camera["shots"][2]["direction"])
                self.assertTrue((folder / "thumbnail" / "thumbnail_concept.svg").is_file())
                self.assertTrue((folder / "thumbnail" / "thumbnail_preview.png").is_file())
                from PIL import Image
                with Image.open(folder / "thumbnail" / "thumbnail_preview.png") as thumbnail:
                    self.assertEqual(thumbnail.size, (1280, 720))
                self.assertTrue((folder / "thumbnail" / "thumbnail_spec.json").is_file())
                self.assertEqual(states["release"]["status"], "pending")
                self.assertTrue(manifest["release"]["approval_required"])
                self.assertTrue((folder / "story" / "story.md").is_file())
                self.assertTrue((folder / "script" / "script.json").is_file())
                script = json.loads((folder / "script" / "script.json").read_text(encoding="utf-8"))
                self.assertEqual(script["scenes"][-1]["end_seconds"], 35)

                self.assertEqual(second["completed"], [])
                manifest = json.loads((folder / "episode.json").read_text(encoding="utf-8"))
                states = {task["id"]: task for task in manifest["tasks"]}
                self.assertEqual(states["story"]["attempts"], 1)
                self.assertEqual(states["script"]["attempts"], 1)
                self.assertEqual(states["assets"]["attempts"], 1)
                self.assertEqual(states["camera"]["attempts"], 1)
                self.assertEqual(states["thumbnail"]["attempts"], 1)
                self.assertEqual(states["voice"]["attempts"], 1)
                self.assertEqual(states["audio"]["attempts"], 1)
            finally:
                cc.ROOT = old_root

    def test_assets_generate_unique_fresh_hero_instance_per_episode(self):
        from factory.departments import run_assets
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            instances = []
            for episode_id in ("EPISODE_A", "EPISODE_B"):
                folder = root / episode_id
                (folder / "story").mkdir(parents=True)
                (folder / "script").mkdir(parents=True)
                (folder / "story" / "story.json").write_text(json.dumps({
                    "scene_beats": [{"id": "hook"}, {"id": "finish"}]
                }), encoding="utf-8")
                (folder / "script" / "script.json").write_text(json.dumps({
                    "title": episode_id,
                    "duration_seconds": 15,
                    "scenes": [{
                        "scene": 1, "beat_id": "hook", "start_seconds": 0,
                        "end_seconds": 15, "visual_direction": "New episode scene",
                        "action": "New episode action", "motion_state": "jump"
                    }]
                }), encoding="utf-8")
                manifest = {
                    "episode_id": episode_id,
                    "title": episode_id,
                    "brief": {"aspect_ratio": "9:16", "resolution": "720x1280"}
                }
                outputs = run_assets(folder, manifest)
                instance_path = folder / "assets" / "godot_project" / "hero_instance.json"
                self.assertIn("assets/godot_project/hero_instance.json", outputs)
                instance = json.loads(instance_path.read_text(encoding="utf-8"))
                self.assertEqual(instance["episode_id"], episode_id)
                self.assertEqual(instance["generation"], "fresh_episode_specific_procedural_3d_design")
                profile = json.loads((folder / "assets" / "godot_project" / "episode_hero_profile.json").read_text(encoding="utf-8"))
                self.assertTrue(profile["constraints"]["episode_specific_design"])
                self.assertTrue(profile["constraints"]["palette_only_variation_forbidden"])
                self.assertTrue(profile["constraints"]["complete_head_to_toe_body_required"])
                self.assertTrue(profile["constraints"]["large_eyes_required"])
                self.assertTrue(profile["constraints"]["visible_nose_required"])
                self.assertTrue(profile["constraints"]["visible_hands_and_feet_required"])
                self.assertEqual(profile["design"]["eye_scale"], "large_phone_readable")
                self.assertEqual(profile["design"]["nose"], "visible_projecting_3d_nose")
                self.assertEqual(profile["design"]["mouth"], "visible_smile_with_teeth")
                renderer = (folder / "assets" / "godot_project" / "hero_factory.gd").read_text(encoding="utf-8")
                for required_part in ("LargeEyeWhite_", "LargeEyePupil_", "VisibleNose", "FriendlySmile", "LeftUpperArm", "RightUpperArm", "LeftLowerLeg", "RightLowerLeg", "LeftShoeSole", "RightShoeSole", '_build_block_hand(left_elbow, "LeftHand"', '_build_block_hand(right_elbow, "RightHand"'):
                    self.assertIn(required_part, renderer)

                self.assertEqual(profile["approval"]["channel_identity"], "positive_confident_smile_success_aura")
                self.assertEqual(profile["profile_id"], f"episode_hero_{episode_id}")
                self.assertIn(profile["design"]["hair_style"], {"short_spiky", "side_swept", "curly_top", "tall_quiff", "swept_back"})
                self.assertFalse(instance["reuse_previous_render"])
                self.assertTrue((folder / "assets" / "godot_project" / "episode_script.json").is_file())
                instances.append(instance["instance_id"])
            self.assertNotEqual(instances[0], instances[1])

    def test_render_requires_real_episode_audio_and_script(self):
        from factory.departments import run_render
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            with self.assertRaises(FileNotFoundError):
                run_render(folder, {"episode_id": "TEST", "brief": {"duration_seconds": 35}})

    def test_rejects_bad_duration(self):
        with tempfile.TemporaryDirectory() as tmp:
            import factory.command_center as cc
            old_root = cc.ROOT
            cc.ROOT = Path(tmp) / "episodes"
            try:
                with self.assertRaises(ValueError):
                    create_episode("Bad duration", 300, ["youtube"], "English")
            finally:
                cc.ROOT = old_root


    def test_sky_fortress_thumbnail_uses_matching_world_art(self):
        from factory.departments import run_thumbnail
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            (folder / "story").mkdir()
            (folder / "story" / "story.json").write_text(json.dumps({
                "title": "THE LAST WIND BEACON: SKY ISLAND RESCUE",
                "world_theme": "sky_fortress"
            }), encoding="utf-8")
            outputs = run_thumbnail(folder, {"episode_id": "SKY_TEST"})
            svg = (folder / "thumbnail" / "thumbnail_concept.svg").read_text(encoding="utf-8")
            spec = json.loads((folder / "thumbnail" / "thumbnail_spec.json").read_text(encoding="utf-8"))
            self.assertIn("floating", spec["concept"])
            self.assertIn("wind", svg.lower())
            self.assertIn("SAVE THE SKY ISLAND", svg)
            self.assertNotIn("lava", svg.lower())
            self.assertIn("thumbnail/thumbnail_concept.svg", outputs)


if __name__ == "__main__":
    unittest.main()
