import importlib.util
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "skills" / "project-memory" / "scripts" / "workflow.py"
SPEC = importlib.util.spec_from_file_location("workflow", SCRIPT)
WORKFLOW = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(WORKFLOW)


class WorkflowTests(unittest.TestCase):
    def test_create_only_requested_record_preserving_project_owners(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "AGENTS.md").write_text("Current owner\n", encoding="utf-8")
            (root / "results").mkdir()
            result = WORKFLOW.scaffold(root, "results/sort-trial.md", "Numeric sorting trial")
            self.assertEqual(result["status"], "draft")
            self.assertFalse(result["activation_checked"])
            self.assertFalse(result["existing_files_edited"])
            self.assertEqual((root / "AGENTS.md").read_text(), "Current owner\n")
            self.assertEqual(set(p.relative_to(root).as_posix() for p in root.rglob("*")),
                             {"AGENTS.md", "results", "results/sort-trial.md"})
            self.assertTrue((root / "results/sort-trial.md").read_text().startswith("# Numeric sorting trial\n"))

    def test_check_and_failed_inputs_leave_no_artifacts(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.assertTrue(WORKFLOW.scaffold(root, "trial.md", "Trial", check=True)["check_only"])
            for output in ("../trial.md", str(root / "trial.md"), "missing/trial.md", "trial.json", "."):
                with self.subTest(output=output), self.assertRaises(ValueError):
                    WORKFLOW.scaffold(root, output, "Trial")
            for title in ("", "a\nb", "a" * 161):
                with self.subTest(title=title), self.assertRaises(ValueError):
                    WORKFLOW.scaffold(root, "trial.md", title)
            self.assertEqual(list(root.iterdir()), [])

    def test_existing_record_is_not_overwritten(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "trial.md"
            path.write_text("Prior failures\n", encoding="utf-8")
            with self.assertRaises(ValueError):
                WORKFLOW.scaffold(tmp, "trial.md", "Replacement")
            self.assertEqual(path.read_text(), "Prior failures\n")

    def test_inactive_draft_cannot_become_host_instructions(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "docs").mkdir()
            for output in ("AGENTS.md", "AGENTS.override.md", "CLAUDE.md", "CLAUDE.local.md", "SKILL.md",
                           "GEMINI.md", "copilot-instructions.md", ".claude/rules/trial.md",
                           ".github/copilot-instructions.md", "docs/.tool/trial.md",
                           "docs/agents.md", "docs/Claude.md", "docs/skill.md"):
                with self.subTest(output=output), self.assertRaises(ValueError):
                    WORKFLOW.scaffold(root, output, "Inactive trial")
            self.assertEqual(list((root / "docs").iterdir()), [])
            self.assertEqual(list(root.iterdir()), [root / "docs"])

    def test_symlink_destinations_and_parents_refused(self):
        with tempfile.TemporaryDirectory() as tmp, tempfile.TemporaryDirectory() as external:
            root = Path(tmp)
            outside = Path(external)
            (root / "linked").symlink_to(outside, target_is_directory=True)
            (root / "trial.md").symlink_to(outside / "absent.md")
            for output in ("linked/trial.md", "trial.md"):
                with self.subTest(output=output), self.assertRaises(ValueError):
                    WORKFLOW.scaffold(root, output, "Trial")
            self.assertEqual(list(outside.iterdir()), [])

    def test_installed_copy_runs_without_source_checkout(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            installed = root / "workflow.py"
            installed.write_bytes(SCRIPT.read_bytes())
            result = subprocess.run([sys.executable, str(installed), "--root", str(root),
                                     "--output", "trial.md", "--title", "Trial"],
                                    capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertTrue((root / "trial.md").is_file())


if __name__ == "__main__":
    unittest.main()
