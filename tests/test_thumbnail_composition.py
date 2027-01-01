import json
import tempfile
import unittest
from pathlib import Path

from factory.departments import run_thumbnail


class ThumbnailCompositionTests(unittest.TestCase):
    def test_title_panel_does_not_cover_hero_face(self):
        from PIL import Image
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            (folder / "story").mkdir()
            (folder / "thumbnail").mkdir()
            (folder / "story/story.json").write_text(json.dumps({
                "title": "The Last Wind Beacon", "world_theme": "sky_fortress"
            }), encoding="utf-8")
            run_thumbnail(folder, {"episode_id": "E_TEST", "title": "The Last Wind Beacon"})
            image = Image.open(folder / "thumbnail/thumbnail_preview.png").convert("RGB")
            self.assertEqual(image.size, (1280, 720))
            self.assertEqual(image.getpixel((600, 180)), (240, 199, 162))


if __name__ == "__main__":
    unittest.main()
