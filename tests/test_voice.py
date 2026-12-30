import json
import tempfile
import unittest
import wave
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from factory.departments import run_voice


class NeuralVoiceTests(unittest.TestCase):
    def test_uses_female_neural_voice_and_builds_timed_wav(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            (folder / "script").mkdir()
            (folder / "script/script.json").write_text(json.dumps({
                "duration_seconds": 5,
                "scenes": [{
                    "scene": 1, "start_seconds": 0, "end_seconds": 5,
                    "narration": "The challenge begins now."
                }]
            }), encoding="utf-8")

            commands = []

            def fake_run(command, **kwargs):
                commands.append(command)
                output = Path(command[-1])
                output.parent.mkdir(parents=True, exist_ok=True)
                if command[0] == "/usr/bin/edge-tts":
                    output.write_bytes(b"mock-mp3")
                elif command[0] == "/usr/bin/ffmpeg":
                    with wave.open(str(output), "wb") as wav:
                        wav.setnchannels(1)
                        wav.setsampwidth(2)
                        wav.setframerate(22050)
                        wav.writeframes(b"\x01\x00" * 22050)
                else:
                    raise AssertionError(command)
                return SimpleNamespace(stdout=b"", stderr=b"")

            with patch("shutil.which", side_effect=lambda name: {
                "edge-tts": "/usr/bin/edge-tts",
                "ffmpeg": "/usr/bin/ffmpeg",
            }.get(name)), patch("subprocess.run", side_effect=fake_run):
                outputs = run_voice(folder, {"episode_id": "E_VOICE_TEST"})

            self.assertIn("voice/narration.wav", outputs)
            self.assertTrue((folder / "voice/narration.wav").is_file())
            edge_command = commands[0]
            self.assertIn("en-US-AriaNeural", edge_command)
            self.assertIn("--rate=-6%", edge_command)
            manifest = json.loads((folder / "voice/voice_manifest.json").read_text())
            self.assertEqual(manifest["engine"], "Microsoft Edge neural TTS (edge-tts)")
            self.assertEqual(manifest["voice"], "en-US-AriaNeural")
            self.assertFalse(manifest["offline"])

    def test_fails_instead_of_silently_falling_back_to_robotic_voice(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            (folder / "script").mkdir()
            (folder / "script/script.json").write_text(json.dumps({
                "duration_seconds": 5,
                "scenes": [{
                    "scene": 1, "start_seconds": 0, "end_seconds": 5,
                    "narration": "The challenge begins now."
                }]
            }), encoding="utf-8")
            with patch("shutil.which", return_value=None):
                with self.assertRaisesRegex(RuntimeError, "Natural female neural narration"):
                    run_voice(folder, {"episode_id": "E_VOICE_TEST"})


    def test_rejects_silent_neural_tts_output(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            (folder / "script").mkdir()
            (folder / "script/script.json").write_text(json.dumps({
                "duration_seconds": 5,
                "scenes": [{
                    "scene": 1, "start_seconds": 0, "end_seconds": 5,
                    "narration": "The challenge begins now."
                }]
            }), encoding="utf-8")

            def fake_run(command, **kwargs):
                output = Path(command[-1])
                output.parent.mkdir(parents=True, exist_ok=True)
                if command[0] == "/usr/bin/edge-tts":
                    output.write_bytes(b"mock-mp3")
                elif command[0] == "/usr/bin/ffmpeg":
                    with wave.open(str(output), "wb") as wav:
                        wav.setnchannels(1)
                        wav.setsampwidth(2)
                        wav.setframerate(22050)
                        wav.writeframes(b"\\x00\\x00" * 22050)
                else:
                    raise AssertionError(command)
                return SimpleNamespace(stdout=b"", stderr=b"")

            with patch("shutil.which", side_effect=lambda name: {
                "edge-tts": "/usr/bin/edge-tts",
                "ffmpeg": "/usr/bin/ffmpeg",
            }.get(name)), patch("subprocess.run", side_effect=fake_run):
                with self.assertRaisesRegex(ValueError, "silent or near-silent"):
                    run_voice(folder, {"episode_id": "E_VOICE_SILENCE"})
            self.assertFalse((folder / "voice/voice_manifest.json").exists())


if __name__ == "__main__":
    unittest.main()
