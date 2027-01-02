import tempfile
import unittest
from pathlib import Path

from PIL import Image

from scripts.create_thumbnail_from_render import compose_thumbnail


class RenderMatchedThumbnailTests(unittest.TestCase):
    def test_thumbnail_uses_real_frame_and_exports_platform_dimensions(self):
        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp) / "thumbnail.png"
            frame = Image.new("RGB", (720, 1280), (40, 120, 210))
            compose_thumbnail(frame, output, "7 DOORS. 1 SAFE PATH!", "CAN YOU SPOT THE PATTERN?")
            self.assertTrue(output.is_file())
            with Image.open(output) as result:
                self.assertEqual(result.size, (1280, 720))
                self.assertEqual(result.format, "PNG")
                self.assertGreater(output.stat().st_size, 1000)


if __name__ == "__main__":
    unittest.main()
