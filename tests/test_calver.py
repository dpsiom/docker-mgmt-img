from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "calver.py"


class CalVerTests(unittest.TestCase):
    def git(self, *args):
        return subprocess.check_output(["git", *args], cwd=self.repo, text=True).strip()

    def cmd(self, *args):
        return subprocess.check_output([sys.executable, str(SCRIPT), *args], cwd=self.repo, text=True).strip()

    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.repo = self.directory.name
        self.git("init", "-q")
        self.git("config", "user.name", "Test")
        self.git("config", "user.email", "test@example.com")
        self.git("commit", "--allow-empty", "-qm", "first")
        self.first = self.git("rev-parse", "HEAD")
        self.git("tag", "v0.0.23")
        self.timestamp = "2027-01-02T23:59:00Z"

    def test_first_same_day_retry_and_later_day(self):
        tag = self.cmd("release", self.timestamp, self.first)
        self.assertEqual(tag, "v2027.01.02")
        self.git("tag", "-a", tag, "-m", "first date release")
        self.git("commit", "--allow-empty", "-qm", "second")
        second = self.git("rev-parse", "HEAD")
        self.assertEqual(self.cmd("release", self.timestamp, second), "v2027.01.02.2")
        self.git("tag", "v2027.01.02.2")
        self.git("commit", "--allow-empty", "-qm", "third")
        third = self.git("rev-parse", "HEAD")
        self.assertEqual(self.cmd("release", self.timestamp, third), "v2027.01.02.3")
        self.assertEqual(self.cmd("release", "2027-01-03T01:00:00Z", second), "v2027.01.02.2")
        self.assertEqual(self.cmd("release", "2027-01-03T01:00:00Z", third), "v2027.01.03")

    def test_latest_tracks_last_release_not_branch_tip(self):
        self.git("commit", "--allow-empty", "-qm", "code change")
        second = self.git("rev-parse", "HEAD")
        self.git("commit", "--allow-empty", "-qm", "README only")
        # A newer release still goes Latest even if a README-only commit
        # arrived during publication and changed the branch tip.
        self.assertEqual(self.cmd("latest", "v0.0.23", second), "true")
        self.git("tag", "v2027.01.02", second)
        self.assertEqual(self.cmd("latest", "v2027.01.02", self.first), "false")

    def test_image_legacy_and_unique_retry_stable(self):
        value = self.cmd("image", self.timestamp, "42")
        self.assertEqual(value, "version=2027.01.02.42\nlegacy_version=20270102-42")
        self.assertEqual(self.cmd("image", self.timestamp, "42"), value)
        self.assertNotEqual(self.cmd("image", self.timestamp, "43"), value)


if __name__ == "__main__":
    unittest.main()
