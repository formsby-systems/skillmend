import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

SCRIPT = Path(__file__).resolve().parents[1] / "skills/project-memory/scripts/remember.py"
SPEC = importlib.util.spec_from_file_location("remember_helper", SCRIPT)
HELPER = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(HELPER)


class RememberTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name).resolve()
        (self.root / "docs").mkdir()
        (self.root / "docs/result.txt").write_text("The synthetic sorting test failed on numeric strings.\n", encoding="utf-8")
        HELPER.RUNTIME.Graph.init(self.root, "Exercise simple sourced capture", ["docs"])
        self.graph = HELPER.RUNTIME.Graph(self.root)

    def tearDown(self):
        self.temp.cleanup()

    def note(self, key="first", text="Sort numeric score strings by their numeric key", origins=None):
        return HELPER.remember(self.root, "lesson", text, ["docs/result.txt"], key, origins)

    def test_one_command_captures_evidence_and_replays_after_progress(self):
        first = self.note()
        self.note("second", "A later observation")
        (self.root / "docs/result.txt").unlink()
        self.assertEqual(first, self.note())
        self.assertEqual(2, self.graph.prepare()["base"]["event_count"])
        self.assertEqual(b"The synthetic sorting test failed on numeric strings.\n",
                         self.graph.source_bytes("s:1:1"))

    def test_changed_input_cannot_reuse_key(self):
        self.note()
        with self.assertRaises(HELPER.RUNTIME.GraphError) as caught:
            self.note(text="Different interpretation")
        self.assertEqual("idempotency_conflict", caught.exception.code)

    def test_pending_stale_proposal_is_not_silently_rebased(self):
        self.note()
        path = self.root / ".project-memory/proposals/first.json"
        saved = json.loads(path.read_text())
        saved["input"]["text"] = "Pending unrelated interpretation"
        saved["proposal"]["records"][0]["text"] = saved["input"]["text"]
        saved["proposal"]["key"] = "pending"
        (path.parent / "pending.json").write_text(json.dumps(saved), encoding="utf-8")
        with self.assertRaises(HELPER.RUNTIME.GraphError) as caught:
            self.note("pending", saved["input"]["text"])
        self.assertEqual("stale_base", caught.exception.code)

    def test_explicit_origin_builds_a_relationship(self):
        first = self.note()
        second = self.note("second", "A tested procedure based on the earlier lesson", [first["records"][0]])
        edges = self.graph.explain(second["records"][0])["edges"]
        self.assertEqual(first["records"][0], edges[0]["to"])

    def test_snapshot_refuses_before_staging(self):
        self.note()
        backup = self.root / "backup"
        destination = self.root / "restored"
        self.graph.backup(backup)
        HELPER.RUNTIME.Graph.restore(self.root, backup, destination)
        with self.assertRaises(HELPER.RUNTIME.GraphError) as caught:
            HELPER.remember(destination, "lesson", "No snapshot writes", ["docs/result.txt"], "nope")
        self.assertEqual("read_only_store", caught.exception.code)
        self.assertFalse((destination / ".project-memory/proposals").exists())

    def test_cli_returns_record_without_manual_json(self):
        result = subprocess.run([sys.executable, str(SCRIPT), "--root", str(self.root), "--key", "simple",
                                 "--text", "Check multi-digit numeric scores", "--source", "docs/result.txt"],
                                capture_output=True, text=True, timeout=15)
        self.assertEqual(0, result.returncode, result.stderr)
        self.assertEqual(["n:1:1"], json.loads(result.stdout)["records"])

    def test_retry_syncs_proposal_directories_before_committing(self):
        self.note()
        seen = []
        real_sync = HELPER.sync_directory
        real_add = HELPER.RUNTIME.Graph.add

        def sync(path):
            seen.append(Path(path).name)
            real_sync(path)

        def add(graph, proposal):
            self.assertEqual([".project-memory", "proposals"], seen)
            return real_add(graph, proposal)

        with mock.patch.object(HELPER, "sync_directory", side_effect=sync), mock.patch.object(HELPER.RUNTIME.Graph, "add", new=add):
            self.note()


if __name__ == "__main__":
    unittest.main()
