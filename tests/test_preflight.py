import unittest

from factory.preflight import preflight_manifest


class ReleasePreflightTests(unittest.TestCase):
    def _manifest(self, release):
        return {
            "episode_id": "E_TEST",
            "tasks": [{"id": "story", "depends_on": [], "status": "pending"}],
            "release": release,
        }

    def test_accepts_unpublished_release_with_explicit_approval_gate(self):
        preflight_manifest(self._manifest({
            "state": "NOT_PUBLISHED",
            "approval_required": True,
            "approved": False,
            "platforms": {"youtube": {"status": "NOT_STARTED"}},
        }))

    def test_rejects_missing_or_invalid_release_manifest(self):
        for release in (None, "NOT_PUBLISHED"):
            with self.subTest(release=release):
                with self.assertRaisesRegex(ValueError, "release approval manifest"):
                    preflight_manifest(self._manifest(release))

    def test_rejects_disabled_or_preapproved_release(self):
        cases = [
            {"state": "NOT_PUBLISHED", "approval_required": False, "approved": False},
            {"state": "NOT_PUBLISHED", "approval_required": True, "approved": True},
        ]
        for release in cases:
            with self.subTest(release=release), self.assertRaises(ValueError):
                preflight_manifest(self._manifest(release))

    def test_rejects_non_string_release_state_without_crashing(self):
        manifest = self._manifest({"state": ["NOT_PUBLISHED"], "approval_required": True, "approved": False})
        with self.assertRaisesRegex(ValueError, "release state must remain"):
            preflight_manifest(manifest)

    def test_rejects_duplicate_dependencies(self):
        manifest = self._manifest({"state": "NOT_PUBLISHED", "approval_required": True, "approved": False})
        manifest["tasks"] = [
            {"id": "story", "depends_on": [], "status": "pending"},
            {"id": "script", "depends_on": ["story", "story"], "status": "pending"},
        ]
        with self.assertRaisesRegex(ValueError, "duplicate dependencies"):
            preflight_manifest(manifest)

    def test_rejects_blank_or_untrimmed_task_identifiers(self):
        for task_id in ("", " story", "story "):
            manifest = self._manifest({"state": "NOT_PUBLISHED", "approval_required": True, "approved": False})
            manifest["tasks"][0]["id"] = task_id
            with self.subTest(task_id=task_id), self.assertRaisesRegex(ValueError, "non-empty and trimmed"):
                preflight_manifest(manifest)

    def test_rejects_blank_or_untrimmed_dependency_identifiers(self):
        for dependency in ("", " story", "story "):
            manifest = self._manifest({"state": "NOT_PUBLISHED", "approval_required": True, "approved": False})
            manifest["tasks"] = [
                {"id": "story", "depends_on": [], "status": "pending"},
                {"id": "script", "depends_on": [dependency], "status": "pending"},
            ]
            with self.subTest(dependency=dependency), self.assertRaisesRegex(ValueError, "non-empty, trimmed"):
                preflight_manifest(manifest)

    def test_rejects_non_string_task_status_without_crashing(self):
        manifest = self._manifest({"state": "NOT_PUBLISHED", "approval_required": True, "approved": False})
        manifest["tasks"][0]["status"] = ["pending"]
        with self.assertRaisesRegex(ValueError, "invalid status"):
            preflight_manifest(manifest)

    def test_rejects_non_string_platform_status(self):
        release = {
            "state": "NOT_PUBLISHED",
            "approval_required": True,
            "approved": False,
            "platforms": {"youtube": {"status": ["PUBLISHED"]}},
        }
        with self.assertRaisesRegex(ValueError, "invalid release status"):
            preflight_manifest(self._manifest(release))

    def test_rejects_published_or_scheduled_platform_state(self):
        for state in ("UPLOADED", "SCHEDULED", "PUBLISHED", "RELEASED"):
            release = {
                "state": "NOT_PUBLISHED",
                "approval_required": True,
                "approved": False,
                "platforms": {"youtube": {"status": state}},
            }
            with self.subTest(state=state), self.assertRaisesRegex(ValueError, "cannot be uploaded"):
                preflight_manifest(self._manifest(release))


if __name__ == "__main__":
    unittest.main()
