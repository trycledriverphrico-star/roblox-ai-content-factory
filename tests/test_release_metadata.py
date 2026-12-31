import json
import tempfile
import unittest
from pathlib import Path

from factory.departments import run_release


class ReleaseMetadataTests(unittest.TestCase):
    def _package(self, root: Path, story: dict, platforms=None, manifest_title=None):
        for name in ("qa", "story", "script", "release"):
            (root / name).mkdir(parents=True, exist_ok=True)
        (root / "qa" / "qa_report.json").write_text(
            json.dumps({"status": "PASSED"}), encoding="utf-8"
        )
        (root / "story" / "story.json").write_text(json.dumps(story), encoding="utf-8")
        (root / "script" / "script.json").write_text(
            json.dumps({"language": "English"}), encoding="utf-8"
        )
        manifest = {
            "episode_id": "E_TEST",
            "title": manifest_title or story["title"],
            "brief": {"platforms": platforms or ["youtube", "facebook", "tiktok"]},
        }
        run_release(root, manifest)
        return json.loads((root / "release" / "release_package.json").read_text(encoding="utf-8"))


    def test_release_packaging_rejects_non_object_json_inputs(self):
        for filename, payload, label in (
            ("qa/qa_report.json", "[]", "QA report"),
            ("story/story.json", "[]", "story"),
            ("script/script.json", "[]", "script"),
        ):
            with self.subTest(filename=filename), tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                for name in ("qa", "story", "script", "release"):
                    (root / name).mkdir(parents=True, exist_ok=True)
                (root / "qa" / "qa_report.json").write_text(
                    json.dumps({"status": "PASSED"}), encoding="utf-8"
                )
                (root / "story" / "story.json").write_text(
                    json.dumps({"title": "Test"}), encoding="utf-8"
                )
                (root / "script" / "script.json").write_text(
                    json.dumps({"language": "English"}), encoding="utf-8"
                )
                target = root / filename
                target.write_text(payload, encoding="utf-8")
                with self.assertRaisesRegex(ValueError, label + " must be a JSON object"):
                    run_release(root, {
                        "episode_id": "E_TEST", "title": "Test",
                        "brief": {"platforms": ["youtube"]},
                    })

    def test_release_packaging_rejects_non_object_episode_manifest(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            with self.assertRaisesRegex(ValueError, "episode manifest must be an object"):
                run_release(root, [])

    def test_manifest_title_is_used_for_platform_metadata(self):
        with tempfile.TemporaryDirectory() as tmp:
            package = self._package(
                Path(tmp),
                {
                    "title": "OLD STORY TITLE",
                    "world_theme": "lava_obby",
                    "logline": "Cross the volcanic workshop.",
                    "premise": "Restore the workshop power.",
                },
                platforms=["youtube"],
                manifest_title="APPROVED EPISODE TITLE",
            )
        item = package["platforms"]["youtube"]
        self.assertTrue(item["title"].startswith("APPROVED EPISODE TITLE"))
        self.assertNotIn("OLD STORY TITLE", item["title"])

    def test_lava_episode_metadata_does_not_borrow_sky_island_story(self):
        with tempfile.TemporaryDirectory() as tmp:
            package = self._package(Path(tmp), {
                "title": "THE IMPOSSIBLE LAVA OBBY",
                "world_theme": "lava_obby",
                "logline": "Cross the volcanic workshop and restore its power.",
                "premise": "Collect energy crystals and solve the workshop console.",
            })
        for platform in ("youtube", "facebook", "tiktok"):
            item = package["platforms"][platform]
            self.assertIn("LAVA OBBY", item["title"])
            self.assertNotIn("sky island", item["description"].lower())
            self.assertNotIn("wind key", item["description"].lower())
            self.assertIn("#LavaObby", item["hashtags"])
            self.assertNotIn("#SkyIsland", item["hashtags"])
        self.assertIn("LavaObby", package["platforms"]["youtube"]["tags"])

    def test_underwater_episode_uses_underwater_metadata(self):
        with tempfile.TemporaryDirectory() as tmp:
            package = self._package(Path(tmp), {
                "title": "THE SUNKEN TEMPLE OBBY",
                "world_theme": "underwater_temple",
                "logline": "Explore the submerged ruins.",
                "premise": "Navigate kelp corridors and reach the pearl chamber.",
            })
        self.assertIn("#UnderwaterAdventure", package["platforms"]["tiktok"]["hashtags"])
        self.assertNotIn("#SkyIsland", package["platforms"]["facebook"]["hashtags"])
        self.assertEqual(package["platforms"]["facebook"]["title"], "THE SUNKEN TEMPLE OBBY")

    def test_sky_episode_keeps_its_theme_metadata(self):
        with tempfile.TemporaryDirectory() as tmp:
            package = self._package(Path(tmp), {
                "title": "THE LAST WIND BEACON",
                "world_theme": "sky_fortress",
                "logline": "Restore the floating island beacon.",
                "premise": "Find the wind keys and reveal the hidden garden.",
            }, ["youtube"])
        self.assertIn("#SkyIsland", package["platforms"]["youtube"]["hashtags"])
        self.assertEqual(list(package["platforms"]), ["youtube"])

    def test_release_package_remains_draft_only_and_never_published(self):
        with tempfile.TemporaryDirectory() as tmp:
            package = self._package(Path(tmp), {
                "title": "A NEW CHALLENGE",
                "world_theme": "unknown_theme",
                "logline": "Solve a new puzzle.",
                "premise": "Explore an original challenge world.",
            })
        self.assertEqual(package["package_status"], "DRAFT_ONLY")
        self.assertEqual(package["publish_state"], "NOT_PUBLISHED")
        self.assertTrue(package["requires_creator_approval"])
        self.assertTrue(all(
            item["status"] == "MANUAL_ACTION_REQUIRED"
            and item["destination"] is None
            and item["publish_at"] is None
            for item in package["platforms"].values()
        ))


if __name__ == "__main__":
    unittest.main()
