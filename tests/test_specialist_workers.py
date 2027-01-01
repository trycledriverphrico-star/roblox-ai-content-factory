import json
import tempfile
import unittest
import wave
from pathlib import Path

from factory.specialist_workers import (
    SPECIALIST_HANDLERS, run_audio_qa, run_code_preflight, run_executive_producer,
    run_research_analyst, run_safe_patcher,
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

    def test_all_five_specialists_have_dedicated_handlers(self):
        self.assertEqual(set(SPECIALIST_HANDLERS), {
            "executive_producer", "research_analyst", "code_preflight", "safe_patcher", "audio_qa"
        })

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
            run_research_analyst(folder, self.manifest())
            data = json.loads((folder / "specialist_reports/research_audit.json").read_text())
            self.assertEqual(data["research_status"], "RESEARCH_BLOCKED_NO_SOURCES")
            self.assertEqual(data["trend_claims"], "NONE; no live trend search was performed by this offline worker.")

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


if __name__ == "__main__":
    unittest.main()
