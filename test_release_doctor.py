"""Offline regression tests. Only synthetic data and a temporary local Git repository."""
import hashlib
import importlib.util
import json
import subprocess
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CLI = ROOT / "skills/release-doctor/scripts/doctor.py"
spec = importlib.util.spec_from_file_location("doctor", CLI)
doctor = importlib.util.module_from_spec(spec)
spec.loader.exec_module(doctor)


class Metadata(unittest.TestCase):
    def test_stale_download(self):
        text = "[MIT](LICENSE) /releases/tag/v1.0.1 /releases/download/v1.0.0/demo.mp4"
        self.assertFalse(doctor.document_matches("README.md", text, "v1.0.1"))

    def test_changelog_order(self):
        text = "## [v1.0.0]\n## [v1.0.1]"
        self.assertFalse(doctor.document_matches("CHANGELOG.md", text, "v1.0.1"))

    def test_extra_restriction(self):
        text = (ROOT / "LICENSE").read_text() + "\nAdditional restriction"
        self.assertEqual(doctor.license_name(text), "unrecognized")


class Doctor(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.tmp.cleanup)
        cls.repo = Path(cls.tmp.name) / "repo"
        cls.repo.mkdir()
        def git(*args):
            return subprocess.check_output(["git", "-C", cls.repo, "-c", "user.name=Fixture",
                                            "-c", "user.email=fixture@example.invalid",
                                            "-c", "commit.gpgSign=false", "-c", "tag.gpgSign=false",
                                            "-c", "core.autocrlf=false", *args])
        git("init", "-q")
        (cls.repo / "LICENSE").write_text("LicenseRef-MITNC-1.0")
        git("add", ".")
        git("commit", "-qm", "historical")
        git("tag", "v0.9.0")
        (cls.repo / "LICENSE").write_bytes((ROOT / "LICENSE").read_bytes())
        for doc in ("README.md", "README_EN.md"):
            (cls.repo / doc).write_text("[MIT](LICENSE) [version](/releases/tag/v1.0.0)")
        (cls.repo / "CHANGELOG.md").write_text("## [v1.0.0]")
        git("add", ".")
        git("commit", "-qm", "release")
        git("tag", "-a", "v1.0.0", "-m", "annotated")
        cls.sha = git("rev-parse", "HEAD").decode().strip()
        (cls.repo / "README.md").write_text("newer changes")
        git("commit", "-qam", "later work")

    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = Path(folder.name)
        self.archive = self.folder / "sample-v1.0.0.zip"
        self.manifest = self.folder / "SHA256SUMS.txt"
        self.files = {p.name: p.read_bytes() for p in self.repo.iterdir() if p.is_file()}
        self.files["README.md"] = self.files["README_EN.md"]

    def pack(self, comment=None):
        with zipfile.ZipFile(self.archive, "w") as z:
            z.comment = (comment or self.sha).encode()
            for name, data in self.files.items():
                z.writestr("sample/" + name, data)
        self.manifest.write_text(hashlib.sha256(self.archive.read_bytes()).hexdigest()
                                 + "  " + self.archive.name + "\n")

    def check(self, code, *args):
        p = subprocess.run([sys.executable, "-B", CLI, self.repo, "sample", "v1.0.0",
                            self.folder, *args], capture_output=True, text=True)
        result = json.loads(p.stdout)
        self.assertEqual(p.returncode, code, result)
        self.assertEqual(result["status"], ["PASS", "FAIL", "INCOMPLETE"][code])
        return result

    def test_history_and_newer_head(self):
        self.pack()
        r = self.check(0, "--previous", "v0.9.0")
        self.assertTrue(r["historical"]["different"])
        self.assertNotEqual(r["baseline"], r["commit"])

    def test_license_drift(self):
        self.pack()
        self.assertFalse(self.check(1, "--baseline", "v0.9.0")["checks"]["license_matches"])

    def test_rehashed_change(self):
        self.files["LICENSE"] += b"extra condition"
        self.pack()
        self.assertEqual(self.check(1)["zip"]["changed"], 1)

    def test_missing_and_extra(self):
        self.files["other"] = self.files.pop("README.md")
        self.pack()
        r = self.check(1)["zip"]
        self.assertEqual((r["extra"], r["missing"]), (1, 1))

    def test_wrong_tag(self):
        self.pack("1" * 40)
        self.assertFalse(self.check(1)["checks"]["zip_commit"])

    def test_digest(self):
        self.pack()
        self.manifest.write_text("0" * 64 + "  " + self.archive.name)
        self.assertFalse(self.check(1)["checks"]["hashes"])

    def test_duplicate_manifest(self):
        self.pack()
        self.manifest.write_text(self.manifest.read_text() * 2)
        self.check(2)

    def test_unsafe_path(self):
        self.files["../outside"] = b"x"
        self.pack()
        self.check(2)
        self.assertFalse((self.folder / "outside").exists())

    def test_missing_manifest(self):
        self.check(2)
