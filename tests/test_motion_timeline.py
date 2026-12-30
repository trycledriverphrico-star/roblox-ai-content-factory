"""Episode script motion cues are assigned deterministically to scene beats."""
import json
import tempfile
import unittest
from pathlib import Path

from factory.departments import run_script


class MotionTimelineTests(unittest.TestCase):
    def test_scene_beats_receive_reusable_motion_states(self):
        with tempfile.TemporaryDirectory() as temp:
            folder = Path(temp)
            (folder / "story").mkdir()
            beats = [
                {"id": "hook", "visual": "Hook visual", "action": "Hero waits."},
                {"id": "challenge", "visual": "Challenge visual", "action": "Hero advances."},
                {"id": "near_miss", "visual": "Near miss visual", "action": "Hero recovers."},
                {"id": "finish", "visual": "Finish visual", "action": "Hero approaches."},
                {"id": "twist", "visual": "Twist visual", "action": "Hero celebrates."},
            ]
            (folder / "story" / "story.json").write_text(
                json.dumps({"title": "Timeline Test", "duration_seconds": 35, "scene_beats": beats}),
                encoding="utf-8",
            )
            run_script(folder, {"title": "Timeline Test", "brief": {"duration_seconds": 35}})
            script = json.loads((folder / "script" / "script.json").read_text(encoding="utf-8"))
            self.assertEqual(
                [scene["motion_state"] for scene in script["scenes"]],
                ["inspect", "collect", "interact", "climb", "dance"],
            )
            self.assertEqual(script["scenes"][0]["start_seconds"], 0)
            self.assertEqual(script["scenes"][-1]["end_seconds"], 35)


if __name__ == "__main__":
    unittest.main()
