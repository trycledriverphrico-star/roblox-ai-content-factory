import unittest

from factory.departments import _episode_hero_profile, _story_data


class EpisodeVarietyTests(unittest.TestCase):
    def test_default_story_has_multiple_non_jump_activities(self):
        story = _story_data({"episode_id": "E_VAR", "title": "Workshop Mystery", "brief": {"duration_seconds": 40}})
        activities = [beat.get("activity") for beat in story["scene_beats"]]
        motion_states = [beat.get("motion_state") for beat in story["scene_beats"]]
        self.assertGreaterEqual(len(set(activities)), 4)
        self.assertNotIn("jump", motion_states)
        self.assertIn("collect_items", activities)
        self.assertIn("solve_puzzle", activities)


    def test_last_wind_beacon_story_is_selected_from_its_title(self):
        story = _story_data({
            "episode_id": "E_TEST_SKY",
            "title": "THE LAST WIND BEACON: SKY ISLAND RESCUE",
            "brief": {"duration_seconds": 40},
        })
        self.assertEqual(story["world_theme"], "sky_fortress")
        self.assertEqual(story["title"], "THE LAST WIND BEACON: SKY ISLAND RESCUE")
        activities = [beat.get("activity") for beat in story["scene_beats"]]
        self.assertEqual(
            activities,
            ["explore", "collect_items", "solve_puzzle", "ride_lift", "discover_and_celebrate"],
        )
        self.assertIn("three wind keys", story["premise"])
        self.assertIn("secret sky garden", story["ending"].lower())

    def test_hero_identity_is_episode_scoped_and_has_real_accessory_design(self):
        base = {
            "colors": {"shirt": [0.1, 0.2, 0.3], "skin": [0.9, 0.6, 0.4], "pants": [0.1, 0.1, 0.1], "hair": [0.1, 0.1, 0.1], "face_details": [0.0, 0.0, 0.0], "cyan_accent": [0.0, 0.9, 1.0]},
            "dimensions": {"head": [0.6, 0.6, 0.6], "torso": [0.8, 0.9, 0.4]},
        }
        first = _episode_hero_profile(base, "E_ONE", "Workshop Mystery")
        second = _episode_hero_profile(base, "E_TWO", "Crystal Garden")
        self.assertNotEqual(first["profile_id"], second["profile_id"])
        self.assertTrue(first["design"]["accessory_set"])
        self.assertTrue(second["design"]["accessory_set"])
        self.assertTrue(first["constraints"]["palette_only_variation_forbidden"])
        self.assertTrue(second["constraints"]["episode_specific_design"])


if __name__ == "__main__":
    unittest.main()
