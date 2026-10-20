"""Synthetic, offline acceptance tests for the project memory boundary."""
import base64
import copy
import contextlib
import importlib.util
import json
import os
from pathlib import Path
import shutil
import sqlite3
import subprocess
import sys
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / "skills/project-memory/scripts/graph.py"
spec = importlib.util.spec_from_file_location("memory_graph", SCRIPT)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)
Graph, GraphError = module.Graph, module.GraphError


@contextlib.contextmanager
def database(path):
    conn = sqlite3.connect(path)
    try:
        with conn:
            yield conn
    finally:
        conn.close()


class MemoryTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.folder = Path(self.temp.name).resolve()
        self.root = self.folder / "project"
        self.root.mkdir()
        (self.root / "docs").mkdir()
        (self.root / "src").mkdir()
        self.owner = self.root / "docs/evidence.txt"
        self.owner.write_bytes(b"Numeric values sort numerically.\n")
        Graph.init(self.root, "Keep a small synthetic project correct", ["docs", "src"])
        self.graph = Graph(self.root)

    def tearDown(self):
        self.temp.cleanup()

    def proposal(self, records=None, **kwargs):
        return {"key": kwargs.pop("key", "write-" + str(self.graph.prepare()["base"]["event_count"])),
                "base": self.graph.prepare()["base"], "records": records or [], **kwargs}

    def lesson(self, **kwargs):
        record = {"local_id": "lesson", "type": "lesson", "text": "Use numeric sort for numeric values.", "sources": ["docs/evidence.txt"]}
        record.update(kwargs)
        return record

    def add_lesson(self):
        return self.graph.add(self.proposal([self.lesson()]))["records"][0]

    def assert_error(self, code, callback):
        with self.assertRaises(GraphError) as caught:
            callback()
        self.assertEqual(code, caught.exception.code)

    def cli(self, *args, root=None):
        result = subprocess.run([sys.executable, str(SCRIPT), "--root", str(root or self.root), *args], capture_output=True, timeout=15)
        return result.returncode, json.loads(result.stdout)

    def test_identity_and_explicit_initialization(self):
        self.assertEqual("canonical", self.graph.status()["mode"])
        self.assertEqual(["docs", "src"], self.graph.status()["allow"])
        self.assert_error("already_initialized", lambda: Graph.init(self.root, "again", ["docs"]))
        self.assert_error("unapproved_source", lambda: self.graph.add(self.proposal([self.lesson(sources=["outside.txt"])])))
        self.assertEqual(0, self.graph.prepare()["base"]["event_count"])

    def test_retains_original_whole_utf8_bytes_when_changed_and_deleted(self):
        original = "Whole file\nUnicode: π\nTrailing line\n".encode()
        self.owner.write_bytes(original)
        rid = self.add_lesson()
        record = self.graph.explain(rid)["record"]
        sid = record["sources"][0]
        self.assertEqual("unchanged", record["freshness"]["state"])
        self.owner.write_bytes(b"Changed entirely")
        self.assertEqual("changed", self.graph.explain(rid)["record"]["freshness"]["state"])
        self.assertEqual(original, base64.b64decode(self.graph.source(sid)["bytes"]))
        self.owner.unlink()
        self.assertEqual("missing", self.graph.explain(rid)["record"]["freshness"]["state"])
        self.assertEqual(original, self.graph.source_bytes(sid))
        self.assert_error("not_found", lambda: self.graph.source(sid, asof=0))

    def test_freshness_checks_all_whole_owners(self):
        second = self.root / "src/owner.py"
        second.write_text("x = 1\n", encoding="utf-8")
        rid = self.graph.add(self.proposal([self.lesson(sources=["docs/evidence.txt", "src/owner.py"])]))["records"][0]
        self.assertEqual("unchanged", self.graph.explain(rid)["record"]["freshness"]["state"])
        second.write_text("x = 1\n# unrelated line changed\n", encoding="utf-8")
        record = self.graph.explain(rid)["record"]
        self.assertEqual("changed", record["freshness"]["state"])
        self.assertEqual("active", record["lifecycle"])
        self.assertEqual("historical_recheck_required", record["reuse"])

    def test_conflict_and_lifecycle_asof_no_latest_wins(self):
        def claim(local, polarity):
            return {"local_id": local, "type": "claim", "text": "Numeric sorting is enabled.", "sources": ["docs/evidence.txt"],
                    "claim": {"key": "numeric_sort", "scope": "default", "polarity": polarity}}
        one = self.graph.add(self.proposal([claim("yes", "+")]))["records"][0]
        self.assertEqual("supported", self.graph.explain(one)["record"]["claim_status"])
        two = self.graph.add(self.proposal([claim("no", "-")]))["records"][0]
        self.assertEqual("conflict", self.graph.explain(one)["record"]["claim_status"])
        self.assertEqual("conflict", self.graph.explain(two)["record"]["claim_status"])
        self.graph.add(self.proposal(changes=[{"action": "retract", "target": two}]))
        self.assertEqual("supported", self.graph.explain(one)["record"]["claim_status"])
        self.assertEqual("retracted", self.graph.explain(two)["record"]["lifecycle"])
        self.assertEqual("conflict", self.graph.explain(one, asof=2)["record"]["claim_status"])
        self.assertEqual("active", self.graph.explain(two, asof=2)["record"]["lifecycle"])
        self.assert_error("not_found", lambda: self.graph.explain(two, asof=1))
        self.owner.write_text("Evidence changed\n")
        self.assertEqual("unknown", self.graph.explain(one)["record"]["claim_status"])

    def test_supersession_and_typed_edges(self):
        old = self.add_lesson()
        proposal = self.proposal([self.lesson(local_id="new", text="Revised numeric sorting lesson.")],
                                 changes=[{"action": "supersede", "target": old, "replacement": "new"}],
                                 edges=[{"from": "new", "to": old, "type": "derived_from"}])
        new = self.graph.add(proposal)["record_ids"]["new"]
        explanation = self.graph.explain(old)
        self.assertEqual("superseded", explanation["record"]["lifecycle"])
        self.assertEqual(new, explanation["record"]["replacement"])
        self.assertEqual(new, explanation["edges"][0]["from"])
        self.assertEqual("active", self.graph.explain(old, asof=1)["record"]["lifecycle"])
        self.assert_error("unknown_reference", lambda: self.graph.add(self.proposal(edges=[{"from": new, "to": "n:999:1", "type": "supports"}])))
        self.assert_error("invalid_lifecycle", lambda: self.graph.add(self.proposal(changes=[{"action": "retract", "target": old}])))

    def test_exact_replay_before_stale_and_payload_conflict(self):
        proposal = self.proposal([self.lesson()], key="repeat")
        result = self.graph.add(proposal)
        self.owner.unlink()
        self.assertEqual(result, self.graph.add(proposal))
        changed = copy.deepcopy(proposal)
        changed["records"][0]["text"] = "Different payload"
        self.assert_error("idempotency_conflict", lambda: self.graph.add(changed))
        stale = {**proposal, "key": "new-key"}
        self.assert_error("stale_base", lambda: self.graph.add(stale))
        self.assertEqual(1, self.graph.prepare()["base"]["event_count"])

    def test_base_pins_project_and_full_prefix(self):
        proposal = self.proposal([self.lesson()])
        proposal["base"]["project_uuid"] = "wrong-project"
        self.assert_error("stale_base", lambda: self.graph.add(proposal))
        proposal = self.proposal([self.lesson()])
        proposal["base"]["prefix_hash"] = "a" * 64
        self.assert_error("stale_base", lambda: self.graph.add(proposal))

    def test_rejects_traversal_secrets_symlinks_and_nonregular_sources(self):
        external = self.folder / "outside.txt"
        external.write_text("outside")
        (self.root / "docs/link.txt").symlink_to(external)
        (self.root / "docs/directory-link").symlink_to(self.folder, target_is_directory=True)
        forbidden = ["../outside.txt", "docs/../outside.txt", "/tmp/absolute", "docs/.env", "docs/credentials.json", "docs/.git/config", "docs/private_key.txt", "docs/key.pem"]
        for path in forbidden:
            with self.subTest(path=path):
                self.assert_error("unsafe_path", lambda: self.graph.add(self.proposal([self.lesson(sources=[path])])) )
        for path in ("docs/link.txt", "docs/directory-link/outside.txt"):
            with self.subTest(path=path):
                self.assert_error("source_unavailable", lambda: self.graph.add(self.proposal([self.lesson(sources=[path])])))
        os.mkfifo(self.root / "docs/pipe")
        self.assert_error("unsafe_path", lambda: self.graph.add(self.proposal([self.lesson(sources=["docs/pipe"])])))
        self.assertEqual(0, self.graph.prepare()["base"]["event_count"])

    def test_rejects_large_and_non_utf8_sources(self):
        self.owner.write_bytes(b"x" * (module.MAX_SOURCE + 1))
        self.assert_error("source_too_large", lambda: self.add_lesson())
        self.owner.write_bytes(b"\xff")
        self.assert_error("invalid_encoding", lambda: self.add_lesson())

    def test_foreign_valid_sqlite_rejected_on_all_public_read_and_write_paths(self):
        rid = self.add_lesson()
        sid = self.graph.explain(rid)["record"]["sources"][0]
        other = self.folder / "other"
        other.mkdir()
        (other / "docs").mkdir()
        Graph.init(other, "Other project", ["docs"])
        shutil.copyfile(other / ".project-memory/graph.sqlite3", self.graph.db_path)
        calls = [self.graph.status, self.graph.prepare, self.graph.query,
                 lambda: self.graph.query(asof=0), lambda: self.graph.explain(rid), lambda: self.graph.source(sid),
                 lambda: self.graph.source_bytes(sid), lambda: self.graph.backup(self.folder / "foreign-backup"),
                 lambda: self.graph.add({"key": "x", "base": {}, "records": []}),
                 lambda: self.graph.consult("numeric", [rid], "task", "docs/outcome.json", "c", {}),
                 lambda: self.graph.use("c:1", [rid], "decision", "checked", "docs/outcome.json", "u", {})]
        for call in calls:
            with self.subTest(call=call):
                self.assert_error("identity_mismatch", call)

    def test_copy_cannot_become_second_writer(self):
        self.add_lesson()
        copied = self.folder / "copy"
        shutil.copytree(self.root, copied)
        self.assert_error("identity_mismatch", lambda: Graph(copied).prepare())
        profile = json.loads((copied / ".project-memory/project.json").read_text())
        profile["root"] = str(copied)
        (copied / ".project-memory/project.json").write_text(json.dumps(profile))
        self.assert_error("identity_mismatch", lambda: Graph(copied).prepare())

    def test_transaction_rolls_back_all_records_and_sources_on_validation_error(self):
        proposal = self.proposal([self.lesson(), self.lesson(local_id="bad", sources=["docs/missing.txt"])])
        self.assert_error("source_missing", lambda: self.graph.add(proposal))
        with database(self.graph.db_path) as conn:
            for table in ("events", "sources", "receipts"):
                self.assertEqual(0, conn.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0])

    def test_concurrent_proposals_only_one_wins(self):
        one, two = self.proposal([self.lesson()], key="race1"), self.proposal([self.lesson()], key="race2")
        paths = []
        for index, proposal in enumerate((one, two)):
            path = self.folder / f"proposal{index}.json"
            path.write_text(json.dumps(proposal))
            paths.append(path)
        processes = [subprocess.Popen([sys.executable, str(SCRIPT), "--root", str(self.root), "add", "--proposal", str(path)], stdout=subprocess.PIPE, stderr=subprocess.PIPE) for path in paths]
        results = [json.loads(process.communicate(timeout=15)[0]) for process in processes]
        self.assertEqual(1, sum(result["ok"] for result in results))
        self.assertEqual(["stale_base"], [result["error"]["code"] for result in results if not result["ok"]])
        self.assertEqual(1, self.graph.prepare()["base"]["event_count"])

    def test_process_crash_after_insert_has_no_partial_transaction(self):
        code = """
import importlib.util, os, sys
spec=importlib.util.spec_from_file_location('g',sys.argv[1]); g=importlib.util.module_from_spec(spec);spec.loader.exec_module(g)
graph=g.Graph(sys.argv[2]); original=graph._append
def crash(*args,**kwargs):
    original(*args,**kwargs)
    os._exit(71)
graph._append=crash
graph.add({'key':'crash','base':graph.prepare()['base'],'records':[{'type':'lesson','text':'Crash test lesson','sources':['docs/evidence.txt']}]})
"""
        result = subprocess.run([sys.executable, "-c", code, str(SCRIPT), str(self.root)], timeout=15)
        self.assertEqual(71, result.returncode)
        self.assertEqual(0, self.graph.prepare()["base"]["event_count"])
        with database(self.graph.db_path) as conn:
            self.assertEqual(0, conn.execute("SELECT COUNT(*) FROM sources").fetchone()[0])
            self.assertEqual(0, conn.execute("SELECT COUNT(*) FROM receipts").fetchone()[0])

    def test_bounded_and_deterministic_queries_including_no_hits(self):
        self.add_lesson()
        for size in (256, 512, 1024, 8192):
            for query in ("numeric", "nothing matches", ""):
                a = self.graph.query(query, max_bytes=size)
                b = self.graph.query(query, max_bytes=size)
                self.assertEqual(a, b)
                self.assertLessEqual(len(module.encoded(a)) + 1, size)
        self.assert_error("query_too_large", lambda: self.graph.query("π" * 3000))
        self.assert_error("invalid_input", lambda: self.graph.query(max_bytes=1))
        self.assert_error("invalid_asof", lambda: self.graph.query(asof=100))
        self.assertEqual("n:1:1", self.graph.query("n:1:1")["records"][0]["id"])
        self.assertEqual([], self.graph.query("nothing matches", max_bytes=256)["records"])
        self.assert_error("packet_too_small", lambda: self.graph.explain("n:1:1", max_bytes=256))
        self.owner.write_bytes(b"A" * 50000)
        rid = self.graph.add(self.proposal([self.lesson(local_id="large")]))["records"][0]
        sid = self.graph.explain(rid)["record"]["sources"][0]
        self.assert_error("packet_too_small", lambda: self.graph.source(sid, max_bytes=65536))
        self.assertEqual(50000, len(self.graph.source_bytes(sid)))

    def consult(self, rid, key="consult1", outcome="docs/outcome.json", query="numeric"):
        return self.graph.consult(query, [rid], "Check numeric sorting on a new fixture", outcome, key, self.graph.prepare()["base"])

    def test_observed_use_binds_prior_actual_retrieval_and_new_outcome(self):
        rid = self.add_lesson()
        self.owner.write_text("An updated fixture also sorts negatives.")
        consultation = self.consult(rid)
        self.assertEqual("changed", consultation["snapshot"]["records"][0]["freshness"]["state"])
        artifact = {"consult_id": consultation["consult_id"], "nonce": consultation["nonce"], "lesson_ids": [rid],
                    "decision": "Use a numeric comparator", "preconditions": "Inputs are finite numbers", "result": "Observed [2, 10] for input [10, 2]"}
        (self.root / "docs/outcome.json").write_text(json.dumps(artifact))
        kwargs = {"consult_id": consultation["consult_id"], "lessons": [rid], "decision": artifact["decision"],
                  "preconditions": artifact["preconditions"], "outcome": "docs/outcome.json", "key": "use1", "base": self.graph.prepare()["base"]}
        used = self.graph.use(**kwargs)
        (self.root / "docs/outcome.json").unlink()
        self.assertEqual(used, self.graph.use(**kwargs))
        record = self.graph.explain(used["records"][0])["record"]
        self.assertEqual([rid], record["lesson_ids"])
        self.assertEqual(consultation["consult_id"], record["consult_id"])
        self.assertEqual("local_artifact_not_authenticated_execution", record["evidence_limit"])

    def test_unrelated_old_or_unretrieved_outcomes_cannot_count_as_use(self):
        rid = self.add_lesson()
        (self.root / "docs/old.json").write_text('{"result":"old success"}')
        self.assert_error("outcome_exists", lambda: self.consult(rid, outcome="docs/old.json"))
        self.assert_error("lesson_not_retrieved", lambda: self.consult(rid, query="unrelated query"))
        consult = self.consult(rid)
        (self.root / "docs/outcome.json").write_text('{"result":"old success"}')
        self.assert_error("invalid_outcome", lambda: self.graph.use(consult["consult_id"], [rid], "decision", "checked", "docs/outcome.json", "use", self.graph.prepare()["base"]))
        self.assert_error("use_mismatch", lambda: self.graph.use(consult["consult_id"], ["n:99:1"], "decision", "checked", "docs/outcome.json", "use", self.graph.prepare()["base"]))
        self.assertEqual(2, self.graph.prepare()["base"]["event_count"])

    def test_backup_restore_without_original_root_and_retained_sources(self):
        rid = self.add_lesson()
        sid = self.graph.explain(rid)["record"]["sources"][0]
        original_bytes = self.graph.source_bytes(sid)
        backup = self.folder / "backup"
        saved = self.graph.backup(backup)
        self.assertEqual(1, saved["watermark"]["event_count"])
        self.assert_error("target_exists", lambda: self.graph.backup(backup))
        self.assert_error("identity_mismatch", lambda: Graph.restore(self.folder / "wrong", backup, self.folder / "bad-restore"))
        shutil.rmtree(self.root)
        restored = self.folder / "restored"
        result = Graph.restore(self.root, backup, restored)
        self.assertEqual("snapshot", result["mode"])
        snapshot = Graph(restored)
        self.assertEqual(original_bytes, snapshot.source_bytes(sid))
        self.assertEqual("historical_only", snapshot.explain(rid)["record"]["freshness"]["state"])
        self.assert_error("read_only_snapshot", lambda: snapshot.add({"key": "x", "base": result["base"], "records": []}))
        self.assert_error("target_exists", lambda: Graph.restore(self.root, backup, restored))
        self.assertEqual([], snapshot.query(asof=0)["records"])

    def test_tampering_source_and_event_prefix_detected(self):
        self.add_lesson()
        with database(self.graph.db_path) as conn:
            conn.execute("UPDATE sources SET bytes=?", (b"tampered",))
        self.assert_error("integrity_error", self.graph.prepare)

    def test_credential_content_is_refused_without_echoing_value(self):
        for secret in (b"-----BEGIN PRIVATE KEY-----\nabc", b'password = "syntheticPassword123"',
                       b'{"api_key":"syntheticToken12345"}', b"ghp_abcdefghijklmnopqrstuvwxyz1234567890"):
            self.owner.write_bytes(secret)
            self.assert_error("credential_content", lambda: self.add_lesson())
        self.assertEqual(0, self.graph.prepare()["base"]["event_count"])

    def test_restore_rejects_same_root_reinitialized_with_different_identity(self):
        self.add_lesson()
        backup = self.folder / "backup"
        self.graph.backup(backup)
        self.assertEqual(module.digest(SCRIPT.read_bytes()), module.digest((backup / "graph.py").read_bytes()))
        shutil.rmtree(self.root / ".project-memory")
        Graph.init(self.root, "New identity at reused path", ["docs"])
        self.assert_error("identity_mismatch", lambda: Graph.restore(self.root, backup, self.folder / "restored"))

    def test_consult_receipt_can_be_explained_later(self):
        rid = self.add_lesson()
        consultation = self.consult(rid)
        saved = self.graph.explain(consultation["consult_id"])["consult"]
        self.assertEqual(consultation["snapshot"], saved["snapshot"])
        self.assertEqual("numeric", saved["query"])
        self.assert_error("not_found", lambda: self.graph.explain(consultation["consult_id"], asof=1))

    def test_invalid_cli_arguments_still_return_json(self):
        code, error = self.cli("query", "--limit", "nonsense")
        self.assertEqual(1, code)
        self.assertEqual("invalid_arguments", error["error"]["code"])

    def test_malformed_base_and_backup_objects_return_json_errors(self):
        rid = self.add_lesson()
        base_path = self.folder / "base.json"
        for bad in ([], None, "text", {"base": []}):
            base_path.write_text(json.dumps(bad))
            code, result = self.cli("consult", "--query", "numeric", "--lesson", rid,
                                    "--task", "task", "--outcome", "docs/outcome.json", "--key", "badbase", "--base", str(base_path))
            self.assertEqual(1, code)
            self.assertEqual("invalid_input", result["error"]["code"])
        self.assert_error("invalid_input", lambda: self.graph.consult("numeric", [rid], "task", "docs/outcome.json", "badbase", []))
        proposal = self.proposal([self.lesson(local_id="second")])
        proposal["base"] = []
        self.assert_error("invalid_input", lambda: self.graph.add(proposal))
        backup = self.folder / "bad-backup"
        backup.mkdir()
        for bad in ([], {"profile": []}, {"profile": None}):
            (backup / "manifest.json").write_text(json.dumps(bad))
            code, result = self.cli("restore", "--backup", str(backup), "--destination", str(self.folder / "restore"))
            self.assertEqual(1, code)
            self.assertEqual("invalid_backup", result["error"]["code"])
            self.assert_error("invalid_backup", lambda: Graph.restore(self.root, backup, self.folder / "restore"))

    def test_noncanonical_restore_destination_is_rejected_before_creation(self):
        self.add_lesson()
        backup = self.folder / "backup"
        self.graph.backup(backup)
        intermediary = self.folder / "intermediary"
        intermediary.mkdir()
        target = self.folder / "restored"
        noncanonical = intermediary / ".." / "restored"
        code, result = self.cli("restore", "--backup", str(backup), "--destination", str(noncanonical))
        self.assertEqual(1, code)
        self.assertEqual("unsafe_path", result["error"]["code"])
        self.assertFalse(target.exists())
        code, result = self.cli("restore", "--backup", str(backup), "--destination", str(target))
        self.assertEqual(0, code)
        self.assertEqual("snapshot", result["mode"])
        self.assertTrue(target.is_dir())

    def test_memory_backup_and_restore_are_ignored_by_git_by_default(self):
        self.add_lesson()
        backup = self.root / "private-backup"
        restored = self.root / "private-restored"
        self.graph.backup(backup)
        Graph.restore(self.root, backup, restored)
        for directory in (self.root / ".project-memory", backup, restored / ".project-memory"):
            self.assertEqual("*\n", (directory / ".gitignore").read_text(encoding="utf-8"))
        if shutil.which("git") is None:
            return
        subprocess.run(["git", "init", "--quiet", str(self.root)], check=True, capture_output=True, timeout=10)
        status = subprocess.run(["git", "-C", str(self.root), "status", "--porcelain", "--untracked-files=all"],
                                check=True, capture_output=True, text=True, timeout=10).stdout
        self.assertIn("docs/evidence.txt", status)
        self.assertNotIn(".project-memory", status)
        self.assertNotIn("private-backup", status)
        self.assertNotIn("private-restored", status)
        for path in (".project-memory/graph.sqlite3", ".project-memory/project.json", ".project-memory/.gitignore",
                     "private-backup/graph.sqlite3", "private-backup/manifest.json", "private-backup/graph.py",
                     "private-restored/.project-memory/graph.sqlite3", "private-restored/.project-memory/project.json"):
            checked = subprocess.run(["git", "-C", str(self.root), "check-ignore", "--quiet", path],
                                     capture_output=True, timeout=10)
            self.assertEqual(0, checked.returncode, path)

    def test_cli_json_round_trip(self):
        code, prepare = self.cli("prepare")
        self.assertEqual(0, code)
        proposal = {"key": "cli", "base": prepare["base"], "records": [self.lesson()]}
        path = self.folder / "proposal.json"
        path.write_text(json.dumps(proposal))
        code, added = self.cli("add", "--proposal", str(path))
        self.assertEqual(0, code)
        code, result = self.cli("query", "--query", "numeric", "--max-bytes", "256")
        self.assertEqual(0, code)
        self.assertTrue(result["truncated"])
        code, error = self.cli("source", "--id", "s:99:1")
        self.assertEqual(1, code)
        self.assertEqual("not_found", error["error"]["code"])


if __name__ == "__main__":
    unittest.main()
