import importlib.util
import json
from pathlib import Path
import tempfile
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("installer", ROOT / "tools" / "install.py")
INSTALLER = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(INSTALLER)


class InstallationTests(unittest.TestCase):
    def test_both_hosts_receive_self_contained_bundle_and_preserve_instructions(self):
        with tempfile.TemporaryDirectory() as tmp:
            project = Path(tmp)
            for name in ("AGENTS.md", "CLAUDE.md"):
                (project / name).write_text("Existing instructions\n", encoding="utf-8")
            result = INSTALLER.install("both", project)
            for value in result["destinations"]:
                destination = Path(value)
                self.assertTrue((destination / "SKILL.md").is_file())
                self.assertTrue((destination / "scripts" / "graph.py").is_file())
                self.assertTrue((destination / "LICENSE").is_file())
                manifest = json.loads((destination / ".installation.json").read_text())
                self.assertEqual(manifest["format"], 1)
                self.assertNotIn("__pycache__", " ".join(manifest["files"]))
            self.assertFalse((project / ".project-memory").exists())
            self.assertEqual((project / "AGENTS.md").read_text(), "Existing instructions\n")
            self.assertEqual((project / "CLAUDE.md").read_text(), "Existing instructions\n")

    def test_installed_demo_runs_without_repository_layout_or_project_writes(self):
        with tempfile.TemporaryDirectory() as tmp:
            project = Path(tmp)
            installed = INSTALLER.install("codex", project)
            demo = Path(installed["destinations"][0]) / "scripts" / "demo.py"
            completed = subprocess.run([sys.executable, str(demo)], cwd=project,
                                       text=True, capture_output=True, timeout=60)
            self.assertEqual(completed.returncode, 0, completed.stderr + completed.stdout)
            result = json.loads(completed.stdout)
            self.assertTrue(result["later_test_passed"])
            self.assertTrue(result["backup_restored"])
            self.assertFalse((project / ".project-memory").exists())
            self.assertEqual({p.name for p in project.iterdir()}, {".agents"})

    def test_existing_install_is_never_overwritten(self):
        with tempfile.TemporaryDirectory() as tmp:
            destination = Path(tmp) / ".claude" / "skills" / "project-memory"
            destination.mkdir(parents=True)
            (destination / "keep.txt").write_text("keep", encoding="utf-8")
            with self.assertRaises(ValueError):
                INSTALLER.install("both", tmp)
            self.assertFalse((Path(tmp) / ".agents").exists())
            self.assertEqual((destination / "keep.txt").read_text(), "keep")

    def test_check_only_leaves_no_files(self):
        with tempfile.TemporaryDirectory() as tmp:
            result = INSTALLER.install("both", tmp, check=True)
            self.assertTrue(result["check_only"])
            self.assertEqual(list(Path(tmp).iterdir()), [])

    def test_symlink_parent_refused(self):
        with tempfile.TemporaryDirectory() as tmp, tempfile.TemporaryDirectory() as external:
            try:
                (Path(tmp) / ".agents").symlink_to(external, target_is_directory=True)
            except OSError:
                self.skipTest("Symlink creation is unavailable")
            with self.assertRaises(ValueError):
                INSTALLER.install("codex", tmp)
            self.assertEqual(list(Path(external).iterdir()), [])


if __name__ == "__main__":
    unittest.main()
