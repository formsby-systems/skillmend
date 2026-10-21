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
import threading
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

    def test_reader_source_checks_release_sqlite_and_keep_original_prefix(self):
        for operation in ("query", "explain"):
            with self.subTest(operation=operation):
                old = self.add_lesson()
                cutoff = self.graph.prepare()["base"]["event_count"]
                correction = self.proposal(
                    [self.lesson(local_id="new", text="Revised numeric sorting procedure.")],
                    changes=[{"action": "supersede", "target": old, "replacement": "new"}])
                reader = Graph(self.root)
                entered, release, written = threading.Event(), threading.Event(), threading.Event()
                original = reader._read_file
                results, errors = {}, []

                def paused_source(*args):
                    entered.set()
                    if not release.wait(10):
                        raise TimeoutError("Source-check release not received")
                    return original(*args)

                def read():
                    try:
                        results["reader"] = getattr(reader, operation)(old)
                    except BaseException as exc:
                        errors.append(exc)

                def write():
                    try:
                        results["writer"] = Graph(self.root).add(correction)
                    except BaseException as exc:
                        errors.append(exc)
                    finally:
                        written.set()

                reader._read_file = paused_source
                read_thread = threading.Thread(target=read)
                write_thread = threading.Thread(target=write)
                read_thread.start()
                try:
                    self.assertTrue(entered.wait(5), "Reader did not reach external source I/O")
                    write_thread.start()
                    self.assertTrue(written.wait(5), "Source freshness read blocked the writer commit")
                    self.assertFalse(release.is_set())
                finally:
                    release.set()
                    read_thread.join(5)
                    if write_thread.ident is not None:
                        write_thread.join(5)
                self.assertFalse(read_thread.is_alive())
                self.assertFalse(write_thread.is_alive())
                self.assertEqual([], errors)
                answer = results["reader"]
                self.assertEqual(cutoff, answer["asof"])
                selected = answer["records"] if operation == "query" else [answer["record"]]
                self.assertEqual([old], [record["id"] for record in selected])
                self.assertEqual("active", selected[0]["lifecycle"])
                self.assertNotIn("replacement", selected[0])
                self.assertEqual("unchanged", selected[0]["freshness"]["state"])
                latest = self.graph.explain(old)
                self.assertEqual(cutoff + 1, latest["asof"])
                self.assertEqual("superseded", latest["record"]["lifecycle"])
                self.assertEqual(results["writer"]["record_ids"]["new"], latest["record"]["replacement"])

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

    def test_source_change_after_consult_preserves_history_and_truthful_closeout(self):
        rid = self.add_lesson()
        original = self.owner.read_bytes()
        request = {"query": "numeric", "lessons": [rid], "task": "Check numeric sorting on a new fixture",
                   "outcome": "docs/outcome.json", "key": "consult1", "base": self.graph.prepare()["base"]}
        consultation = self.graph.consult(**request)
        before = copy.deepcopy(consultation["snapshot"])
        self.assertEqual("unchanged", before["records"][0]["freshness"]["state"])
        self.owner.write_text("The task changed this owner; later reuse needs a fresh check.")
        artifact = {"consult_id": consultation["consult_id"], "nonce": consultation["nonce"], "lesson_ids": [rid],
                    "decision": "Run the numeric check", "preconditions": "Current numeric inputs checked",
                    "result": "Local outcome recorded after the source changed"}
        (self.root / "docs/outcome.json").write_text(json.dumps(artifact))
        used = self.graph.use(consultation["consult_id"], [rid], artifact["decision"],
                              artifact["preconditions"], "docs/outcome.json", "after-change", self.graph.prepare()["base"])
        self.assertEqual(before, self.graph.explain(consultation["consult_id"])["consult"]["snapshot"])
        self.assertEqual(consultation, self.graph.consult(**request))
        current = self.graph.explain(rid)["record"]
        self.assertEqual("changed", current["freshness"]["state"])
        self.assertEqual("historical_recheck_required", current["reuse"])
        self.assertEqual(original, self.graph.source_bytes(current["sources"][0]))
        outcome = self.graph.explain(used["records"][0])["record"]
        self.assertEqual(consultation["consult_id"], outcome["consult_id"])
        self.assertEqual(artifact, json.loads(self.graph.source_bytes(outcome["sources"][0])))
        self.assertEqual("local_artifact_not_authenticated_execution", outcome["evidence_limit"])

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

    def test_mixed_procedure_lesson_cli_aliases_preserve_binding_and_replay(self):
        receipt = self.graph.add(self.proposal([
            self.lesson(local_id="lesson"),
            self.lesson(local_id="procedure", type="procedure", text="Numeric comparison: parse values, sort, then verify negatives."),
        ]))
        selected = [receipt["record_ids"]["procedure"], receipt["record_ids"]["lesson"]]
        consult_base = self.folder / "consult-base.json"
        consult_base.write_text(json.dumps(self.graph.prepare()))
        arguments = ("consult", "--query", "numeric", "--task", "Verify numeric procedure",
                     "--outcome", "docs/mixed.json", "--key", "mixed-consult", "--base", str(consult_base))
        code, consultation = self.cli(*arguments, "--record", selected[0], "--lesson", selected[1])
        self.assertEqual(0, code)
        saved = self.graph.explain(consultation["consult_id"])["consult"]
        self.assertEqual(selected, saved["lessons"])
        self.assertEqual({"lesson", "procedure"}, {r["type"] for r in saved["snapshot"]["records"]})
        artifact = {"consult_id": consultation["consult_id"], "nonce": consultation["nonce"], "lesson_ids": selected,
                    "decision": "Follow comparison procedure", "preconditions": "Finite numeric values",
                    "result": "Negative and multi-digit fixtures passed"}
        outcome = self.root / "docs/mixed.json"
        outcome.write_text(json.dumps(artifact))
        # Alias spelling does not change the persisted payload, even after the outcome exists.
        self.assertEqual((0, consultation), self.cli(*arguments, "--lesson", selected[0], "--record", selected[1]))
        use_base = self.folder / "use-base.json"
        use_base.write_text(json.dumps(self.graph.prepare()))
        use_arguments = ("use", "--consult", consultation["consult_id"], "--decision", artifact["decision"],
                         "--preconditions", artifact["preconditions"], "--outcome", "docs/mixed.json",
                         "--key", "mixed-use", "--base", str(use_base))
        for field, wrong in (("nonce", "wrong"), ("lesson_ids", list(reversed(selected))),
                             ("consult_id", "c:999"), ("decision", "Different action"), ("preconditions", "Unchecked")):
            outcome.write_text(json.dumps({**artifact, field: wrong}))
            code, error = self.cli(*use_arguments, "--record", selected[0], "--record", selected[1])
            self.assertEqual(1, code, field)
            self.assertEqual("invalid_outcome", error["error"]["code"], field)
        outcome.write_text(json.dumps(artifact))
        code, error = self.cli(*use_arguments, "--record", selected[1], "--record", selected[0])
        self.assertEqual(1, code)
        self.assertEqual("use_mismatch", error["error"]["code"])
        code, used = self.cli(*use_arguments, "--record", selected[0], "--lesson", selected[1])
        self.assertEqual(0, code)
        self.assertEqual(selected, self.graph.explain(used["records"][0])["record"]["lesson_ids"])
        outcome.unlink()
        self.assertEqual((0, used), self.cli(*use_arguments, "--lesson", selected[0], "--record", selected[1]))
        self.assertEqual(3, self.graph.prepare()["base"]["event_count"])

    def test_consult_refuses_wrong_types_inactive_and_unretrieved_procedures(self):
        records = [self.lesson(local_id=kind, type=kind) for kind in ("observation", "goal", "decision", "procedure")]
        records.append(self.lesson(local_id="claim", type="claim", claim={"key": "numeric", "scope": "fixture", "polarity": "+"}))
        ids = self.graph.add(self.proposal(records))["record_ids"]
        for kind in ("observation", "goal", "decision", "claim"):
            self.assert_error("lesson_not_retrieved", lambda: self.consult(ids[kind]))
        procedure = ids["procedure"]
        self.assert_error("lesson_not_retrieved", lambda: self.consult(procedure, query="unrelated astronomy"))
        self.assert_error("lesson_not_retrieved", lambda: self.graph.consult(
            "numeric", [procedure], "Task", "docs/outcome.json", "small", self.graph.prepare()["base"], max_bytes=256))
        self.graph.add(self.proposal(changes=[{"action": "retract", "target": procedure}]))
        self.assert_error("lesson_not_retrieved", lambda: self.consult(procedure))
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

    def test_schema2_receipt_commitments_detect_mutation_deletion_and_orphans(self):
        proposal = self.proposal([self.lesson()], key="committed")
        added = self.graph.add(proposal)
        rid, sid = added["records"][0], "s:1:1"
        with database(self.graph.db_path) as conn:
            raw_event = conn.execute("SELECT payload FROM events").fetchone()[0]
            original = conn.execute("SELECT key,payload_hash,result FROM receipts").fetchone()
        receipt = json.loads(raw_event)["receipt"]
        self.assertEqual("committed", receipt["key"])
        self.assertNotIn("base", receipt["body"])
        self.assertNotIn("event", receipt["body"])
        self.assertEqual(added, self.graph.add(proposal))
        mutations = [
            ("UPDATE receipts SET result=?", ('{"ok":true,"records":["n:999:1"]}',)),
            ("UPDATE receipts SET payload_hash=?", ("0" * 64,)),
            ("UPDATE receipts SET key=?", ("changed-key",)),
            ("DELETE FROM receipts", ()),
            ("INSERT INTO receipts VALUES (?,?,?)", ("orphan", "0" * 64, '{"ok":true}')),
        ]
        for sql, args in mutations:
            with self.subTest(sql=sql):
                with database(self.graph.db_path) as conn:
                    conn.execute(sql, args)
                for operation in (self.graph.status, self.graph.prepare, self.graph.query,
                                  lambda: self.graph.query(asof=0), lambda: self.graph.explain(rid),
                                  lambda: self.graph.source(sid), lambda: self.graph.source_bytes(sid),
                                  lambda: self.graph.add(proposal), lambda: self.graph.backup(self.folder / "rejected-backup")):
                    self.assert_error("integrity_error", operation)
                self.assertFalse((self.folder / "rejected-backup").exists())
                with database(self.graph.db_path) as conn:
                    conn.execute("DELETE FROM receipts")
                    conn.execute("INSERT INTO receipts VALUES (?,?,?)", original)
                self.assertEqual(added, self.graph.add(proposal))
        self.assertEqual("verified", self.graph.status()["receipt_integrity"])
        self.assertTrue(self.graph.status()["writable"])
        self.assertEqual(2, self.graph.status()["schema"])

    def test_restore_validates_receipts_even_when_outer_database_hash_matches(self):
        self.add_lesson()
        backup = self.folder / "backup"
        self.graph.backup(backup)
        with database(backup / "graph.sqlite3") as conn:
            conn.execute("DELETE FROM receipts")
        manifest_path = backup / "manifest.json"
        manifest = json.loads(manifest_path.read_text())
        manifest["database_hash"] = module.digest((backup / "graph.sqlite3").read_bytes())
        manifest_path.write_text(json.dumps(manifest))
        self.assert_error("integrity_error", lambda: Graph.restore(self.root, backup, self.folder / "rejected-restore"))
        self.assertFalse((self.folder / "rejected-restore").exists())

    def make_legacy_fixture(self):
        """Construct the documented original schema-1 layout and original event shape."""
        self.add_lesson()
        profile = json.loads(self.graph.profile_path.read_text())
        profile["schema"] = 1
        self.graph.profile_path.write_text(json.dumps(profile))
        with database(self.graph.db_path) as conn:
            conn.execute("UPDATE metadata SET value='1' WHERE key='schema'")
            row = conn.execute("SELECT payload FROM events WHERE seq=1").fetchone()
            event = json.loads(row[0])
            event.pop("receipt")
            raw = module.encoded(event).decode()
            event_hash = module.digest(module.ZERO_HASH.encode() + raw.encode())
            conn.execute("UPDATE events SET payload=?, hash=? WHERE seq=1", (raw, event_hash))
            # Deliberately unverified receipts cannot be authenticated retroactively.
            conn.execute("UPDATE receipts SET result=?", ('{"ok":true,"unverified":"legacy"}',))
        return "n:1:1", "s:1:1"

    def test_schema1_is_explicit_read_only_without_modifying_original_bytes(self):
        rid, sid = self.make_legacy_fixture()
        original_db = self.graph.db_path.read_bytes()
        original_profile = self.graph.profile_path.read_bytes()
        for status in (self.graph.status(), self.graph.prepare()):
            self.assertEqual(1, status["schema"])
            self.assertFalse(status["writable"])
            self.assertEqual("legacy_unverified", status["receipt_integrity"])
            self.assertEqual("legacy_unverified_receipts_read_only", status["warning"])
        for result in (self.graph.query("sorting"), self.graph.query("unknownzero", max_bytes=256),
                       self.graph.explain(rid), self.graph.source(sid)):
            self.assertEqual("legacy_unverified_receipts_read_only", result["warning"])
        with self.assertWarnsRegex(RuntimeWarning, "legacy_unverified"):
            self.assertEqual(self.owner.read_bytes(), self.graph.source_bytes(sid))
        self.assert_error("read_only_legacy", lambda: self.graph.add(self.proposal([self.lesson()])))
        self.assert_error("read_only_legacy", lambda: self.consult(rid))
        self.assert_error("read_only_legacy", lambda: self.graph.use("c:2", [rid], "decision", "preconditions", "docs/outcome.json", "use", self.graph.prepare()["base"]))
        backup = self.folder / "legacy-backup"
        self.assertEqual("legacy_unverified", self.graph.backup(backup)["receipt_integrity"])
        self.assertEqual(original_db, self.graph.db_path.read_bytes())
        self.assertEqual(original_profile, self.graph.profile_path.read_bytes())
        # Both original format-1 archives and new backups of schema-1 stores remain readable.
        manifest_path = backup / "manifest.json"
        manifest = json.loads(manifest_path.read_text())
        manifest["format"] = 1
        manifest_path.write_text(json.dumps(manifest))
        shutil.rmtree(self.root)
        restored = self.folder / "legacy-restored"
        result = Graph.restore(self.root, backup, restored)
        self.assertEqual(1, result["schema"])
        self.assertFalse(result["writable"])
        self.assertEqual("legacy_unverified", result["receipt_integrity"])
        snapshot = Graph(restored)
        self.assertEqual("historical_only", snapshot.explain(rid)["record"]["freshness"]["state"])
        self.assertEqual("legacy_unverified_receipts_read_only", snapshot.source(sid)["warning"])
        self.assertEqual([], snapshot.query(asof=0)["records"])
        self.assert_error("read_only_legacy", lambda: snapshot.add({"key": "no", "base": result["base"], "records": []}))

    def test_normalized_partial_recall_and_zero_overlap_abstention(self):
        rid = self.add_lesson()
        for query in ("sorting", "sort numbers", "Avoid repeating the numeric sorting bug"):
            result = self.graph.query(query)
            self.assertEqual(rid, result["records"][0]["id"], query)
            self.assertEqual("lexical_overlap", result["records"][0]["retrieval"]["reason"])
            self.assertTrue(result["records"][0]["retrieval"]["matched_terms"])
        absent = self.graph.query("volcano astronomy")
        self.assertEqual([], absent["records"])
        self.assertEqual("zero_overlap", absent["match_reason"])
        self.assertEqual(1, absent["omissions"]["zero_overlap"])
        stopwords = self.graph.query("how should I use the")
        self.assertEqual([], stopwords["records"])
        self.assertEqual([], self.graph.query("n:100:1")["records"])

    def test_superseded_hit_includes_replacement_and_authored_neighbors_one_hop(self):
        old = self.graph.add(self.proposal([self.lesson(text="Replace invalid fields with zero in CSV input.")]))["records"][0]
        new = self.graph.add(self.proposal([self.lesson(local_id="correct", text="CSV parser should reject malformed input explicitly.")],
                                         changes=[{"action": "supersede", "target": old, "replacement": "correct"}]))["records"][0]
        for query in ("CSV parser invalid values", "invalid fields"):
            results = self.graph.query(query)["records"]
            self.assertIn(old, [r["id"] for r in results])
            self.assertIn(new, [r["id"] for r in results])
            corrected = next(r for r in results if r["id"] == new)
            self.assertEqual("active", corrected["lifecycle"])
            self.assertIn("reject malformed", corrected["text"])
        related = self.graph.add(self.proposal([self.lesson(local_id="neighbor", text="Treat empty cells separately.")],
                                             edges=[{"from": new, "to": "neighbor", "type": "depends_on"}]))["records"][0]
        far = self.graph.add(self.proposal([self.lesson(local_id="far", text="Downstream unrelated historical note.")],
                                         edges=[{"from": related, "to": "far", "type": "derived_from"}]))["records"][0]
        rows = self.graph.query("parser")["records"]
        linked = next(r for r in rows if r["id"] == related)
        self.assertEqual("authored_neighbor", linked["retrieval"]["reason"])
        self.assertEqual("depends_on", linked["retrieval"]["relation"])
        self.assertNotIn(far, [r["id"] for r in rows])
        before = self.graph.query("invalid fields", asof=1)["records"]
        self.assertEqual([old], [r["id"] for r in before])
        self.assertEqual("active", before[0]["lifecycle"])
        tiny = self.graph.query("invalid fields", max_bytes=256)
        self.assertLessEqual(len(module.encoded(tiny)) + 1, 256)
        self.assertGreater(tiny["omissions"]["byte_cap"], 0)
        limited = self.graph.query("CSV", limit=1)
        self.assertTrue(limited["truncated"])
        self.assertGreater(limited["omissions"]["limit"], 0)

    def test_longer_queries_abstain_on_one_word_without_combining_unrelated_records(self):
        receipt = self.graph.add(self.proposal([
            self.lesson(local_id="garden", text="Maintain orchard irrigation valves."),
            self.lesson(local_id="music", text="Check recording microphone gain."),
        ]))
        for query in ("orchard microphone", "orchard astronomy", "recording satellite telemetry"):
            result = self.graph.query(query)
            self.assertEqual([], result["records"], query)
            self.assertEqual("insufficient_overlap", result["match_reason"])
            self.assertGreater(result["omissions"]["insufficient_overlap"], 0)
            self.assertFalse(result["truncated"])
        rid = receipt["record_ids"]["garden"]
        for query in ("orchard", "orchard irrigation", rid):
            self.assertEqual(rid, self.graph.query(query)["records"][0]["id"])
        self.assertEqual("exact_id", self.graph.query(rid)["records"][0]["retrieval"]["reason"])
        self.assertEqual("id_not_found", self.graph.query("n:999:999")["match_reason"])
        self.assertEqual(2, len(self.graph.query()["records"]))

    def test_direct_matches_rank_before_labeled_context_and_keep_their_role(self):
        receipt = self.graph.add(self.proposal([
            self.lesson(local_id="first", text="Silver orchard."),
            self.lesson(local_id="rare", text="Silver greenhouse."),
            self.lesson(local_id="context", text="Orchard inspection schedule."),
        ], edges=[{"from": "first", "to": "rare", "type": "depends_on"},
                  {"from": "rare", "to": "context", "type": "derived_from"}]))
        ids = receipt["record_ids"]
        result = self.graph.query("silver orchard greenhouse")
        rows = result["records"]
        self.assertEqual([ids["rare"], ids["first"], ids["context"]], [r["id"] for r in rows])
        self.assertEqual(["match", "match", "context"], [r["retrieval"]["role"] for r in rows])
        self.assertEqual(2, rows[0]["retrieval"]["required_terms"])
        self.assertEqual(["orchard"], rows[2]["retrieval"]["matched_terms"])
        self.assertEqual(ids["rare"], rows[2]["retrieval"]["via"])
        limited = self.graph.query("silver orchard greenhouse", limit=1)
        self.assertEqual(ids["rare"], limited["records"][0]["id"])
        self.assertEqual(2, limited["omissions"]["limit"])

    def test_consult_keeps_actual_bounded_context_and_rejects_weak_matches(self):
        receipt = self.graph.add(self.proposal([
            self.lesson(local_id="observation", type="observation", text="Turbine bearing overheated."),
            self.lesson(local_id="lesson", text="Inspect lubricant supply before restarting equipment."),
        ], edges=[{"from": "lesson", "to": "observation", "type": "derived_from"}]))
        rid = receipt["record_ids"]["lesson"]
        self.assert_error("lesson_not_retrieved", lambda: self.consult(rid, query="lubricant melodies"))
        self.assert_error("lesson_not_retrieved", lambda: self.graph.consult(
            "turbine bearing", [rid], "Inspect before restart", "docs/outcome.json", "small", self.graph.prepare()["base"], max_bytes=256))
        self.assertEqual(1, self.graph.prepare()["base"]["event_count"])
        consultation = self.consult(rid, query="turbine bearing")
        context = next(row for row in consultation["snapshot"]["records"] if row["id"] == rid)
        self.assertEqual("context", context["retrieval"]["role"])
        self.assertEqual([], context["retrieval"]["matched_terms"])
        self.assertEqual(consultation["snapshot"], self.graph.explain(consultation["consult_id"])["consult"]["snapshot"])

    def test_correction_stays_beside_seed_when_direct_matches_exceed_limit(self):
        old = self.graph.add(self.proposal([self.lesson(text="Amber queue retry.")]))["records"][0]
        replacement = self.graph.add(self.proposal(
            [self.lesson(local_id="replacement", text="Reset the driver.")],
            changes=[{"action": "supersede", "target": old, "replacement": "replacement"}]))["records"][0]
        self.graph.add(self.proposal([
            self.lesson(local_id=f"noise{i}", text=f"Queue retry observation {i}.") for i in range(25)
        ]))
        result = self.graph.query("amber queue retry", max_bytes=65536)
        self.assertEqual([old, replacement], [row["id"] for row in result["records"][:2]])
        self.assertEqual("superseded", result["records"][0]["lifecycle"])
        self.assertEqual("context", result["records"][1]["retrieval"]["role"])
        self.assertEqual(old, result["records"][1]["retrieval"]["via"])
        self.assertEqual(7, result["omissions"]["limit"])
        self.assertTrue(result["truncated"])
        self.assertEqual("active", self.graph.query("amber queue retry", asof=1)["records"][0]["lifecycle"])

    def test_source_text_is_opt_in_whole_retained_unicode_and_bounded(self):
        original = "Numeric π values\nUnicode Ω\n"
        self.owner.write_text(original, encoding="utf-8")
        self.add_lesson()
        self.owner.unlink()
        code, result = self.cli("source", "--id", "s:1:1", "--text")
        self.assertEqual(0, code)
        self.assertEqual("utf-8", result["encoding"])
        self.assertEqual(original, result["text"])
        self.assertNotIn("bytes", result)
        self.assertEqual("base64", self.graph.source("s:1:1")["encoding"])
        self.assert_error("not_found", lambda: self.graph.source("s:1:1", text=True, asof=0))
        self.owner.write_text("π" * 1000, encoding="utf-8")
        self.graph.add(self.proposal([self.lesson()]))
        self.assert_error("packet_too_small", lambda: self.graph.source("s:2:1", text=True, max_bytes=256))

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
