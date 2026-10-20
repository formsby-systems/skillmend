#!/usr/bin/env python3
"""Run a real synthetic failure -> lesson -> later-use cycle in temporary files."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile

RUNTIME = Path(__file__).resolve().parents[1] / "skills" / "project-memory" / "scripts" / "graph.py"


def run_demo(runtime=RUNTIME):
    with tempfile.TemporaryDirectory(prefix="memory-graph-demo-") as temporary:
        parent = Path(temporary).resolve()
        project = parent / "scoreboard"
        (project / "docs").mkdir(parents=True)
        (project / "src").mkdir()

        def command(*args, payload=None):
            completed = subprocess.run(
                [sys.executable, str(runtime), "--root", str(project), *args],
                input=json.dumps(payload) if payload is not None else None,
                text=True, capture_output=True, timeout=20, check=False)
            value = json.loads(completed.stdout)
            if completed.returncode or not value.get("ok"):
                raise RuntimeError(f"Demo command {args[0]} failed: {value}")
            return value

        def write(relative, value):
            (project / relative).write_text(json.dumps(value, indent=2) + "\n", encoding="utf-8")

        def add(key, records, edges=None):
            return command("add", "--proposal", "-", payload={
                "key": key, "base": command("prepare")["base"],
                "records": records, "edges": edges or []})

        def sort_test(values, expected):
            code = "import json; from scores import rank; print(json.dumps(rank(json.loads(input()))))"
            result = subprocess.run([sys.executable, "-c", code], input=json.dumps(values),
                                    text=True, capture_output=True, cwd=project / "src", timeout=5, check=True)
            observed = json.loads(result.stdout)
            return {"input": values, "expected": expected, "observed": observed, "passed": observed == expected}

        command("init", "--goal", "Rank numeric scores correctly", "--allow", "docs", "--allow", "src")
        (project / "src" / "scores.py").write_text("def rank(values):\n    return sorted(values)\n", encoding="utf-8")
        first = sort_test(["2", "11"], ["2", "11"])
        assert not first["passed"], "The first test must expose the synthetic bug"
        write("docs/first-result.json", first)
        first_commit = add("first-observation", [
            {"local_id": "failure", "type": "observation", "text": "Numeric score sorting failed: lexical order put 11 before 2.",
             "sources": ["docs/first-result.json", "src/scores.py"]},
            {"local_id": "lesson", "type": "lesson", "text": "Numeric score sorting: parse the numeric key before sorting; verify a multi-digit case. Do not apply this to identifiers where formatting matters.",
             "sources": ["docs/first-result.json", "src/scores.py"]}],
            [{"from": "lesson", "to": "failure", "type": "derived_from"}])
        lesson = first_commit["record_ids"]["lesson"]

        (project / "src" / "scores.py").write_text("def rank(values):\n    return sorted(values, key=int)\n", encoding="utf-8")
        fixed = sort_test(["2", "11"], ["2", "11"])
        assert fixed["passed"]
        write("docs/fix-result.json", fixed)
        add("tested-procedure", [
            {"local_id": "procedure", "type": "procedure", "text": "For integer score strings, sort using key=int and check multi-digit inputs. Reject nonnumeric inputs through the existing project validation.",
             "sources": ["src/scores.py", "docs/fix-result.json"]}],
            [{"from": "procedure", "to": lesson, "type": "derived_from"}])

        write("docs/base.json", command("prepare"))
        consult = command("consult", "--query", "numeric score", "--lesson", lesson,
                          "--task", "Rank a new pair of numeric scores", "--outcome", "docs/reuse-result.json",
                          "--key", "consult-new-task", "--base", str(project / "docs/base.json"))
        later = sort_test(["30", "4"], ["4", "30"])
        assert later["passed"]
        decision = "Use the checked numeric-key procedure for the new integer score strings"
        preconditions = "Inputs are decimal integer score strings; identifier formatting is irrelevant"
        write("docs/reuse-result.json", {
            "consult_id": consult["consult_id"], "nonce": consult["nonce"], "lesson_ids": [lesson],
            "decision": decision, "preconditions": preconditions,
            "result": "New numeric score task passed: 4 precedes 30", "test": later})
        write("docs/base.json", command("prepare"))
        used = command("use", "--consult", consult["consult_id"], "--lesson", lesson,
                       "--decision", decision, "--preconditions", preconditions,
                       "--outcome", "docs/reuse-result.json", "--key", "observed-new-task",
                       "--base", str(project / "docs/base.json"))
        view = command("explain", "--id", lesson)
        assert view["record"]["freshness"]["state"] == "changed"
        assert used["records"]
        backup = parent / "backup"
        restored = parent / "restored"
        command("backup", "--target", str(backup))
        command("restore", "--backup", str(backup), "--destination", str(restored))
        read = subprocess.run([sys.executable, str(runtime), "--root", str(restored), "query", "--query", "numeric"],
                              text=True, capture_output=True, timeout=20, check=True)
        assert json.loads(read.stdout)["records"]
        return {"ok": True, "synthetic": True, "first_test_failed": True, "fixed_test_passed": True,
                "lesson_retrieved_before_later_task": True, "later_test_passed": True,
                "old_code_capture_flagged_changed": True, "backup_restored": True,
                "limit": "Observed synthetic reuse; no measured causal or productivity gain"}


if __name__ == "__main__":
    print(json.dumps(run_demo(), indent=2))
