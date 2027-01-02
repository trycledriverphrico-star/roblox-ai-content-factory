import json
import tempfile
import io
from datetime import datetime, timezone
from email.utils import format_datetime
import unittest
import wave
from pathlib import Path
from unittest.mock import patch

from factory.specialist_workers import (
    SPECIALIST_HANDLERS, run_audio_qa, run_code_preflight, run_executive_producer,
    run_research_analyst, run_safe_patcher, run_episode_hero_identity, run_video_reuse_auditor,
)
from factory.content_direction import MASTERPLAN_ID, MASTERPLAN_PATH, INVARIANTS


class SpecialistWorkerTests(unittest.TestCase):
    def workspace(self, root):
        folder = root / "episode"
        folder.mkdir()
        return folder

    def manifest(self):
        title = "Specialist Worker Test"
        task = {"id": "story", "worker_id": "story", "status": "pending", "depends_on": []}
        card = {"master_plan_id": MASTERPLAN_ID, "master_plan_path": MASTERPLAN_PATH,
                "worker_task_id": "story", "episode_title_lock": title,
                "mission": "Test mission", "required_output": "story/story.json",
                "invariants": list(INVARIANTS), "planned_steps": ["Plan", "Execute", "Verify"],
                "completion_checks": ["Output exists"]}
        task["action_card"] = card
        return {"episode_id": "E_TEST", "title": title, "tasks": [task],
                "content_direction": {"master_plan_id": MASTERPLAN_ID, "master_plan_path": MASTERPLAN_PATH,
                    "status": "LOCKED", "episode_title": title, "worker_action_cards": {"story": card}},
                "release": {"state": "NOT_PUBLISHED", "approval_required": True}}

    def test_all_eight_specialists_have_dedicated_handlers(self):
        self.assertEqual(set(SPECIALIST_HANDLERS), {
            "executive_producer", "research_analyst", "code_preflight", "safe_patcher", "audio_qa", "production_baseline_guard", "episode_hero_identity_designer", "video_reuse_auditor"
        })

    def test_episode_hero_identity_fails_closed_without_episode_assets(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = self.workspace(Path(tmp))
            outputs = run_episode_hero_identity(folder, self.manifest())
            report = json.loads((folder / outputs[0]).read_text())
            self.assertEqual(report["status"], "BLOCKED_IDENTITY_EVIDENCE_MISSING")
            self.assertTrue(report["human_review_required"])

    def test_episode_hero_identity_accepts_zero_geometry_variant(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = self.workspace(Path(tmp))
            root = folder / "assets/godot_project"
            root.mkdir(parents=True)
            episode_id = self.manifest()["episode_id"]
            (root / "episode_hero_profile.json").write_text(json.dumps({
                "profile_id": f"episode_hero_{episode_id}",
                "identity": {"face": "expressive", "hair": "curly", "outfit": "jacket"},
                "design": {"archetype": "cloud_runner", "geometry_variant": 0},
            }), encoding="utf-8")
            (root / "hero_instance.json").write_text(json.dumps({
                "episode_id": episode_id, "profile_id": f"episode_hero_{episode_id}",
                "reuse_previous_render": False,
            }), encoding="utf-8")
            (root / "episode_world_profile.json").write_text(json.dumps({
                "episode_id": episode_id, "reuse_previous_course": False,
            }), encoding="utf-8")
            (root / "hero_factory.gd").write_text('channel_logo.text = "RCPH"', encoding="utf-8")
            (folder / "assets/asset_manifest.json").write_text("{}", encoding="utf-8")
            outputs = run_episode_hero_identity(folder, self.manifest())
            report = json.loads((folder / outputs[0]).read_text())
            self.assertEqual(report["status"], "METADATA_CHECKS_PASSED_REQUIRES_VISUAL_ORIGINALITY_REVIEW")
            self.assertTrue(report["checks"]["design_fields_present"])
            self.assertEqual(report["release_state"], "DRAFT_ONLY")

    def test_video_reuse_auditor_fails_closed_without_frame_comparison(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = self.workspace(Path(tmp))
            outputs = run_video_reuse_auditor(folder, self.manifest())
            report = json.loads((folder / outputs[0]).read_text())
            self.assertEqual(report["status"], "BLOCKED_RENDER_COMPARISON_MISSING")
            self.assertTrue(report["human_review_required"])
    def test_video_reuse_auditor_accepts_actual_samples_schema(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = self.workspace(Path(tmp))
            report_path = folder / "qa/visual_identity_comparison.json"
            report_path.parent.mkdir(parents=True)
            report_path.write_text(json.dumps({
                "status": "PIXEL_DISTINCT_REQUIRES_SEMANTIC_REVIEW",
                "samples": [
                    {"timestamp_seconds": 1.0, "nearest_reference_hamming_distance": 18},
                    {"timestamp_seconds": 2.0, "nearest_reference_hamming_distance": 21},
                    {"timestamp_seconds": 3.0, "nearest_reference_hamming_distance": 17},
                    {"timestamp_seconds": 4.0, "nearest_reference_hamming_distance": 19},
                    {"timestamp_seconds": 5.0, "nearest_reference_hamming_distance": 20},
                ],
            }), encoding="utf-8")
            outputs = run_video_reuse_auditor(folder, self.manifest())
            report = json.loads((folder / outputs[0]).read_text())
            self.assertEqual(report["status"], "PIXEL_COMPARISON_PASSED_REQUIRES_SEMANTIC_REVIEW")
            self.assertEqual(report["comparison_evidence_count"], 5)
            self.assertTrue(report["human_review_required"])
            self.assertEqual(report["release_state"], "DRAFT_ONLY")

    def test_executive_producer_writes_originality_and_quality_bar(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = self.workspace(Path(tmp))
            output = run_executive_producer(folder, self.manifest())
            data = json.loads((folder / output[0]).read_text())
            self.assertEqual(data["release_state"], "DRAFT_ONLY")
            self.assertTrue(any("Distinct story premise" in item for item in data["quality_bar"]))

    def test_research_analyst_never_fabricates_trends(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = self.workspace(Path(tmp))
            with patch("factory.specialist_workers._fetch_official_research_sources", return_value=[]):
                run_research_analyst(folder, self.manifest())
            data = json.loads((folder / "specialist_reports/research_audit.json").read_text())
            self.assertEqual(data["research_status"], "RESEARCH_BLOCKED_NO_VERIFIED_SOURCES")
            self.assertEqual(data["source_acquisition"]["status"], "UNAVAILABLE")
            self.assertTrue(data["originality_audit"]["human_review_required"])
            self.assertIn("not live rankings", data["trend_claims"])
            self.assertEqual(data["trend_watchlist"]["status"], "DATED_PLATFORM_SIGNALS")
            self.assertEqual(data["trend_watchlist"]["source"]["publisher"], "Roblox")
            self.assertIn("not live rankings", data["trend_claims"])

    def test_trend_watchlist_is_dated_and_explicitly_not_a_view_guarantee(self):
        from factory.specialist_workers import _load_trend_watchlist
        data = _load_trend_watchlist()
        self.assertEqual(data["status"], "DATED_PLATFORM_SIGNALS")
        self.assertEqual(data["source"]["published_at"], "2026-12-15")
        self.assertTrue(any(item["id"] == "avatar_emotes" for item in data["signals"]))
        self.assertTrue(any("No view-count" in item for item in data["limitations"]))

    def test_official_feed_accepts_only_dated_allowlisted_roblox_staff_links(self):
        published = format_datetime(datetime.now(timezone.utc))
        rss = ('<?xml version="1.0"?><rss version="2.0"><channel>'
               '<item><title>Official Studio Update</title><link>https://devforum.roblox.com/t/example/123</link><pubDate>' + published + '</pubDate><description>New creator tools</description></item>'
               '<item><title>External Link</title><link>https://example.com/fake</link><pubDate>' + published + '</pubDate><description>Not official</description></item>'
               '<item><title>Missing Date</title><link>https://devforum.roblox.com/t/undated/456</link><description>No date</description></item>'
               '</channel></rss>').encode()
        with patch("factory.specialist_workers.urllib.request.urlopen", return_value=io.BytesIO(rss)):
            from factory.specialist_workers import _fetch_official_research_sources
            sources = _fetch_official_research_sources()
        self.assertEqual(len(sources), 1)
        self.assertEqual(sources[0]["evidence_status"], "VERIFIED_OFFICIAL_FEED_ITEM")
        self.assertEqual(sources[0]["publisher"], "Roblox Developer Forum — Updates")
        self.assertEqual(len(sources[0]["sha256"]), 64)

    def test_research_flags_a_story_that_repeats_approved_lava_episode(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = self.workspace(Path(tmp))
            (folder / "story").mkdir()
            story = {
                "title": "THE IMPOSSIBLE LAVA OBBY",
                "world_theme": "lava_obby",
                "premise": "A hero faces floating platforms, crosses an obstacle bridge, navigates a lava challenge and reaches the finish line.",
                "ending": "The hero reaches the finish line after the lava obby challenge.",
                "scene_beats": [
                    {"activity": "platform_traversal", "visual": "Floating platforms", "action": "Cross the bridge"},
                    {"activity": "bridge_crossing", "visual": "Obstacle bridge", "action": "Cross the bridge"},
                    {"activity": "hazard_avoidance", "visual": "Lava challenge", "action": "Avoid lava"},
                    {"activity": "finish_line", "visual": "Finish line", "action": "Reach the finish"},
                ],
            }
            (folder / "story/story.json").write_text(json.dumps(story), encoding="utf-8")
            with patch("factory.specialist_workers._fetch_official_research_sources", return_value=[]):
                run_research_analyst(folder, self.manifest())
            data = json.loads((folder / "specialist_reports/research_audit.json").read_text())
            self.assertEqual(data["research_status"], "ORIGINALITY_REVIEW_BLOCKED")
            self.assertEqual(data["originality_audit"]["status"], "POTENTIAL_DUPLICATE_REQUIRES_REVISION")
            self.assertIn("episode_1", data["originality_audit"]["flagged_references"])

    def test_research_marks_sky_island_story_distinct_from_prior_episodes(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = self.workspace(Path(tmp))
            (folder / "story").mkdir()
            story = {
                "title": "THE LAST WIND BEACON: SKY ISLAND RESCUE",
                "world_theme": "sky_fortress",
                "premise": "A floating island is losing its light. An explorer finds three wind keys, solves a beacon console and rides a wind lift.",
                "ending": "The restored beacon reveals a secret sky garden with friendly cloud sprites.",
                "scene_beats": [
                    {"activity": "explore", "visual": "Floating island", "action": "Study a glowing map"},
                    {"activity": "collect_items", "visual": "Wind key stations", "action": "Collect three keys"},
                    {"activity": "solve_puzzle", "visual": "Wind console", "action": "Match the symbols"},
                    {"activity": "ride_lift", "visual": "Wind lift", "action": "Ride upward"},
                    {"activity": "discover_and_celebrate", "visual": "Sky garden", "action": "Meet cloud sprites"},
                ],
            }
            (folder / "story/story.json").write_text(json.dumps(story), encoding="utf-8")
            with patch("factory.specialist_workers._fetch_official_research_sources", return_value=[]):
                run_research_analyst(folder, self.manifest())
            data = json.loads((folder / "specialist_reports/research_audit.json").read_text())
            self.assertEqual(data["originality_audit"]["status"], "DISTINCT_FROM_APPROVED_STORY_REFERENCES_REQUIRES_HUMAN_REVIEW")
            self.assertEqual(data["research_status"], "RESEARCH_BLOCKED_NO_VERIFIED_SOURCES")

    def test_rcph_chest_mark_is_layered_in_front_of_episode_outfit(self):
        source = (Path(__file__).resolve().parents[1] / "godot" /
                  "hero_factory_prototype" / "hero_factory.gd").read_text(encoding="utf-8")
        self.assertIn('channel_logo.name = "ChannelLogo_RCPH"', source)
        self.assertIn('channel_logo.text = "RCPH"', source)
        self.assertIn('channel_logo.position = Vector3(0.0, 0.12, -0.365)', source)
        self.assertIn("channel_logo.font_size = 72", source)
        self.assertIn("channel_logo.pixel_size = 0.0040", source)
        self.assertIn("front of episode-specific vest/harness layers", source)
        self.assertIn("Vector3(2.35, 1.12, -0.72)", source)
        self.assertIn("Natural arm follow-through", source)

    def test_code_preflight_passes_locked_safe_manifest(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = self.workspace(Path(tmp))
            run_code_preflight(folder, self.manifest())
            data = json.loads((folder / "specialist_reports/code_preflight.json").read_text())
            self.assertEqual(data["status"], "PASSED")

    def test_safe_patcher_never_modifies_source_and_blocks_unsafe_paths(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = self.workspace(Path(tmp))
            manifest = self.manifest()
            manifest["safe_patch_request"] = {"paths": ["../secrets.txt"]}
            run_safe_patcher(folder, manifest)
            data = json.loads((folder / "specialist_reports/safe_patch_proposal.json").read_text())
            self.assertEqual(data["status"], "BLOCKED_PATH_NOT_ALLOWLISTED")
            self.assertFalse(data["source_mutation_performed"])

    def test_audio_qa_checks_pcm_wav_and_requires_human_listening(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = self.workspace(Path(tmp))
            (folder / "audio").mkdir()
            wav_path = folder / "audio/test.wav"
            with wave.open(str(wav_path), "wb") as audio:
                audio.setnchannels(1); audio.setsampwidth(2); audio.setframerate(24000)
                audio.writeframes(b"\x10\x00" * 2400)
            run_audio_qa(folder, self.manifest())
            data = json.loads((folder / "specialist_reports/audio_qa.json").read_text())
            self.assertEqual(data["status"], "PASSED")
            self.assertTrue(data["human_listening_required"])
            self.assertEqual(data["files_checked"][0]["duration_seconds"], 0.1)

    def test_audio_qa_blocks_when_no_audio_exists(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = self.workspace(Path(tmp))
            run_audio_qa(folder, self.manifest())
            data = json.loads((folder / "specialist_reports/audio_qa.json").read_text())
            self.assertEqual(data["status"], "BLOCKED_NO_AUDIO")

    def test_walk_and_jump_poses_include_secondary_motion_for_natural_gait(self):
        source = (Path(__file__).resolve().parents[1] / "godot" /
                  "hero_factory_prototype" / "hero_factory.gd").read_text(encoding="utf-8")
        walk = source.split("func _pose_walk(phase: float) -> void:", 1)[1].split("func _pose_run", 1)[0]
        jump = source.split("func _pose_jump(phase: float) -> void:", 1)[1].split("func _pose_fall", 1)[0]
        self.assertIn("var follow_through := sin(phase * TAU - 0.42)", walk)
        self.assertIn("head.rotation.y = -stride * 0.035", walk)
        self.assertIn("left_elbow.rotation.x", walk)
        self.assertIn("left_knee.rotation.x", walk)
        self.assertIn("var anticipation := 1.0 - smoothstep(0.0, 0.34, phase)", jump)
        self.assertIn("var tuck := smoothstep(0.28, 0.82, phase)", jump)
        self.assertIn("left_knee.rotation.x = -tuck * 0.30", jump)

    def test_sky_fortress_camera_prioritizes_full_hero_safe_framing(self):
        source = (Path(__file__).resolve().parents[1] / "godot" /
                  "hero_factory_prototype" / "hero_factory.gd").read_text(encoding="utf-8")
        self.assertIn("camera.fov = 54.0", source)
        self.assertIn("sky_focus = hero_focus.lerp(console_focus, 0.16)", source)
        self.assertIn("offset = Vector3(4.9, 3.55, -7.8)", source)
        self.assertIn("sky_focus = hero_focus.lerp(lift_focus, 0.12)", source)
        self.assertIn("offset = Vector3(0.0, 4.0, -8.0)", source)
        self.assertIn("sky_focus = hero_focus.lerp(garden_focus, 0.28)", source)
        self.assertIn("environment.glow_intensity = 0.20", source)
        self.assertIn("hud_caption_panel.position = Vector2(24.0, 1116.0)", source)
        self.assertIn("hud_caption_panel.size = Vector2(672.0, 132.0)", source)
        self.assertIn("Color(0.025, 0.035, 0.09, 0.82)", source)
        self.assertIn('hud_caption.add_theme_font_size_override("font_size", 22)', source)
        self.assertIn("(1.00 if sky_fortress else (1.16 if seven_doors else 1.04))", source)
        self.assertIn("garden_reveal_progress := smoothstep(0.0, 1.0", source)
        self.assertIn('var is_garden_scene := str(active_scene.get("beat_id", "")) == "twist"', source)
        self.assertIn("elapsed >= garden_reveal_start + 2.8", source)
        self.assertIn("garden_gate_left.rotation.y = -garden_reveal_progress * 0.95", source)
        self.assertIn('play_motion("jump", hop_phase / 0.34)', source)
        self.assertIn('play_motion("airborne", (hop_phase - 0.34) / 0.34)', source)
        self.assertIn('play_motion("landing", (hop_phase - 0.68) / 0.32)', source)
        self.assertNotIn("stride_phase * TAU", source)
        self.assertIn("var hop_arc := sin(PI * clampf(hop_phase / 0.82", source)


if __name__ == "__main__":
    unittest.main()
